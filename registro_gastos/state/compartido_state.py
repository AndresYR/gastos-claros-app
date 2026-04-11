from __future__ import annotations

from datetime import date
from typing import List, Dict, Any

import reflex as rx
from sqlmodel import select, or_, and_

from registro_gastos.models import Gasto, Vinculo, Usuario, Categoria
from .auth_state import AuthState


class CompartidoState(rx.State):
    """Estado para la vista consolidada de gastos compartidos."""

    gastos: List[Dict[str, Any]] = []
    usuarios_vinculados: List[Usuario] = []

    # Filtros
    usuario_id_filtro: str = "todos"
    categoria_id_filtro: str = "0|Todas las categorías"

    error: str = ""
    is_loading_gastos: bool = False

    @rx.var
    def opciones_usuarios_filtro(self) -> List[str]:
        """Retorna la lista de IDs para el selector de filtros."""
        return ["todos"] + [u.id for u in self.usuarios_vinculados]

    async def cargar_datos(self):
        """Carga los usuarios vinculados y los gastos combinados."""
        self.is_loading_gastos = True
        auth_state = await self.get_state(AuthState)
        if not auth_state.user_id:
            self.is_loading_gastos = False
            return

        try:
            with rx.session() as session:
                # 1. Obtener usuarios vinculados
                statement_vinculos = select(Vinculo).where(
                    or_(
                        Vinculo.usuario_1_id == auth_state.user_id,
                        Vinculo.usuario_2_id == auth_state.user_id,
                    )
                )
                vinculos = session.exec(statement_vinculos).all()

                linked_ids = []
                for v in vinculos:
                    other_id = (
                        v.usuario_2_id
                        if v.usuario_1_id == auth_state.user_id
                        else v.usuario_1_id
                    )
                    linked_ids.append(other_id)

                if linked_ids:
                    statement_usuarios = select(Usuario).where(
                        Usuario.id.in_(linked_ids)
                    )
                    self.usuarios_vinculados = session.exec(statement_usuarios).all()
                else:
                    self.usuarios_vinculados = []

                # 2. Obtener gastos (propios + vinculados)
                all_allowed_ids = [auth_state.user_id] + linked_ids

                query = (
                    select(Gasto, Usuario, Categoria)
                    .join(Usuario, Gasto.usuario_id == Usuario.id)
                    .join(Categoria, Gasto.categoria_id == Categoria.id)
                    .where(Gasto.usuario_id.in_(all_allowed_ids))
                )

                if self.usuario_id_filtro != "todos":
                    query = query.where(Gasto.usuario_id == self.usuario_id_filtro)

                if self.categoria_id_filtro and not self.categoria_id_filtro.startswith(
                    "0|"
                ):
                    cat_id = int(self.categoria_id_filtro.split("|")[0])
                    query = query.where(Gasto.categoria_id == cat_id)

                results = session.exec(
                    query.order_by(Gasto.fecha.desc(), Gasto.created_at.desc())
                ).all()

                self.gastos = []
                for gasto, usuario, categoria in results:
                    self.gastos.append(
                        {
                            "id": gasto.id,
                            "monto": float(gasto.monto),
                            "fecha": gasto.fecha.isoformat(),
                            "descripcion": gasto.descripcion or "Sin descripción",
                            "forma_pago": gasto.forma_pago,
                            "usuario_nombre": usuario.nombre,
                            "usuario_id": usuario.id,
                            "categoria_nombre": categoria.nombre,
                            "categoria_icono": categoria.icono,
                            "es_propio": usuario.id == auth_state.user_id,
                        }
                    )
        finally:
            self.is_loading_gastos = False

    def set_usuario_id_filtro(self, value: str):
        self.usuario_id_filtro = value
        return CompartidoState.cargar_datos

    def set_categoria_id_filtro(self, value: str):
        self.categoria_id_filtro = value
        return CompartidoState.cargar_datos
