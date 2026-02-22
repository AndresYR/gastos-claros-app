from __future__ import annotations

from datetime import date
from typing import Any

import reflex as rx
from pydantic import Field
from sqlmodel import or_, select

from registro_gastos.models.categoria import Categoria
from registro_gastos.models.gasto import Gasto
from registro_gastos.models.tarjeta import Tarjeta
from registro_gastos.seed import seed_categorias
from registro_gastos.state.auth_state import AuthState


class GastoState(rx.State):
    gastos: list[Gasto] = Field(default_factory=list)

    tarjetas: list[Tarjeta] = Field(default_factory=list)

    tarjetas_options: list[str] = Field(default_factory=list)

    categorias: list[Categoria] = Field(default_factory=list)

    categorias_options: list[str] = Field(default_factory=list)

    tarjeta_id: str = ""  # filtro / selección actual

    tarjeta_es_titular: bool = False

    def set_categoria_option(self, value: str) -> None:
        self.categoria_option = value

    def set_tarjeta_id_form(self, value: str) -> None:
        self.tarjeta_id_form = value

    def set_descripcion(self, value: str) -> None:
        self.descripcion = value

    def set_forma_pago(self, value: str) -> None:
        self.forma_pago = value

    def set_cantidad_cuotas(self, value: str) -> None:
        self.cantidad_cuotas = value

    gasto_id_editando: int | None = None

    monto: str = ""
    fecha: str = ""  # YYYY-MM-DD
    descripcion: str = ""
    forma_pago: str = "efectivo"  # efectivo | debito | credito
    cantidad_cuotas: str = "1"
    categoria_option: str = ""
    tarjeta_id_form: str = ""  # para el alta/edición

    error: str = ""
    success: str = ""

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

    def _parse_int(self, value: str) -> int:
        return int((value or "").strip())

    def _parse_categoria_id_from_option(self, option_value: str) -> int:
        raw = (option_value or "").strip()
        if not raw:
            raise ValueError("empty")
        return self._parse_int(raw.split("|", 1)[0])

    def _parse_int_or_none(self, value: str) -> int | None:
        value = (value or "").strip()
        if not value:
            return None
        return int(value)

    async def load_categorias(self) -> Any:
        seed_categorias()

        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            return rx.redirect("/login")

        with rx.session() as session:
            self.categorias = list(
                session.exec(
                    select(Categoria)
                    .where(
                        or_(
                            Categoria.es_predefinida == True,  # noqa: E712
                            Categoria.usuario_id == user_id,
                        )
                    )
                    .order_by(Categoria.es_predefinida.desc(), Categoria.nombre.asc())
                ).all()
            )

        self.categorias_options = [
            f"{c.id}|{c.icono} {c.nombre}" for c in self.categorias
        ]
        if not self.categoria_option and self.categorias_options:
            self.categoria_option = self.categorias_options[0]

        return None

    def _parse_float(self, value: str) -> float:
        return float((value or "").strip().replace(",", "."))

    def _parse_date_or_none(self, value: str) -> date | None:
        value = (value or "").strip()
        if not value:
            return None
        return date.fromisoformat(value)

    def _puede_editar_gasto(self, user_id: str, gasto: Gasto) -> bool:
        if gasto.usuario_id == user_id:
            return True

        if gasto.tarjeta_id is None:
            return False

        with rx.session() as session:
            tarjeta = session.get(Tarjeta, gasto.tarjeta_id)
            if not tarjeta:
                return False

            if tarjeta.tarjeta_principal_id is None and tarjeta.usuario_id == user_id:
                return True

        return False

    def _query_gastos_con_permisos(self, user_id: str, tarjeta_id: int) -> Any:
        tarjeta = None
        with rx.session() as session:
            tarjeta = session.get(Tarjeta, tarjeta_id)

            if not tarjeta:
                self.tarjeta_es_titular = False
                return select(Gasto).where(False)

            # Titular: ve sus gastos + extensiones
            if tarjeta.tarjeta_principal_id is None:
                if tarjeta.usuario_id != user_id:
                    self.tarjeta_es_titular = False
                    return select(Gasto).where(False)

                self.tarjeta_es_titular = True

                extensiones_subq = select(Tarjeta.id).where(
                    Tarjeta.tarjeta_principal_id == tarjeta_id
                )

                return select(Gasto).where(
                    or_(
                        Gasto.tarjeta_id == tarjeta_id,
                        Gasto.tarjeta_id.in_(extensiones_subq),
                    )
                )

            # Extensión: ve sus gastos + gastos titular si compartir_gastos
            if tarjeta.usuario_id != user_id:
                self.tarjeta_es_titular = False
                return select(Gasto).where(False)

            self.tarjeta_es_titular = False

            principal = session.get(Tarjeta, tarjeta.tarjeta_principal_id)
            if not principal:
                return select(Gasto).where(Gasto.tarjeta_id == tarjeta_id)

            if principal.compartir_gastos:
                return select(Gasto).where(
                    or_(
                        Gasto.tarjeta_id == tarjeta_id, Gasto.tarjeta_id == principal.id
                    )
                )

            return select(Gasto).where(Gasto.tarjeta_id == tarjeta_id)

    async def load_tarjetas(self) -> Any:
        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            return rx.redirect("/login")

        with rx.session() as session:
            self.tarjetas = list(
                session.exec(
                    select(Tarjeta)
                    .where(Tarjeta.usuario_id == user_id)
                    .order_by(Tarjeta.created_at.desc())
                ).all()
            )

        self.tarjetas_options = [str(t.id) for t in self.tarjetas]

        if not self.tarjeta_id and self.tarjetas:
            self.tarjeta_id = str(self.tarjetas[0].id)

        return None

    async def load_gastos(self) -> Any:
        self._clear_messages()

        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            return rx.redirect("/login")

        tarjeta_id_str = (self.tarjeta_id or "").strip()
        if not tarjeta_id_str:
            self.gastos = []
            self.tarjeta_es_titular = False
            return None

        try:
            tarjeta_id = int(tarjeta_id_str)
        except ValueError:
            self.error = "Tarjeta inválida"
            self.tarjeta_es_titular = False
            return None

        query = self._query_gastos_con_permisos(user_id, tarjeta_id)

        with rx.session() as session:
            self.gastos = list(session.exec(query.order_by(Gasto.fecha.desc())).all())

        return None

    def start_create(self) -> None:
        self._clear_messages()
        self._reset_form()

    async def start_edit(self, gasto_id: int) -> None:
        self._clear_messages()

        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            return

        with rx.session() as session:
            gasto = session.get(Gasto, gasto_id)
            if not gasto:
                self.error = "Gasto no encontrado"
                return

            if not self._puede_editar_gasto(user_id, gasto):
                self.error = "No tenés permisos para editar este gasto"
                return

            self.gasto_id_editando = gasto.id
            self.monto = str(gasto.monto)
            self.fecha = gasto.fecha.isoformat() if gasto.fecha else ""
            self.descripcion = gasto.descripcion or ""
            self.forma_pago = gasto.forma_pago
            self.cantidad_cuotas = str(gasto.cantidad_cuotas)
            categoria = session.get(Categoria, gasto.categoria_id)
            if categoria:
                self.categoria_option = (
                    f"{categoria.id}|{categoria.icono} {categoria.nombre}"
                )
            else:
                self.categoria_option = ""
            self.tarjeta_id_form = (
                "" if gasto.tarjeta_id is None else str(gasto.tarjeta_id)
            )

    async def save(self) -> Any:
        self._clear_messages()

        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            return rx.redirect("/login")

        try:
            monto = self._parse_float(self.monto)
        except ValueError:
            self.error = "Monto inválido"
            return rx.noop()

        fecha = self._parse_date_or_none(self.fecha) or date.today()

        forma_pago = (self.forma_pago or "").strip()
        if forma_pago not in ("efectivo", "debito", "credito"):
            self.error = "Forma de pago inválida"
            return rx.noop()

        try:
            cantidad_cuotas = self._parse_int(self.cantidad_cuotas)
        except ValueError:
            self.error = "Cantidad de cuotas inválida"
            return rx.noop()

        if cantidad_cuotas < 1:
            self.error = "Cantidad de cuotas debe ser >= 1"
            return rx.noop()

        try:
            categoria_id = self._parse_categoria_id_from_option(self.categoria_option)
        except ValueError:
            self.error = "Categoría inválida"
            return rx.noop()

        try:
            tarjeta_id_form = self._parse_int_or_none(self.tarjeta_id_form)
        except ValueError:
            self.error = "Tarjeta inválida"
            return rx.noop()

        if forma_pago == "efectivo" and tarjeta_id_form is not None:
            self.error = "Si es efectivo, tarjeta debe estar vacía"
            return rx.noop()

        if forma_pago in ("debito", "credito") and tarjeta_id_form is None:
            self.error = "Si es débito/crédito, tarjeta es obligatoria"
            return rx.noop()

        with rx.session() as session:
            categoria = session.get(Categoria, categoria_id)
            if not categoria:
                self.error = "Categoría no encontrada"
                return rx.noop()

            if not (categoria.es_predefinida or categoria.usuario_id == user_id):
                self.error = "No tenés permisos para usar esa categoría"
                return rx.noop()

            if self.gasto_id_editando is None:
                gasto = Gasto(
                    monto=monto,
                    fecha=fecha,
                    descripcion=(self.descripcion or "").strip() or None,
                    forma_pago=forma_pago,
                    cantidad_cuotas=cantidad_cuotas,
                    usuario_id=user_id,
                    categoria_id=categoria_id,
                    tarjeta_id=tarjeta_id_form,
                )
                session.add(gasto)
                session.commit()
                self.success = "Gasto creado"
            else:
                gasto = session.get(Gasto, self.gasto_id_editando)
                if not gasto:
                    self.error = "Gasto no encontrado"
                    return rx.noop()

                if not self._puede_editar_gasto(user_id, gasto):
                    self.error = "No tenés permisos para editar este gasto"
                    return rx.noop()

                gasto.monto = monto
                gasto.fecha = fecha
                gasto.descripcion = (self.descripcion or "").strip() or None
                gasto.forma_pago = forma_pago
                gasto.cantidad_cuotas = cantidad_cuotas
                gasto.categoria_id = categoria_id
                gasto.tarjeta_id = tarjeta_id_form

                session.add(gasto)
                session.commit()
                self.success = "Gasto actualizado"

        self._reset_form()
        return await self.load_gastos()

    async def delete(self, gasto_id: int) -> Any:
        self._clear_messages()

        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            return rx.redirect("/login")

        with rx.session() as session:
            gasto = session.get(Gasto, gasto_id)
            if not gasto:
                self.error = "Gasto no encontrado"
                return rx.noop()

            if not self._puede_editar_gasto(user_id, gasto):
                self.error = "No tenés permisos para eliminar este gasto"
                return rx.noop()

            session.delete(gasto)
            session.commit()

        self.success = "Gasto eliminado"
        return await self.load_gastos()
