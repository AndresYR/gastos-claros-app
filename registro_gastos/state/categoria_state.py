from __future__ import annotations

from typing import Any

import reflex as rx
from pydantic import Field
from sqlmodel import and_, or_, select

from registro_gastos.models.categoria import Categoria
from registro_gastos.seed import seed_categorias
from registro_gastos.state.auth_state import AuthState


class CategoriaState(rx.State):
    categorias: list[Categoria] = Field(default_factory=list)

    categorias_options: list[str] = Field(default_factory=list)

    categoria_id_editando: int | None = None

    nombre: str = ""
    icono: str = ""
    color: str = "#757575"

    error: str = ""
    success: str = ""

    colores_preset: list[str] = [
        "#F44336", "#E91E63", "#9C27B0", "#673AB7", "#3F51B5", 
        "#2196F3", "#03A9F4", "#00BCD4", "#009688", "#4CAF50", 
        "#8BC34A", "#CDDC39", "#FFEB3B", "#FFC107", "#FF9800", 
        "#FF5722", "#795548", "#9E9E9E", "#607D8B", "#000000"
    ]

    mostrar_formulario: bool = False
    selector_emoji_abierto: bool = False

    def set_nombre(self, value: str): self.nombre = value
    def set_icono(self, value: str): self.icono = value
    def set_color(self, value: str): self.color = value
    def set_mostrar_formulario(self, value: bool): self.mostrar_formulario = value
    
    def set_selector_emoji_abierto(self, value: bool):
        self.selector_emoji_abierto = value

    def seleccionar_emoji(self, emoji: str):
        self.icono = emoji
        self.selector_emoji_abierto = False

    def toggle_formulario(self):
        self.mostrar_formulario = not self.mostrar_formulario
        if not self.mostrar_formulario:
            self._reset_form()

    def _clear_messages(self) -> None:
        self.error = ""
        self.success = ""

    def _reset_form(self) -> None:
        self.categoria_id_editando = None
        self.nombre = ""
        self.icono = ""
        self.color = "#757575"
        self.selector_emoji_abierto = False

    def _parse_int(self, value: str) -> int:
        return int((value or "").strip())

    async def load_categorias(self) -> Any:
        self._clear_messages()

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

        self.categorias_options = [f"{c.id}|{c.nombre}" for c in self.categorias]
        return None

    def start_create(self) -> None:
        self._clear_messages()
        self._reset_form()

    async def start_edit(self, categoria_id: int) -> Any:
        self._clear_messages()

        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            return rx.redirect("/login")

        with rx.session() as session:
            categoria = session.get(Categoria, categoria_id)
            if not categoria:
                self.error = "Categoría no encontrada"
                return rx.noop()

            if categoria.es_predefinida or categoria.usuario_id != user_id:
                self.error = "No tenés permisos para editar esta categoría"
                return rx.noop()

            self.categoria_id_editando = categoria.id
            self.nombre = categoria.nombre
            self.icono = categoria.icono
            self.color = categoria.color

        return rx.noop()

    async def save(self) -> Any:
        self._clear_messages()

        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            return rx.redirect("/login")

        nombre = (self.nombre or "").strip()
        icono = (self.icono or "").strip()
        color = (self.color or "").strip() or "#757575"

        if not nombre:
            self.error = "Nombre obligatorio"
            return rx.noop()

        if not icono:
            self.error = "Icono obligatorio"
            return rx.noop()

        if not color.startswith("#") or len(color) != 7:
            self.error = "Color inválido (formato #RRGGBB)"
            return rx.noop()

        with rx.session() as session:
            if self.categoria_id_editando is None:
                existente = session.exec(
                    select(Categoria).where(
                        and_(
                            Categoria.nombre == nombre,
                            Categoria.usuario_id == user_id,
                        )
                    )
                ).first()
                if existente:
                    self.error = "Ya tenés una categoría con ese nombre"
                    return rx.noop()

                categoria = Categoria.crear_personalizada(
                    nombre=nombre,
                    usuario_id=user_id,
                    icono=icono,
                    color=color,
                )
                session.add(categoria)
                session.commit()
                session.refresh(categoria)
                self.success = "Categoría creada"
            else:
                categoria = session.get(Categoria, self.categoria_id_editando)
                if not categoria:
                    self.error = "Categoría no encontrada"
                    return rx.noop()

                if categoria.es_predefinida or categoria.usuario_id != user_id:
                    self.error = "No tenés permisos para editar esta categoría"
                    return rx.noop()

                if categoria.nombre != nombre:
                    existente = session.exec(
                        select(Categoria).where(
                            and_(
                                Categoria.nombre == nombre,
                                Categoria.usuario_id == user_id,
                            )
                        )
                    ).first()
                    if existente:
                        self.error = "Ya tenés una categoría con ese nombre"
                        return rx.noop()

                categoria.nombre = nombre
                categoria.icono = icono
                categoria.color = color

                session.add(categoria)
                session.commit()
                self.success = "Categoría actualizada"

        self._reset_form()
        self.mostrar_formulario = False
        return await self.load_categorias()

    async def delete(self, categoria_id: int) -> Any:
        self._clear_messages()

        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            return rx.redirect("/login")

        with rx.session() as session:
            categoria = session.get(Categoria, categoria_id)
            if not categoria:
                self.error = "Categoría no encontrada"
                return rx.noop()

            if categoria.es_predefinida or categoria.usuario_id != user_id:
                self.error = "No tenés permisos para eliminar esta categoría"
                return rx.noop()

            session.delete(categoria)
            session.commit()

        self.success = "Categoría eliminada"
        return await self.load_categorias()

    def parse_categoria_id_from_option(self, option_value: str) -> int:
        raw = (option_value or "").strip()
        if not raw:
            raise ValueError("empty")
        return self._parse_int(raw.split("|", 1)[0])
