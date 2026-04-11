from __future__ import annotations

from datetime import date
from typing import Any

import reflex as rx
from sqlmodel import select

from registro_gastos.components.toast import toast_success, toast_error
from registro_gastos.models.categoria import Categoria
from registro_gastos.models.cuota import Cuota
from registro_gastos.models.gasto import Gasto
from registro_gastos.services.critical_flow import (
    CriticalFlowError,
    CriticalFlowPermissionError,
    GastoPayload,
    save_gasto,
)
from registro_gastos.state.auth_state import AuthState


class GastoFormState(rx.State):
    """Estado especializado para el formulario de alta y edición de gastos."""

    gasto_id_editando: int | None = None
    monto: str = ""
    fecha: str = ""  # YYYY-MM-DD
    descripcion: str = ""
    forma_pago: str = "efectivo"  # efectivo | debito | credito
    cantidad_cuotas: str = "1"
    categoria_option: str = ""
    tarjeta_id_form: str = ""

    error: str = ""
    success: str = ""
    mostrar_formulario: bool = False

    def toggle_formulario(self):
        self.mostrar_formulario = not self.mostrar_formulario
        if not self.mostrar_formulario:
            self._reset_form()

    def set_mostrar_formulario(self, value: bool) -> None:
        self.mostrar_formulario = value

    def set_monto(self, value: str) -> None:
        self.monto = value

    def set_fecha(self, value: str) -> None:
        self.fecha = value

    def set_descripcion(self, value: str) -> None:
        self.descripcion = value

    def set_forma_pago(self, value: str) -> None:
        self.forma_pago = value

    def set_cantidad_cuotas(self, value: str) -> None:
        self.cantidad_cuotas = value

    def set_categoria_option(self, value: str) -> None:
        self.categoria_option = value

    def set_tarjeta_id_form(self, value: str) -> None:
        self.tarjeta_id_form = value

    def _clear_messages(self) -> None:
        self.error = ""
        self.success = ""

    def _reset_form(self) -> None:
        self.gasto_id_editando = None
        self.monto = ""
        self.fecha = ""
        self.descripcion = ""
        self.forma_pago = "efectivo"
        self.cantidad_cuotas = "1"
        self.categoria_option = ""
        self.tarjeta_id_form = ""

    # Parsers
    def _parse_int(self, value: str) -> int:
        return int((value or "").strip())

    def _parse_float(self, value: str) -> float:
        return float((value or "").strip().replace(",", "."))

    def _parse_int_or_none(self, value: str) -> int | None:
        value = (value or "").strip()
        return int(value) if value else None

    def _parse_date_or_none(self, value: str) -> date | None:
        value = (value or "").strip()
        return date.fromisoformat(value) if value else None

    def _parse_categoria_id_from_option(self, option_value: str) -> int:
        raw = (option_value or "").strip()
        if not raw:
            raise ValueError("empty")
        return self._parse_int(raw.split("|", 1)[0])

    def start_create(self) -> None:
        self._clear_messages()
        self._reset_form()

    async def start_edit(self, gasto_id: int) -> Any:
        from .gasto_state import GastoState

        self._clear_messages()
        auth = await self.get_state(AuthState)
        if not auth.user_id:
            return

        with rx.session() as session:
            gasto = session.get(Gasto, gasto_id)
            if not gasto:
                self.error = "Gasto no encontrado"
                yield toast_error("Gasto no encontrado")
                yield rx.noop()
                return

            gasto_state = await self.get_state(GastoState)
            if not gasto_state._puede_editar_gasto(auth.user_id, gasto):
                self.error = "No tenés permisos para editar este gasto"
                yield toast_error("No tenés permisos para editar este gasto")
                yield rx.noop()
                return

            self.gasto_id_editando = gasto.id
            self.monto = str(gasto.monto)
            self.fecha = gasto.fecha.isoformat() if gasto.fecha else ""
            self.descripcion = gasto.descripcion or ""
            self.forma_pago = gasto.forma_pago
            self.cantidad_cuotas = str(gasto.cantidad_cuotas)

            categoria = session.get(Categoria, gasto.categoria_id)
            self.categoria_option = (
                f"{categoria.id}|{categoria.icono} {categoria.nombre}"
                if categoria
                else ""
            )
            self.tarjeta_id_form = (
                "" if gasto.tarjeta_id is None else str(gasto.tarjeta_id)
            )

    async def save(self) -> Any:
        from .gasto_state import GastoState

        self._clear_messages()
        auth = await self.get_state(AuthState)
        if not auth.user_id:
            yield rx.redirect("/login")
            return

        try:
            monto = self._parse_float(self.monto)
            fecha = self._parse_date_or_none(self.fecha) or date.today()
            cantidad_cuotas = self._parse_int(self.cantidad_cuotas)
            categoria_id = self._parse_categoria_id_from_option(self.categoria_option)
            tarjeta_id_form = self._parse_int_or_none(self.tarjeta_id_form)
        except ValueError:
            self.error = "Datos inválidos"
            yield toast_error("Datos inválidos")
            yield rx.noop()
            return

        success_message = ""
        with rx.session() as session:
            gasto_state = await self.get_state(GastoState)
            try:
                _, success_message = save_gasto(
                    session,
                    GastoPayload(
                        monto=monto,
                        fecha=fecha,
                        descripcion=self.descripcion.strip() or None,
                        forma_pago=self.forma_pago,
                        cantidad_cuotas=cantidad_cuotas,
                        usuario_id=auth.user_id,
                        categoria_id=categoria_id,
                        tarjeta_id=tarjeta_id_form,
                    ),
                    gasto_id_editando=self.gasto_id_editando,
                    can_edit=gasto_state._puede_editar_gasto,
                )
            except CriticalFlowPermissionError as error:
                self.error = str(error)
                yield toast_error(str(error))
                yield rx.noop()
                return
            except CriticalFlowError as error:
                self.error = str(error)
                yield toast_error(str(error))
                yield rx.noop()
                return

        self.mostrar_formulario = False
        self._reset_form()
        # Mostrar toast al final para evitar bug #6160
        if success_message:
            yield toast_success(success_message)

        yield GastoState.load_gastos
        return

    async def delete(self, gasto_id: int) -> Any:
        from .gasto_state import GastoState

        self._clear_messages()
        auth = await self.get_state(AuthState)
        if not auth.user_id:
            yield rx.redirect("/login")
            return

        success_message = ""
        with rx.session() as session:
            gasto = session.get(Gasto, gasto_id)
            gasto_state = await self.get_state(GastoState)
            if not gasto or not gasto_state._puede_editar_gasto(auth.user_id, gasto):
                self.error = "No podés eliminar este gasto"
                yield toast_error("No podés eliminar este gasto")
                yield rx.noop()
                return

            # Borrar cuotas primero
            session.exec(select(Cuota).where(Cuota.gasto_id == gasto.id)).all()
            for c in session.exec(
                select(Cuota).where(Cuota.gasto_id == gasto.id)
            ).all():
                session.delete(c)

            session.delete(gasto)
            session.commit()

        success_message = "Gasto eliminado"
        # Mostrar toast al final para evitar bug #6160
        if success_message:
            yield toast_success(success_message)

        yield GastoState.load_gastos
        return
