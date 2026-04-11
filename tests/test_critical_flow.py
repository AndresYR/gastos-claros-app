from __future__ import annotations

from datetime import date
from types import SimpleNamespace

from sqlmodel import Session, SQLModel, create_engine, select

from registro_gastos.models.categoria import Categoria
from registro_gastos.models.cuota import Cuota
from registro_gastos.models.usuario import Usuario
from registro_gastos.services.critical_flow import (
    GastoPayload,
    SignupPayload,
    TarjetaPayload,
    build_monthly_report,
    save_gasto,
    save_tarjeta,
    signup_with_client,
    validate_signup_form,
)


def _make_session() -> Session:
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    return Session(engine, expire_on_commit=False)


def test_signup_helpers_validate_and_capture_tokens():
    auth_client = SimpleNamespace(
        sign_up=lambda payload: SimpleNamespace(
            payload=payload,
            session=SimpleNamespace(access_token="access", refresh_token="refresh"),
        )
    )

    payload = validate_signup_form(
        {"nombre": "Ada Lovelace", "email": "ada@example.com", "password": "secreta"}
    )
    result = signup_with_client(auth_client, payload)

    assert payload == SignupPayload(
        nombre="Ada Lovelace", email="ada@example.com", password="secreta"
    )
    assert result.access_token == "access"
    assert result.refresh_token == "refresh"
    assert result.needs_login is False


def test_signup_validation_requires_all_fields():
    try:
        validate_signup_form(
            {"nombre": "", "email": "ada@example.com", "password": "123"}
        )
    except ValueError as error:
        assert str(error) == "Nombre, email y contraseña son obligatorios"
    else:
        raise AssertionError("Expected signup validation to fail")


def test_critical_flow_creates_card_expense_installments_and_report():
    with _make_session() as session:
        user_id = "00000000-0000-0000-0000-000000000001"
        user = Usuario(
            id=user_id,
            nombre="Ada",
            email="ada@example.com",
        )
        categoria = Categoria.crear_personalizada(
            nombre="Supermercado",
            usuario_id=user_id,
            icono="🛒",
            color="#00AA88",
        )
        session.add(user)
        session.add(categoria)
        session.flush()
        categoria_id = categoria.id
        session.commit()

        tarjeta, tarjeta_msg = save_tarjeta(
            session,
            TarjetaPayload(
                nombre="Visa Casa",
                banco="Santander",
                tipo="credito",
                usuario_id=user_id,
                limite=5000,
                dia_cierre=20,
                dia_vencimiento=10,
            ),
        )

        gasto, gasto_msg = save_gasto(
            session,
            GastoPayload(
                monto=1200,
                fecha=date(2026, 4, 5),
                descripcion="Compra mensual",
                forma_pago="credito",
                cantidad_cuotas=3,
                usuario_id=user_id,
                categoria_id=categoria_id,
                tarjeta_id=tarjeta.id,
            ),
        )

        cuotas = list(
            session.exec(
                select(Cuota)
                .where(Cuota.gasto_id == gasto.id)
                .order_by(Cuota.numero_cuota)
            )
        )
        cuotas[0].pagada = True
        session.add(cuotas[0])
        session.commit()

        report = build_monthly_report(
            session, user_id, 2026, 4, today=date(2026, 4, 15)
        )

        assert tarjeta_msg == "Tarjeta creada"
        assert gasto_msg == "Gasto creado"
        assert [cuota.numero_cuota for cuota in cuotas] == [1, 2, 3]
        assert [cuota.fecha_vencimiento for cuota in cuotas] == [
            date(2026, 4, 5),
            date(2026, 5, 5),
            date(2026, 6, 5),
        ]
        assert [cuota.monto for cuota in cuotas] == [400.0, 400.0, 400.0]
        assert report.total_gastado == "1200.00"
        assert report.cantidad_gastos == 1
        assert report.por_categoria == [
            ["🛒 Supermercado", "1200.00", "100.0%", "#00AA88"]
        ]
        assert report.por_forma_pago == [["Credito", "1200.00"]]
        assert report.por_tarjeta == [["Visa Casa (Santander)", "1200.00"]]
        assert report.cuotas_pagadas_mes == 1
        assert report.cuotas_pendientes == 2


def test_editing_installment_expense_updates_and_resyncs_cuotas():
    with _make_session() as session:
        user_id = "00000000-0000-0000-0000-000000000002"
        user = Usuario(
            id=user_id,
            nombre="Grace",
            email="grace@example.com",
        )
        categoria = Categoria.crear_personalizada(
            nombre="Tecnología",
            usuario_id=user_id,
            icono="📱",
            color="#5B6CFF",
        )
        session.add(user)
        session.add(categoria)
        session.flush()
        categoria_id = categoria.id
        session.commit()

        tarjeta, _ = save_tarjeta(
            session,
            TarjetaPayload(
                nombre="Visa Work",
                banco="Galicia",
                tipo="credito",
                usuario_id=user_id,
                limite=9000,
                dia_cierre=25,
                dia_vencimiento=12,
            ),
        )

        gasto, _ = save_gasto(
            session,
            GastoPayload(
                monto=1200,
                fecha=date(2026, 4, 5),
                descripcion="Notebook",
                forma_pago="credito",
                cantidad_cuotas=3,
                usuario_id=user_id,
                categoria_id=categoria_id,
                tarjeta_id=tarjeta.id,
            ),
        )

        cuotas_originales = list(
            session.exec(
                select(Cuota)
                .where(Cuota.gasto_id == gasto.id)
                .order_by(Cuota.numero_cuota)
            )
        )
        cuotas_originales[0].pagada = True
        session.add(cuotas_originales[0])
        session.commit()

        gasto_editado, mensaje = save_gasto(
            session,
            GastoPayload(
                monto=1500,
                fecha=date(2026, 5, 10),
                descripcion="Notebook trabajo",
                forma_pago="credito",
                cantidad_cuotas=2,
                usuario_id=user_id,
                categoria_id=categoria_id,
                tarjeta_id=tarjeta.id,
            ),
            gasto_id_editando=gasto.id,
            can_edit=lambda current_user, gasto_actual: gasto_actual.usuario_id
            == current_user,
        )

        cuotas_editadas = list(
            session.exec(
                select(Cuota)
                .where(Cuota.gasto_id == gasto.id)
                .order_by(Cuota.numero_cuota)
            )
        )
        report = build_monthly_report(
            session, user_id, 2026, 5, today=date(2026, 5, 15)
        )

        assert mensaje == "Gasto actualizado"
        assert gasto_editado.id == gasto.id
        assert gasto_editado.monto == 1500
        assert gasto_editado.fecha == date(2026, 5, 10)
        assert gasto_editado.descripcion == "Notebook trabajo"
        assert gasto_editado.cantidad_cuotas == 2
        assert [cuota.numero_cuota for cuota in cuotas_editadas] == [1, 2]
        assert [cuota.fecha_vencimiento for cuota in cuotas_editadas] == [
            date(2026, 5, 10),
            date(2026, 6, 10),
        ]
        assert [cuota.monto for cuota in cuotas_editadas] == [750.0, 750.0]
        assert [cuota.pagada for cuota in cuotas_editadas] == [True, False]
        assert report.total_gastado == "1500.00"
        assert report.cantidad_gastos == 1
        assert report.por_categoria == [
            ["📱 Tecnología", "1500.00", "100.0%", "#5B6CFF"]
        ]
        assert report.por_tarjeta == [["Visa Work (Galicia)", "1500.00"]]
        assert report.cuotas_pagadas_mes == 1
        assert report.cuotas_pendientes == 1
