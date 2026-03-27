from __future__ import annotations
from datetime import date
from calendar import monthrange
from typing import Any
import reflex as rx
from sqlmodel import select

from registro_gastos.models.gasto import Gasto
from registro_gastos.models.cuota import Cuota
from registro_gastos.models.categoria import Categoria
from registro_gastos.models.tarjeta import Tarjeta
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
    tarjetas_filtradas: list[Tarjeta] = []

    def set_monto(self, value: str): self.monto = value
    def set_fecha(self, value: str): self.fecha = value
    def set_descripcion(self, value: str): self.descripcion = value
    
    async def set_forma_pago(self, value: str):
        self.forma_pago = value
        await self.actualizar_tarjetas_filtradas()

    def set_cantidad_cuotas(self, value: str): self.cantidad_cuotas = value
    def set_categoria_option(self, value: str): self.categoria_option = value
    def set_tarjeta_id_form(self, value: str): self.tarjeta_id_form = value

    async def actualizar_tarjetas_filtradas(self):
        from .gasto_state import GastoState
        parent = await self.get_state(GastoState)
        if not isinstance(parent.tarjetas, list):
            self.tarjetas_filtradas = []
        else:
            self.tarjetas_filtradas = [t for t in parent.tarjetas if t.tipo == self.forma_pago]

    def toggle_formulario(self):
        self.mostrar_formulario = not self.mostrar_formulario
        if not self.mostrar_formulario:
            self._reset_form()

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

    def _get_vencimiento(self, base_date: date, dia_vencimiento: int, months_to_add: int) -> date:
        # Sumamos los meses
        month0 = (base_date.month - 1) + months_to_add
        year = base_date.year + (month0 // 12)
        month = (month0 % 12) + 1
        
        # El día de vencimiento no puede exceder el máximo del mes
        last_day = monthrange(year, month)[1]
        day = min(dia_vencimiento, last_day)
        
        vencimiento = date(year, month, day)
        
        # Si la fecha base (del gasto) es posterior al vencimiento de este mes,
        # la primera cuota debería pasar al mes siguiente.
        if months_to_add == 0 and base_date > vencimiento:
            return self._get_vencimiento(base_date, dia_vencimiento, 1)
            
        return vencimiento

    def _sync_cuotas(self, session: Any, gasto: Gasto, tarjeta: Tarjeta | None) -> None:
        # Borrar cuotas existentes
        existentes = session.exec(select(Cuota).where(Cuota.gasto_id == gasto.id)).all()
        existentes_por_numero = {c.numero_cuota: c for c in existentes}
        for c in existentes:
            session.delete(c)
        session.flush()

        # Crear nuevas cuotas
        cantidad = int(gasto.cantidad_cuotas)
        monto_total = float(gasto.monto)
        monto_por_cuota = round(monto_total / cantidad, 2)
        ajuste_ultima = round(monto_total - (monto_por_cuota * cantidad), 2)

        dia_venc = tarjeta.dia_vencimiento if tarjeta and tarjeta.dia_vencimiento else gasto.fecha.day

        for n in range(1, cantidad + 1):
            anterior = existentes_por_numero.get(n)
            monto_cuota = monto_por_cuota
            if n == cantidad:
                monto_cuota += ajuste_ultima

            fecha_venc = self._get_vencimiento(gasto.fecha, dia_venc, n - 1)

            session.add(
                Cuota(
                    gasto_id=gasto.id,
                    numero_cuota=n,
                    monto=monto_cuota,
                    fecha_vencimiento=fecha_venc,
                    pagada=bool(anterior.pagada) if anterior else False,
                )
            )

    def start_create(self) -> None:
        self._clear_messages()
        self._reset_form()
        self.fecha = date.today().isoformat()

    async def start_edit(self, gasto_id: int) -> None:
        from .gasto_state import GastoState
        self._clear_messages()
        auth = await self.get_state(AuthState)
        if not auth.user_id: return

        with rx.session() as session:
            gasto = session.get(Gasto, gasto_id)
            if not gasto:
                self.error = "Gasto no encontrado"
                return

            gasto_state = await self.get_state(GastoState)
            if not gasto_state._puede_editar_gasto(auth.user_id, gasto):
                self.error = "No tenés permisos para editar este gasto"
                return

            self.gasto_id_editando = gasto.id
            self.monto = str(gasto.monto)
            self.fecha = gasto.fecha.isoformat() if gasto.fecha else ""
            self.descripcion = gasto.descripcion or ""
            self.forma_pago = gasto.forma_pago
            self.cantidad_cuotas = str(gasto.cantidad_cuotas)
            
            categoria = session.get(Categoria, gasto.categoria_id)
            self.categoria_option = f"{categoria.id}|{categoria.icono} {categoria.nombre}" if categoria else ""
            self.tarjeta_id_form = "" if gasto.tarjeta_id is None else str(gasto.tarjeta_id)

    async def save(self) -> Any:
        from .gasto_state import GastoState
        self._clear_messages()
        auth = await self.get_state(AuthState)
        if not auth.user_id: return rx.redirect("/login")

        try:
            monto = self._parse_float(self.monto)
            fecha = self._parse_date_or_none(self.fecha) or date.today()
            cantidad_cuotas = self._parse_int(self.cantidad_cuotas)
            categoria_id = self._parse_categoria_id_from_option(self.categoria_option)
            tarjeta_id_form = self._parse_int_or_none(self.tarjeta_id_form)
        except (ValueError, TypeError):
            self.error = "Datos inválidos"
            return rx.noop()

        # Validaciones básicas
        if monto <= 0:
            self.error = "El monto debe ser mayor a cero"
            return rx.noop()
        if cantidad_cuotas < 1:
            self.error = "Cantidad de cuotas debe ser >= 1"
            return rx.noop()
        if self.forma_pago != "credito" and cantidad_cuotas != 1:
            self.error = "Solo crédito puede ser en cuotas"
            return rx.noop()
        if self.forma_pago == "efectivo" and tarjeta_id_form is not None:
            self.error = "Si es efectivo, tarjeta debe estar vacía"
            return rx.noop()
        if self.forma_pago in ("debito", "credito") and tarjeta_id_form is None:
            self.error = "Si es débito/crédito, tarjeta es obligatoria"
            return rx.noop()

        with rx.session() as session:
            try:
                # Validar permisos de categoría
                categoria = session.get(Categoria, categoria_id)
                if not categoria or not (categoria.es_predefinida or categoria.usuario_id == auth.user_id):
                    self.error = "Categoría no válida"
                    return rx.noop()

                tarjeta = None
                if tarjeta_id_form:
                    tarjeta = session.get(Tarjeta, tarjeta_id_form)
                    if not tarjeta or tarjeta.usuario_id != auth.user_id:
                        self.error = "Tarjeta no válida"
                        return rx.noop()
                    if (self.forma_pago == "debito" and tarjeta.tipo != "debito") or (self.forma_pago == "credito" and tarjeta.tipo != "credito"):
                        self.error = f"La tarjeta seleccionada no es {self.forma_pago}"
                        return rx.noop()

                if self.gasto_id_editando is None:
                    gasto = Gasto(
                        monto=monto, fecha=fecha, descripcion=self.descripcion.strip() or None,
                        forma_pago=self.forma_pago, cantidad_cuotas=cantidad_cuotas,
                        usuario_id=auth.user_id, categoria_id=categoria_id, tarjeta_id=tarjeta_id_form
                    )
                    session.add(gasto)
                    session.flush() # Para obtener el ID del gasto
                    self._sync_cuotas(session, gasto, tarjeta)
                    self.success = "Gasto creado"
                else:
                    gasto = session.get(Gasto, self.gasto_id_editando)
                    gasto_state = await self.get_state(GastoState)
                    if not gasto or not gasto_state._puede_editar_gasto(auth.user_id, gasto):
                        self.error = "No podés editar este gasto"
                        return rx.noop()
                    
                    gasto.monto, gasto.fecha, gasto.forma_pago = monto, fecha, self.forma_pago
                    gasto.descripcion = self.descripcion.strip() or None
                    gasto.cantidad_cuotas, gasto.categoria_id, gasto.tarjeta_id = cantidad_cuotas, categoria_id, tarjeta_id_form
                    
                    session.add(gasto)
                    self._sync_cuotas(session, gasto, tarjeta)
                    self.success = "Gasto actualizado"
                
                session.commit()
            except Exception as e:
                session.rollback()
                self.error = f"Error al guardar: {str(e)}"
                return rx.noop()

        self._reset_form()
        from .gasto_state import GastoState
        return GastoState.load_gastos

    async def delete(self, gasto_id: int) -> Any:
        from .gasto_state import GastoState
        self._clear_messages()
        auth = await self.get_state(AuthState)
        if not auth.user_id: return rx.redirect("/login")

        with rx.session() as session:
            gasto = session.get(Gasto, gasto_id)
            gasto_state = await self.get_state(GastoState)
            if not gasto or not gasto_state._puede_editar_gasto(auth.user_id, gasto):
                self.error = "No podés eliminar este gasto"
                return rx.noop()

            # Borrar cuotas primero
            session.exec(select(Cuota).where(Cuota.gasto_id == gasto.id)).all()
            for c in session.exec(select(Cuota).where(Cuota.gasto_id == gasto.id)).all():
                session.delete(c)
            
            session.delete(gasto)
            session.commit()

        self.success = "Gasto eliminado"
        from .gasto_state import GastoState
        return GastoState.load_gastos
