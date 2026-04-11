from __future__ import annotations

import asyncio
from contextlib import contextmanager
from datetime import date
from types import SimpleNamespace

import reflex as rx
from sqlmodel import Session, SQLModel, create_engine, select

from registro_gastos.models.categoria import Categoria
from registro_gastos.models.cuota import Cuota
from registro_gastos.models.gasto import Gasto
from registro_gastos.models.tarjeta import Tarjeta
from registro_gastos.models.usuario import Usuario
from registro_gastos.state.auth_state import AuthState
from registro_gastos.state.gasto_form_state import GastoFormState
from registro_gastos.state.reporte_mensual_state import ReporteMensualState
from registro_gastos.state.tarjeta_state import TarjetaState


def _make_session() -> Session:
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    return Session(engine, expire_on_commit=False)


async def _collect(async_gen) -> list[object]:
    events = []
    async for event in async_gen:
        events.append(event)
    return events


def _run(awaitable):
    return asyncio.run(awaitable)


def _patch_session(monkeypatch, session: Session) -> None:
    @contextmanager
    def _session_ctx():
        yield session

    monkeypatch.setattr(rx, "session", _session_ctx)


def _patch_get_state(monkeypatch, state, mapping: dict[type, object]) -> None:
    async def _fake_get_state(self, state_cls):
        return mapping[state_cls]

    monkeypatch.setattr(type(state), "get_state", _fake_get_state, raising=False)


def _first_entity(session: Session, model_cls):
    return next(
        entity
        for entity in session.identity_map.values()
        if isinstance(entity, model_cls)
    )


def test_auth_state_signup_sets_session_and_user(monkeypatch):
    state = AuthState()
    fake_user = SimpleNamespace(
        id="00000000-0000-0000-0000-000000000001", email="ada@example.com"
    )
    fake_auth = SimpleNamespace(
        sign_up=lambda payload: SimpleNamespace(
            session=SimpleNamespace(access_token="access", refresh_token="refresh")
        ),
        set_session=lambda access, refresh: None,
        get_user=lambda access: SimpleNamespace(user=fake_user),
    )
    fake_client = SimpleNamespace(auth=fake_auth)

    monkeypatch.setattr(
        "registro_gastos.state.auth_state.get_supabase_client", lambda: fake_client
    )

    result = _run(
        state.signup(
            {
                "nombre": "Ada Lovelace",
                "email": "ada@example.com",
                "password": "secreta",
            }
        )
    )

    assert state.access_token == "access"
    assert state.refresh_token == "refresh"
    assert state.user_id == "00000000-0000-0000-0000-000000000001"
    assert state.user_email == "ada@example.com"
    assert state.error == ""
    assert result is not None


def test_tarjeta_state_save_creates_credit_card_and_refreshes_list(monkeypatch):
    with _make_session() as session:
        user_id = "00000000-0000-0000-0000-000000000001"
        session.add(Usuario(id=user_id, nombre="Ada", email="ada@example.com"))
        session.commit()

        state = TarjetaState()
        state.nombre = "Visa Casa"
        state.banco = "Santander"
        state.tipo = "credito"
        state.limite = "5000"
        state.dia_cierre = "20"
        state.dia_vencimiento = "10"
        state.mostrar_formulario = True

        _patch_session(monkeypatch, session)
        _patch_get_state(
            monkeypatch, state, {AuthState: SimpleNamespace(user_id=user_id)}
        )
        monkeypatch.setattr(
            "registro_gastos.state.tarjeta_state.toast_success",
            lambda message: ("toast_success", message),
        )
        monkeypatch.setattr(
            "registro_gastos.state.tarjeta_state.toast_error",
            lambda message: ("toast_error", message),
        )

        async def _fake_load_tarjetas(self):
            self.tarjetas = [
                entity
                for entity in session.identity_map.values()
                if isinstance(entity, Tarjeta)
            ]
            yield rx.noop()

        original_load_tarjetas = TarjetaState.load_tarjetas.fn
        object.__setattr__(TarjetaState.load_tarjetas, "fn", _fake_load_tarjetas)
        try:
            events = _run(_collect(state.save()))
        finally:
            object.__setattr__(TarjetaState.load_tarjetas, "fn", original_load_tarjetas)

        tarjetas = [
            entity
            for entity in session.identity_map.values()
            if isinstance(entity, Tarjeta)
        ]

        assert len(tarjetas) == 1
        assert tarjetas[0].nombre == "Visa Casa"
        assert tarjetas[0].tipo == "credito"
        assert tarjetas[0].limite == 5000
        assert state.mostrar_formulario is False
        assert state.nombre == ""
        assert len(state.tarjetas) == 1
        assert events[-1] == ("toast_success", "Tarjeta creada")


