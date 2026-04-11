from __future__ import annotations

from typing import Any
import re

import reflex as rx
from sqlmodel import and_, or_, select

from registro_gastos.models.categoria import Categoria
from registro_gastos.seed import seed_categorias
from registro_gastos.state.auth_state import AuthState
from registro_gastos.components.toast import toast_success, toast_error


class CategoriaState(rx.State):
    categorias: list[Categoria] = []

    categorias_options: list[str] = []

    categoria_id_editando: int | None = None

    nombre: str = ""
    icono: str = ""
    color: str = "#757575"

    error: str = ""
    success: str = ""
    is_loading: bool = False

    mostrar_formulario: bool = False

    @rx.var(cache=True)
    def categorias_personalizadas(self) -> list[Categoria]:
        return [c for c in self.categorias if not c.es_predefinida]

    @rx.var(cache=True)
    def icono_preview(self) -> str:
        return self._build_icono_desde_nombre(self.nombre)

    def set_nombre(self, value: str):
        self.nombre = value

    def set_icono(self, value: str):
        self.icono = value

    def set_color(self, value: str):
        self.color = value

    def set_mostrar_formulario(self, value: bool):
        self.mostrar_formulario = value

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

    def _parse_int(self, value: str) -> int:
        return int((value or "").strip())

    def _build_icono_desde_nombre(self, nombre: str) -> str:
        words = re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+", (nombre or "").strip())
        if not words:
            return "Cat"

        if len(words) == 1:
            word = words[0][:3]
            return word[:1].upper() + word[1:].lower()

        conectores = {"y", "e", "de", "del", "la", "las", "el", "los"}
        partes: list[str] = []
        for i, word in enumerate(words[:3]):
            inicial = word[:1]
            if i > 0 and word.lower() in conectores:
                partes.append(inicial.lower())
            else:
                partes.append(inicial.upper())

        return "".join(partes)

    async def load_categorias(self) -> Any:
        self._clear_messages()
        self.is_loading = True

        seed_categorias()

        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            self.is_loading = False
            yield rx.redirect("/login")
            return

        try:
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
                        .order_by(
                            Categoria.es_predefinida.desc(), Categoria.nombre.asc()
                        )
                    ).all()
                )
        finally:
            self.is_loading = False

        self.categorias_options = [f"{c.id}|{c.nombre}" for c in self.categorias]
        yield rx.noop()
        return

    def start_create(self) -> None:
        self._clear_messages()
        self._reset_form()

    async def start_edit(self, categoria_id: int) -> Any:
        self._clear_messages()

        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            yield rx.redirect("/login")
            return

        with rx.session() as session:
            categoria = session.get(Categoria, categoria_id)
            if not categoria:
                self.error = "Categoría no encontrada"
                yield toast_error("Categoría no encontrada")
                yield rx.noop()
                return

            if categoria.es_predefinida or categoria.usuario_id != user_id:
                self.error = "No tenés permisos para editar esta categoría"
                yield toast_error("No tenés permisos para editar esta categoría")
                yield rx.noop()
                return

            self.categoria_id_editando = categoria.id
            self.nombre = categoria.nombre
            self.icono = categoria.icono
            self.color = categoria.color

        yield rx.noop()

    async def save(self) -> Any:
        self._clear_messages()

        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            yield rx.redirect("/login")
            return

        nombre = (self.nombre or "").strip()
        icono = self._build_icono_desde_nombre(nombre)
        color = (self.color or "").strip() or "#757575"

        if not nombre:
            self.error = "Nombre obligatorio"
            yield toast_error("Nombre obligatorio")
            yield rx.noop()
            return

        if not color.startswith("#") or len(color) != 7:
            self.error = "Color inválido (formato #RRGGBB)"
            yield toast_error("Color inválido (formato #RRGGBB)")
            yield rx.noop()
            return

        success_message = ""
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
                    yield toast_error("Ya tenés una categoría con ese nombre")
                    yield rx.noop()
                    return

                categoria = Categoria.crear_personalizada(
                    nombre=nombre,
                    usuario_id=user_id,
                    icono=icono,
                    color=color,
                )
                session.add(categoria)
                session.commit()
                session.refresh(categoria)
                success_message = "Categoría creada"
                self.success = success_message
            else:
                categoria = session.get(Categoria, self.categoria_id_editando)
                if not categoria:
                    self.error = "Categoría no encontrada"
                    yield toast_error("Categoría no encontrada")
                    yield rx.noop()
                    return

                if categoria.es_predefinida or categoria.usuario_id != user_id:
                    self.error = "No tenés permisos para editar esta categoría"
                    yield toast_error("No tenés permisos para editar esta categoría")
                    yield rx.noop()
                    return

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
                        yield toast_error("Ya tenés una categoría con ese nombre")
                        yield rx.noop()
                        return

                categoria.nombre = nombre
                categoria.icono = icono
                categoria.color = color

                session.add(categoria)
                session.commit()
                success_message = "Categoría actualizada"
                self.success = success_message

        self.mostrar_formulario = False
        self._reset_form()
        yield CategoriaState.load_categorias

        # Mostrar toast al final para evitar bug #6160
        if success_message:
            yield toast_success(success_message)

    async def delete(self, categoria_id: int) -> Any:
        self._clear_messages()

        auth = await self.get_state(AuthState)
        user_id = auth.user_id
        if not user_id:
            yield rx.redirect("/login")
            return

        with rx.session() as session:
            categoria = session.get(Categoria, categoria_id)
            if not categoria:
                self.error = "Categoría no encontrada"
                yield toast_error("Categoría no encontrada")
                yield rx.noop()
                return

            if categoria.es_predefinida or categoria.usuario_id != user_id:
                self.error = "No tenés permisos para eliminar esta categoría"
                yield toast_error("No tenés permisos para eliminar esta categoría")
                yield rx.noop()
                return

            session.delete(categoria)
            session.commit()

        success_message = "Categoría eliminada"
        self.success = success_message
        yield CategoriaState.load_categorias

        # Mostrar toast al final para evitar bug #6160
        yield toast_success(success_message)

    def parse_categoria_id_from_option(self, option_value: str) -> int:
        raw = (option_value or "").strip()
        if not raw:
            raise ValueError("empty")
        return self._parse_int(raw.split("|", 1)[0])
