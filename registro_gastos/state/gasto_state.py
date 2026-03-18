from __future__ import annotations

from calendar import monthrange
from datetime import date
from typing import Any

import reflex as rx
from sqlmodel import or_, select

from registro_gastos.models.categoria import Categoria
from registro_gastos.models.cuota import Cuota
from registro_gastos.models.gasto import Gasto
from registro_gastos.models.tarjeta import Tarjeta
from registro_gastos.seed import seed_categorias
from registro_gastos.state.auth_state import AuthState


class GastoState(rx.State):
    gastos: list[Gasto] = []
    tarjetas: list[Tarjeta] = []
    tarjetas_options: list[str] = []
    tarjetas_form_options: list[str] = []
    categorias: list[Categoria] = []
    categorias_options: list[str] = []
    categorias_filtro_options: list[str] = ["0|Todas las categorías"]

    # Filtros
    categoria_id_filtro: str = "0|Todas las categorías"
    forma_pago_filtro: str = "todas"  # todas, efectivo, debito, credito
    fecha_inicio_filtro: str = ""
    fecha_fin_filtro: str = ""
    monto_min_filtro: str = ""
    monto_max_filtro: str = ""

    tarjeta_id: str = ""  # filtro / selección actual
    tarjeta_es_titular: bool = False
    cuotas_resumen: dict[str, str] = {}

    @rx.var
    def tarjetas_filtradas(self) -> list[Tarjeta]:
        # Aseguramos que tarjetas sea una lista antes de iterar para evitar errores de compilación
        if not isinstance(self.tarjetas, list):
            return []
        return [t for t in self.tarjetas if t.tipo == self.forma_pago]

    def set_categoria_id_filtro(self, value: str) -> Any:
        self.categoria_id_filtro = value
        return GastoState.load_gastos

    def set_forma_pago_filtro(self, value: str) -> Any:
        self.forma_pago_filtro = value
        return GastoState.load_gastos

    def set_fecha_inicio_filtro(self, value: str) -> Any:
        self.fecha_inicio_filtro = value
        return GastoState.load_gastos

    def set_fecha_fin_filtro(self, value: str) -> Any:
        self.fecha_fin_filtro = value
        return GastoState.load_gastos

    def set_monto_min_filtro(self, value: str) -> Any:
        self.monto_min_filtro = value
        return GastoState.load_gastos

    def set_monto_max_filtro(self, value: str) -> Any:
        self.monto_max_filtro = value
        return GastoState.load_gastos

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

    mostrar_formulario: bool = False
    mostrar_filtros: bool = False

    def toggle_formulario(self):
        self.mostrar_formulario = not self.mostrar_formulario
        if not self.mostrar_formulario:
            self._reset_form()

    def toggle_filtros(self):
        self.mostrar_filtros = not self.mostrar_filtros

    @rx.var
    def filtros_activos_count(self) -> int:
        count = 0
        if self.categoria_id_filtro and not self.categoria_id_filtro.startswith("0|"):
            count += 1
        if self.forma_pago_filtro != "todas":
            count += 1
        if self.fecha_inicio_filtro:
            count += 1
        if self.fecha_fin_filtro:
            count += 1
        if self.monto_min_filtro:
            count += 1
        if self.monto_max_filtro:
            count += 1
        return count

    def limpiar_filtros(self):
        self.categoria_id_filtro = "0|Todas las categorías"
        self.forma_pago_filtro = "todas"
        self.fecha_inicio_filtro = ""
        self.fecha_fin_filtro = ""
        self.monto_min_filtro = ""
        self.monto_max_filtro = ""
        return GastoState.load_gastos

    def set_tarjeta_id(self, value: str) -> None:
        self.tarjeta_id = value

    def set_monto(self, value: str) -> None:
        self.monto = value

    def set_fecha(self, value: str) -> None:
        self.fecha = value

    def set_mostrar_formulario(self, value: bool) -> None:
        self.mostrar_formulario = value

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
        self.categorias_filtro_options = ["0|Todas las categorías"] + self.categorias_options
        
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

    def _add_months(self, base: date, months: int) -> date:
        month0 = (base.month - 1) + months
        year = base.year + (month0 // 12)
        month = (month0 % 12) + 1
        day = min(base.day, monthrange(year, month)[1])
        return date(year, month, day)

    def _sync_cuotas(self, session: Any, gasto: Gasto) -> None:
        existentes = list(
            session.exec(select(Cuota).where(Cuota.gasto_id == gasto.id)).all()
        )
        existentes_por_numero = {c.numero_cuota: c for c in existentes}

        for c in existentes:
            session.delete(c)

        session.flush()

        cantidad = int(gasto.cantidad_cuotas)
        monto_por_cuota = float(gasto.monto) / float(cantidad)

        nuevas: list[Cuota] = []
        for n in range(1, cantidad + 1):
            anterior = existentes_por_numero.get(n)
            nuevas.append(
                Cuota(
                    gasto_id=gasto.id,
                    numero_cuota=n,
                    monto=monto_por_cuota,
                    fecha_vencimiento=self._add_months(gasto.fecha, n - 1),
                    pagada=bool(anterior.pagada) if anterior else False,
                )
            )

        session.add_all(nuevas)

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
        self.tarjetas_form_options = self.tarjetas_options

        return None

    async def load_recientes(self) -> Any:
        self._clear_messages()
        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            return rx.redirect("/login")

        with rx.session() as session:
            self.gastos = list(
                session.exec(
                    select(Gasto)
                    .where(Gasto.usuario_id == user_id)
                    .order_by(Gasto.fecha.desc(), Gasto.created_at.desc())
                    .limit(5)
                ).all()
            )
        return None

    async def load_gastos(self) -> Any:
        self._clear_messages()

        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            return rx.redirect("/login")

        tarjeta_id_str = (self.tarjeta_id or "").strip()
        
        with rx.session() as session:
            if not tarjeta_id_str:
                # Cargar todos los gastos realizados por el usuario
                query = select(Gasto).where(Gasto.usuario_id == user_id)
                self.tarjeta_es_titular = False
            else:
                try:
                    tarjeta_id = int(tarjeta_id_str)
                    query = self._query_gastos_con_permisos(user_id, tarjeta_id)
                except ValueError:
                    self.error = "Tarjeta inválida"
                    self.tarjeta_es_titular = False
                    self.gastos = []
                    return None

            # Aplicar filtros adicionales
            if self.categoria_id_filtro and not self.categoria_id_filtro.startswith("0|"):
                try:
                    cat_id = self._parse_categoria_id_from_option(self.categoria_id_filtro)
                    query = query.where(Gasto.categoria_id == cat_id)
                except ValueError:
                    pass

            if self.forma_pago_filtro != "todas":
                query = query.where(Gasto.forma_pago == self.forma_pago_filtro)

            if self.fecha_inicio_filtro:
                try:
                    query = query.where(Gasto.fecha >= date.fromisoformat(self.fecha_inicio_filtro))
                except ValueError:
                    pass

            if self.fecha_fin_filtro:
                try:
                    query = query.where(Gasto.fecha <= date.fromisoformat(self.fecha_fin_filtro))
                except ValueError:
                    pass

            if self.monto_min_filtro:
                try:
                    m_min = self._parse_float(self.monto_min_filtro)
                    query = query.where(Gasto.monto >= m_min)
                except ValueError:
                    pass

            if self.monto_max_filtro:
                try:
                    m_max = self._parse_float(self.monto_max_filtro)
                    query = query.where(Gasto.monto <= m_max)
                except ValueError:
                    pass

            self.gastos = list(session.exec(query.order_by(Gasto.fecha.desc(), Gasto.created_at.desc())).all())

            gasto_ids = [g.id for g in self.gastos]
            resumen: dict[str, str] = {}

            if gasto_ids:
                cuotas = list(
                    session.exec(
                        select(Cuota).where(Cuota.gasto_id.in_(gasto_ids))
                    ).all()
                )
                cuotas_por_gasto: dict[int, list[Cuota]] = {}
                for c in cuotas:
                    cuotas_por_gasto.setdefault(c.gasto_id, []).append(c)

                for g in self.gastos:
                    items = cuotas_por_gasto.get(g.id, [])
                    total = len(items)
                    pagadas = sum(1 for c in items if c.pagada)
                    monto_cuota = (
                        items[0].monto if items else (float(g.monto) / int(g.cantidad_cuotas))
                    )
                    if total > 1:
                        resumen[str(g.id)] = f"{pagadas}/{total} | ${monto_cuota:.2f}"
                    else:
                        resumen[str(g.id)] = ""
            self.cuotas_resumen = resumen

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

        if forma_pago != "credito" and cantidad_cuotas != 1:
            self.error = "Solo crédito puede ser en cuotas"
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

            if tarjeta_id_form is not None:
                tarjeta = session.get(Tarjeta, tarjeta_id_form)
                if not tarjeta:
                    self.error = "Tarjeta no encontrada"
                    return rx.noop()

                if tarjeta.usuario_id != user_id:
                    self.error = "No tenés permisos para usar esa tarjeta"
                    return rx.noop()

                if forma_pago == "debito" and tarjeta.tipo != "debito":
                    self.error = "La tarjeta seleccionada no es débito"
                    return rx.noop()

                if forma_pago == "credito" and tarjeta.tipo != "credito":
                    self.error = "La tarjeta seleccionada no es crédito"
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
                session.refresh(gasto)

                self._sync_cuotas(session, gasto)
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

                self._sync_cuotas(session, gasto)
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

            cuotas = list(
                session.exec(select(Cuota).where(Cuota.gasto_id == gasto.id)).all()
            )
            for c in cuotas:
                session.delete(c)

            session.delete(gasto)
            session.commit()

        self.success = "Gasto eliminado"
        return await self.load_gastos()