def test_gasto_form_state_save_creates_expense_and_report_state_loads_summary(
    monkeypatch,
):
    with _make_session() as session:
        user = Usuario(
            id="00000000-0000-0000-0000-000000000001",
            nombre="Ada",
            email="ada@example.com",
        )
        categoria = Categoria.crear_personalizada(
            nombre="Supermercado",
            usuario_id=user.id,
            icono="🛒",
            color="#00AA88",
        )
        tarjeta = Tarjeta(
            nombre="Visa Casa",
            banco="Santander",
            tipo="credito",
            usuario_id=user.id,
            limite=5000,
            dia_cierre=20,
            dia_vencimiento=10,
        )
        session.add(user)
        session.add(categoria)
        session.add(tarjeta)
        session.commit()

        form_state = GastoFormState()
        form_state.monto = "1200"
        form_state.fecha = "2026-04-05"
        form_state.descripcion = "Compra mensual"
        form_state.forma_pago = "credito"
        form_state.cantidad_cuotas = "3"
        form_state.categoria_option = f"{categoria.id}|🛒 Supermercado"
        form_state.tarjeta_id_form = str(tarjeta.id)

        _patch_session(monkeypatch, session)
        _patch_get_state(
            monkeypatch,
            form_state,
            {
                AuthState: SimpleNamespace(user_id=user.id),
                __import__(
                    "registro_gastos.state.gasto_state", fromlist=["GastoState"]
                ).GastoState: SimpleNamespace(
                    _puede_editar_gasto=lambda current_user, gasto: gasto.usuario_id
                    == current_user
                ),
            },
        )
        monkeypatch.setattr(
            "registro_gastos.state.gasto_form_state.toast_success",
            lambda message: ("toast_success", message),
        )
        monkeypatch.setattr(
            "registro_gastos.state.gasto_form_state.toast_error",
            lambda message: ("toast_error", message),
        )

        events = _run(_collect(form_state.save()))
        gasto_id = session.exec(select(Cuota.gasto_id)).first()
        cuotas = list(
            session.exec(
                select(Cuota)
                .where(Cuota.gasto_id == gasto_id)
                .order_by(Cuota.numero_cuota)
            )
        )
        cuotas[0].pagada = True
        session.add(cuotas[0])
        session.commit()

        report_state = ReporteMensualState()
        report_state.anio = "2026"
        report_state.mes = "4"
        _patch_get_state(
            monkeypatch,
            report_state,
            {AuthState: SimpleNamespace(user_id=user.id)},
        )
        _run(report_state.load_data())

        assert [cuota.numero_cuota for cuota in cuotas] == [1, 2, 3]
        assert [cuota.monto for cuota in cuotas] == [400.0, 400.0, 400.0]
        assert form_state.monto == ""
        assert form_state.tarjeta_id_form == ""
        assert events[0] == ("toast_success", "Gasto creado")
        assert report_state.total_gastado == "1200.00"
        assert report_state.cantidad_gastos == 1
        assert report_state.por_categoria == [
            ["🛒 Supermercado", "1200.00", "100.0%", "#00AA88"]
        ]
        assert report_state.por_tarjeta == [["Visa Casa (Santander)", "1200.00"]]
        assert report_state.cuotas_pagadas_mes == 1
        assert report_state.cuotas_pendientes == 2


