from __future__ import annotations

from typing import Any

import reflex as rx
from pydantic import Field
from sqlmodel import select, and_

from registro_gastos.models.tarjeta import Tarjeta
from registro_gastos.models.usuario import Usuario
from registro_gastos.state.auth_state import AuthState
from registro_gastos.state.vinculo_state import VinculoState


class TarjetaState(rx.State):
    tarjetas: list[Tarjeta] = Field(default_factory=list)

    extensiones: list[Tarjeta] = Field(default_factory=list)

    tarjeta_principal_seleccionada_id: int | None = None

    tarjeta_id_editando: int | None = None

    nombre: str = ""
    banco: str = ""
    tipo: str = "debito"  # "debito" | "credito"
    tarjeta_principal_id: str = ""  # input string; se convierte a int | None

    limite: str = ""
    dia_cierre: str = ""
    dia_vencimiento: str = ""

    compartir_gastos: bool = False

    # Para el modal de extensión
    beneficiario_id: str = ""
    extension_nombre: str = ""
    extension_error: str = ""
    extension_success: str = ""
    mostrar_modal_extension: bool = False

    error: str = ""
    success: str = ""

    mostrar_formulario: bool = False

    def set_nombre(self, value: str): self.nombre = value
    def set_banco(self, value: str): self.banco = value
    def set_tipo(self, value: str): self.tipo = value
    def set_limite(self, value: str): self.limite = value
    def set_dia_cierre(self, value: str): self.dia_cierre = value
    def set_dia_vencimiento(self, value: str): self.dia_vencimiento = value
    def set_compartir_gastos(self, value: bool): self.compartir_gastos = value
    def set_mostrar_formulario(self, value: bool): self.mostrar_formulario = value
    def set_extension_nombre(self, value: str): self.extension_nombre = value
    def set_beneficiario_id(self, value: str): self.beneficiario_id = value
    
    def toggle_modal_extension(self, tarjeta_id: Any = None):
        """Alterna el modal de extensión. Ignora el argumento si es un evento de Reflex."""
        if not isinstance(tarjeta_id, int):
            tarjeta_id = None
            
        self.mostrar_modal_extension = not self.mostrar_modal_extension
        if self.mostrar_modal_extension and tarjeta_id:
            self.tarjeta_principal_seleccionada_id = tarjeta_id
            self._clear_messages()
            # Pre-cargar vínculos si es necesario
            return VinculoState.cargar_vinculos
        else:
            self.beneficiario_id = ""
            self.extension_nombre = ""

    def toggle_formulario(self):
        self.mostrar_formulario = not self.mostrar_formulario
        if not self.mostrar_formulario:
            self._reset_form()

    def _clear_messages(self) -> None:
        self.error = ""
        self.success = ""
        self.extension_error = ""
        self.extension_success = ""
        self.usuario_encontrado_nombre = ""

    def _reset_form(self) -> None:
        self.tarjeta_id_editando = None
        self.nombre = ""
        self.banco = ""
        self.tipo = "debito"
        self.tarjeta_principal_id = ""
        self.limite = ""
        self.dia_cierre = ""
        self.dia_vencimiento = ""
        self.compartir_gastos = False

        self.extension_nombre = ""
        self.beneficiario_id = ""

    def _parse_int_or_none(self, value: str) -> int | None:
        value = (value or "").strip()
        if not value:
            return None
        return int(value)

    async def seleccionar_tarjeta_principal(self, tarjeta_principal_id: int) -> Any:
        self.tarjeta_principal_seleccionada_id = tarjeta_principal_id
        return await self.load_extensiones(tarjeta_principal_id)

    async def load_extensiones(self, tarjeta_principal_id: int) -> Any:
        self.extension_error = ""
        self.extension_success = ""

        auth = await self.get_state(AuthState)
        usuario_id = auth.user_id
        if not usuario_id:
            return rx.redirect("/login")

        with rx.session() as session:
            principal = session.get(Tarjeta, tarjeta_principal_id)
            if not principal or principal.usuario_id != usuario_id:
                self.extensiones = []
                return None

            self.extensiones = list(
                session.exec(
                    select(Tarjeta)
                    .where(Tarjeta.tarjeta_principal_id == tarjeta_principal_id)
                    .order_by(Tarjeta.created_at.desc())
                ).all()
            )

        return None

    async def crear_extension(self, form_data: dict) -> Any:
        self.extension_error = ""
        self.extension_success = ""

        nombre = (form_data.get("extension_nombre") or "").strip()
        
        # El beneficiario_id viene en formato "UUID|Nombre" desde el select
        raw_beneficiario = self.beneficiario_id
        beneficiario_id = None
        if raw_beneficiario and "|" in raw_beneficiario:
            beneficiario_id = raw_beneficiario.split("|")[0]
        elif raw_beneficiario:
            beneficiario_id = raw_beneficiario
            
        tarjeta_principal_id = self.tarjeta_principal_seleccionada_id

        if not nombre or not beneficiario_id or not tarjeta_principal_id:
            self.extension_error = "El nombre y el beneficiario son obligatorios"
            return rx.noop()

        auth = await self.get_state(AuthState)
        usuario_actual_id = auth.user_id
        if not usuario_actual_id:
            return rx.redirect("/login")

        with rx.session() as session:
            # Verificar beneficiario (debería existir si viene del select de vínculos)
            usuario_ext = session.get(Usuario, beneficiario_id)
            if not usuario_ext:
                self.extension_error = "Beneficiario no encontrado"
                return rx.noop()

            principal = session.get(Tarjeta, tarjeta_principal_id)
            if not principal or principal.usuario_id != usuario_actual_id:
                self.extension_error = "Tarjeta principal no válida"
                return rx.noop()

            # Evitar duplicados (opcional, pero recomendado)
            existe = session.exec(
                select(Tarjeta).where(
                    and_(
                        Tarjeta.usuario_id == beneficiario_id,
                        Tarjeta.tarjeta_principal_id == tarjeta_principal_id
                    )
                )
            ).first()
            if existe:
                self.extension_error = f"Este usuario ya tiene una extensión de la tarjeta {principal.nombre}"
                return rx.noop()

            extension = Tarjeta(
                nombre=nombre,
                banco=principal.banco,
                tipo="credito",
                usuario_id=usuario_ext.id,
                tarjeta_principal_id=principal.id,
                limite=principal.limite,
                dia_cierre=principal.dia_cierre,
                dia_vencimiento=principal.dia_vencimiento,
                compartir_gastos=False,
            )

            session.add(extension)
            session.commit()

            self.extension_success = f"Extensión creada exitosamente para {usuario_ext.nombre}"
            self.extension_nombre = ""
            self.beneficiario_id = ""

        return [
            TarjetaState.load_tarjetas,
            rx.wait_and_then(2000, TarjetaState.set_mostrar_modal_extension(False))
        ]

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

            self.compartir_gastos = bool(tarjeta.compartir_gastos)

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

        compartir_gastos = bool(self.compartir_gastos)

        # Si es extensión, no puede configurar compartir_gastos
        if tarjeta_principal_id is not None and compartir_gastos:
            self.error = "Solo la tarjeta titular puede compartir gastos"
            return False, {}

        return True, {
            "nombre": nombre,
            "banco": banco,
            "tipo": tipo,
            "tarjeta_principal_id": tarjeta_principal_id,
            "limite": limite,
            "dia_cierre": dia_cierre,
            "dia_vencimiento": dia_vencimiento,
            "compartir_gastos": compartir_gastos,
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
                tarjeta.compartir_gastos = payload["compartir_gastos"]

                session.add(tarjeta)
                session.commit()
                self.success = "Tarjeta actualizada"

        self.mostrar_formulario = False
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
