from __future__ import annotations

from typing import Any

import reflex as rx
from pydantic import Field
from sqlmodel import select

from registro_gastos.models.tarjeta import Tarjeta
from registro_gastos.state.auth_state import AuthState


class TarjetaState(rx.State):
    tarjetas: list[Tarjeta] = Field(default_factory=list)

    tarjeta_id_editando: int | None = None

    nombre: str = ""
    banco: str = ""
    tipo: str = "debito"  # "debito" | "credito"
    tarjeta_principal_id: str = ""  # input string; se convierte a int | None

    limite: str = ""
    dia_cierre: str = ""
    dia_vencimiento: str = ""

    error: str = ""
    success: str = ""

    def _clear_messages(self) -> None:
        self.error = ""
        self.success = ""

    def _reset_form(self) -> None:
        self.tarjeta_id_editando = None
        self.nombre = ""
        self.banco = ""
        self.tipo = "debito"
        self.tarjeta_principal_id = ""
        self.limite = ""
        self.dia_cierre = ""
        self.dia_vencimiento = ""

    def _parse_int_or_none(self, value: str) -> int | None:
        value = (value or "").strip()
        if not value:
            return None
        return int(value)

    def _parse_float_or_none(self, value: str) -> float | None:
        value = (value or "").strip()
        if not value:
            return None
        return float(value.replace(",", "."))

    async def load_tarjetas(self) -> Any:
        self._clear_messages()

        auth = await self.get_state(AuthState)
        usuario_id = auth.user_id
        if not usuario_id:
            return rx.redirect("/login")

        with rx.session() as session:
            self.tarjetas = list(
                session.exec(
                    select(Tarjeta)
                    .where(Tarjeta.usuario_id == usuario_id)
                    .order_by(Tarjeta.created_at.desc())
                ).all()
            )

        return None

    def start_create(self) -> None:
        self._clear_messages()
        self._reset_form()

    async def start_edit(self, tarjeta_id: int) -> None:
        self._clear_messages()

        auth = await self.get_state(AuthState)
        usuario_id = auth.user_id
        if not usuario_id:
            return

        with rx.session() as session:
            tarjeta = session.get(Tarjeta, tarjeta_id)
            if not tarjeta or tarjeta.usuario_id != usuario_id:
                self.error = "Tarjeta no encontrada"
                return

            self.tarjeta_id_editando = tarjeta.id
            self.nombre = tarjeta.nombre
            self.banco = tarjeta.banco
            self.tipo = tarjeta.tipo
            self.tarjeta_principal_id = (
                str(tarjeta.tarjeta_principal_id)
                if tarjeta.tarjeta_principal_id is not None
                else ""
            )

            self.limite = "" if tarjeta.limite is None else str(tarjeta.limite)
            self.dia_cierre = (
                "" if tarjeta.dia_cierre is None else str(tarjeta.dia_cierre)
            )
            self.dia_vencimiento = (
                "" if tarjeta.dia_vencimiento is None else str(tarjeta.dia_vencimiento)
            )

    async def _validar(self) -> tuple[bool, dict[str, Any]]:
        nombre = (self.nombre or "").strip()
        banco = (self.banco or "").strip()
        tipo = (self.tipo or "").strip()

        if not nombre or not banco:
            self.error = "Nombre y banco son obligatorios"
            return False, {}

        if tipo not in ("debito", "credito"):
            self.error = "Tipo inválido"
            return False, {}

        tarjeta_principal_id: int | None
        try:
            tarjeta_principal_id = self._parse_int_or_none(self.tarjeta_principal_id)
        except ValueError:
            self.error = "Tarjeta principal inválida"
            return False, {}

        limite: float | None = None
        dia_cierre: int | None = None
        dia_vencimiento: int | None = None

        if tipo == "debito":
            if (
                self.limite.strip()
                or self.dia_cierre.strip()
                or self.dia_vencimiento.strip()
            ):
                self.error = "En débito, límite/cierre/vencimiento deben estar vacíos"
                return False, {}
        else:
            try:
                limite = self._parse_float_or_none(self.limite)
                dia_cierre = self._parse_int_or_none(self.dia_cierre)
                dia_vencimiento = self._parse_int_or_none(self.dia_vencimiento)
            except ValueError:
                self.error = "Campos de crédito inválidos"
                return False, {}

            if limite is None or dia_cierre is None or dia_vencimiento is None:
                self.error = "En crédito, límite/cierre/vencimiento son obligatorios"
                return False, {}

            if limite < 0:
                self.error = "El límite debe ser mayor o igual a 0"
                return False, {}

            if not (1 <= dia_cierre <= 31) or not (1 <= dia_vencimiento <= 31):
                self.error = "Día de cierre y vencimiento deben estar entre 1 y 31"
                return False, {}

        auth = await self.get_state(AuthState)
        usuario_id = auth.user_id
        if not usuario_id:
            self.error = "Sesión inválida"
            return False, {}

        if tarjeta_principal_id is not None:
            with rx.session() as session:
                principal = session.get(Tarjeta, tarjeta_principal_id)
                if not principal:
                    self.error = "La tarjeta principal no existe"
                    return False, {}

                if principal.tipo != tipo:
                    self.error = (
                        "La extensión debe tener el mismo tipo que la principal"
                    )
                    return False, {}

        return True, {
            "nombre": nombre,
            "banco": banco,
            "tipo": tipo,
            "tarjeta_principal_id": tarjeta_principal_id,
            "limite": limite,
            "dia_cierre": dia_cierre,
            "dia_vencimiento": dia_vencimiento,
            "usuario_id": usuario_id,
        }

    async def save(self) -> Any:
        self._clear_messages()

        ok, payload = await self._validar()
        if not ok:
            return rx.noop()

        with rx.session() as session:
            if self.tarjeta_id_editando is None:
                tarjeta = Tarjeta(**payload)
                session.add(tarjeta)
                session.commit()
                session.refresh(tarjeta)
                self.success = "Tarjeta creada"
            else:
                tarjeta = session.get(Tarjeta, self.tarjeta_id_editando)
                if not tarjeta or tarjeta.usuario_id != payload["usuario_id"]:
                    self.error = "Tarjeta no encontrada"
                    return rx.noop()

                tarjeta.nombre = payload["nombre"]
                tarjeta.banco = payload["banco"]
                tarjeta.tipo = payload["tipo"]
                tarjeta.tarjeta_principal_id = payload["tarjeta_principal_id"]
                tarjeta.limite = payload["limite"]
                tarjeta.dia_cierre = payload["dia_cierre"]
                tarjeta.dia_vencimiento = payload["dia_vencimiento"]

                session.add(tarjeta)
                session.commit()
                self.success = "Tarjeta actualizada"

        self._reset_form()
        return await self.load_tarjetas()

    async def delete(self, tarjeta_id: int) -> Any:
        self._clear_messages()

        auth = await self.get_state(AuthState)
        usuario_id = auth.user_id
        if not usuario_id:
            return rx.redirect("/login")

        with rx.session() as session:
            tarjeta = session.get(Tarjeta, tarjeta_id)
            if not tarjeta or tarjeta.usuario_id != usuario_id:
                self.error = "Tarjeta no encontrada"
                return rx.noop()

            session.delete(tarjeta)
            session.commit()

        self.success = "Tarjeta eliminada"
        return await self.load_tarjetas()