def test_gasto_form_state_start_edit_and_save_resyncs_installments(monkeypatch):
    gasto_state_cls = __import__(
        "registro_gastos.state.gasto_state", fromlist=["GastoState"]
    ).GastoState

    with _make_session() as session:
        user = Usuario(
            id="00000000-0000-0000-0000-000000000002",
            nombre="Grace",
            email="grace@example.com",
        )
        categoria = Categoria.crear_personalizada(
            nombre="Tecnología",
            usuario_id=user.id,
            icono="📱",
            color="#5B6CFF",
        )
        tarjeta = Tarjeta(
            nombre="Visa Work",
            banco="Galicia",
            tipo="credito",
            usuario_id=user.id,
            limite=9000,
            dia_cierre=25,
            dia_vencimiento=12,
        )
        gasto = Gasto(
            monto=1200,
            fecha=date(2026, 4, 5),
            descripcion="Notebook",
            forma_pago="credito",
            cantidad_cuotas=3,
            usuario_id=user.id,
            categoria_id=1,
            tarjeta_id=1,
        )
        session.add(user)
        session.add(categoria)
        session.add(tarjeta)
        session.flush()
        gasto.categoria_id = categoria.id
        gasto.tarjeta_id = tarjeta.id
        session.add(gasto)
        session.flush()
        session.add(
            Cuota(
                gasto_id=gasto.id,
                numero_cuota=1,
                monto=400,
                fecha_vencimiento=date(2026, 4, 5),
                pagada=True,
            )
        )
        session.add(
            Cuota(
                gasto_id=gasto.id,
                numero_cuota=2,
                monto=400,
                fecha_vencimiento=date(2026, 5, 5),
                pagada=False,
            )
        )
        session.add(
            Cuota(
                gasto_id=gasto.id,
                numero_cuota=3,
                monto=400,
                fecha_vencimiento=date(2026, 6, 5),
                pagada=False,
            )
        )
        session.commit()

        form_state = GastoFormState()
        gasto_state = SimpleNamespace(
            _puede_editar_gasto=lambda current_user,
            gasto_actual: gasto_actual.usuario_id == current_user
        )

        _patch_session(monkeypatch, session)
        _patch_get_state(
            monkeypatch,
            form_state,
            {AuthState: SimpleNamespace(user_id=user.id), gasto_state_cls: gasto_state},
        )
        monkeypatch.setattr(
            "registro_gastos.state.gasto_form_state.toast_success",
            lambda message: ("toast_success", message),
        )
        monkeypatch.setattr(
            "registro_gastos.state.gasto_form_state.toast_error",
            lambda message: ("toast_error", message),
        )

        _run(_collect(form_state.start_edit(gasto.id)))

        assert form_state.gasto_id_editando == gasto.id
        assert form_state.categoria_option == f"{categoria.id}|📱 Tecnología"
        assert form_state.tarjeta_id_form == str(tarjeta.id)

        form_state.monto = "1500"
        form_state.fecha = "2026-05-10"
        form_state.descripcion = "Notebook trabajo"
        form_state.cantidad_cuotas = "2"

        events = _run(_collect(form_state.save()))
        gasto_editado = session.get(Gasto, gasto.id)
        cuotas = list(
            session.exec(
                select(Cuota)
                .where(Cuota.gasto_id == gasto.id)
                .order_by(Cuota.numero_cuota)
            )
        )

        assert gasto_editado is not None
        assert gasto_editado.monto == 1500
        assert gasto_editado.fecha == date(2026, 5, 10)
        assert gasto_editado.descripcion == "Notebook trabajo"
        assert gasto_editado.cantidad_cuotas == 2
        assert [cuota.numero_cuota for cuota in cuotas] == [1, 2]
        assert [cuota.monto for cuota in cuotas] == [750.0, 750.0]
        assert [cuota.pagada for cuota in cuotas] == [True, False]
        assert events[0] == ("toast_success", "Gasto actualizado")
