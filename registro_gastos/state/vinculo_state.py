from __future__ import annotations

import reflex as rx
from sqlmodel import select, or_, and_
from typing import List, Optional, Dict, Any

from registro_gastos.models import Invitacion, Vinculo, Usuario
from .auth_state import AuthState
from registro_gastos.components.toast import toast_success, toast_error


class VinculoState(rx.State):
    """Estado para gestionar vínculos e invitaciones entre usuarios."""

    # Listas de datos
    vinculos: List[Vinculo] = []
    usuarios_vinculados: List[Usuario] = []

    invitaciones_enviadas: List[Invitacion] = []
    invitaciones_recibidas: List[Dict[str, Any]] = []

    # Para el formulario de invitación
    email_invitado: str = ""
    error_invitacion: str = ""
    exito_invitacion: str = ""

    @rx.var
    def opciones_usuarios_vinculados(self) -> list[str]:
        """Retorna la lista de familiares vinculados en formato 'ID|Nombre'."""
        return [f"{u.id}|{u.nombre}" for u in self.usuarios_vinculados]

    def set_email_invitado(self, value: str) -> None:
        self.email_invitado = value

    async def cargar_vinculos(self):
        """Carga los vínculos del usuario actual."""
        auth_state = await self.get_state(AuthState)
        if not auth_state.user_id:
            return

        with rx.session() as session:
            # Buscar vínculos donde el usuario actual sea usuario_1 o usuario_2
            statement = select(Vinculo).where(
                or_(
                    Vinculo.usuario_1_id == auth_state.user_id,
                    Vinculo.usuario_2_id == auth_state.user_id,
                )
            )
            self.vinculos = session.exec(statement).all()

            # Cargar los objetos Usuario correspondientes
            usuarios_ids = []
            for v in self.vinculos:
                other_id = (
                    v.usuario_2_id
                    if v.usuario_1_id == auth_state.user_id
                    else v.usuario_1_id
                )
                usuarios_ids.append(other_id)

            if usuarios_ids:
                statement_usuarios = select(Usuario).where(Usuario.id.in_(usuarios_ids))
                self.usuarios_vinculados = session.exec(statement_usuarios).all()
            else:
                self.usuarios_vinculados = []

    async def cargar_invitaciones(self):
        """Carga las invitaciones enviadas y recibidas."""
        auth_state = await self.get_state(AuthState)
        if not auth_state.user_id or not auth_state.user_email:
            return

        with rx.session() as session:
            # Enviadas por el usuario actual
            statement_enviadas = (
                select(Invitacion)
                .where(Invitacion.emisor_id == auth_state.user_id)
                .order_by(Invitacion.created_at.desc())
            )
            self.invitaciones_enviadas = session.exec(statement_enviadas).all()

            # Recibidas por el usuario actual (usando su email) con JOIN para el nombre del emisor
            query_recibidas = (
                select(Invitacion, Usuario)
                .join(Usuario, Invitacion.emisor_id == Usuario.id)
                .where(
                    and_(
                        Invitacion.email_destino == auth_state.user_email,
                        Invitacion.estado == "pendiente",
                    )
                )
                .order_by(Invitacion.created_at.desc())
            )

            results = session.exec(query_recibidas).all()
            self.invitaciones_recibidas = []
            for inv, emisor in results:
                self.invitaciones_recibidas.append(
                    {
                        "id": inv.id,
                        "emisor_nombre": emisor.nombre,
                        "emisor_email": emisor.email,
                        "created_at": inv.created_at.isoformat(),
                    }
                )

    async def enviar_invitacion(self, form_data: dict):
        """Envía una nueva invitación."""
        self.error_invitacion = ""
        self.exito_invitacion = ""

        email = form_data.get("email_invitado", "").strip().lower()
        if not email:
            self.error_invitacion = "El email es obligatorio"
            yield toast_error("El email es obligatorio")
            return

        auth_state = await self.get_state(AuthState)
        if email == auth_state.user_email.lower():
            self.error_invitacion = "No puedes invitarte a ti mismo"
            yield toast_error("No puedes invitarte a ti mismo")
            return

        with rx.session() as session:
            # Verificar si ya existe una invitación pendiente para este email
            statement_existe = select(Invitacion).where(
                and_(
                    Invitacion.emisor_id == auth_state.user_id,
                    Invitacion.email_destino == email,
                    Invitacion.estado == "pendiente",
                )
            )
            if session.exec(statement_existe).first():
                self.error_invitacion = (
                    "Ya existe una invitación pendiente para este email"
                )
                yield toast_error("Ya existe una invitación pendiente para este email")
                return

            # Verificar si ya están vinculados
            # Primero buscamos al usuario por email
            statement_usuario = select(Usuario).where(Usuario.email == email)
            usuario_destino = session.exec(statement_usuario).first()

            if usuario_destino:
                statement_vinculo = select(Vinculo).where(
                    or_(
                        and_(
                            Vinculo.usuario_1_id == auth_state.user_id,
                            Vinculo.usuario_2_id == usuario_destino.id,
                        ),
                        and_(
                            Vinculo.usuario_1_id == usuario_destino.id,
                            Vinculo.usuario_2_id == auth_state.user_id,
                        ),
                    )
                )
                if session.exec(statement_vinculo).first():
                    self.error_invitacion = "Ya estás vinculado con este usuario"
                    yield toast_error("Ya estás vinculado con este usuario")
                    return

            # Crear la invitación
            nueva_invitacion = Invitacion(
                emisor_id=auth_state.user_id, email_destino=email, estado="pendiente"
            )
            session.add(nueva_invitacion)
            session.commit()

            success_message = f"Invitación enviada a {email}"
            self.exito_invitacion = success_message
            self.email_invitado = ""
            await self.cargar_invitaciones()

            # Mostrar toast al final para evitar bug #6160
            yield toast_success(success_message)

    async def aceptar_invitacion(self, invitacion_id: int):
        """Acepta una invitación recibida."""
        auth_state = await self.get_state(AuthState)

        with rx.session() as session:
            invitacion = session.get(Invitacion, invitacion_id)
            if not invitacion or invitacion.email_destino != auth_state.user_email:
                yield toast_error("No se pudo aceptar la invitación")
                return

            # Actualizar estado de la invitación
            invitacion.estado = "aceptado"
            session.add(invitacion)

            # Crear el vínculo
            nuevo_vinculo = Vinculo(
                usuario_1_id=invitacion.emisor_id, usuario_2_id=auth_state.user_id
            )
            session.add(nuevo_vinculo)
            session.commit()

            success_message = "Invitación aceptada"
            await self.cargar_invitaciones()
            await self.cargar_vinculos()

            # Mostrar toast al final para evitar bug #6160
            yield toast_success(success_message)

    async def rechazar_invitacion(self, invitacion_id: int):
        """Rechaza una invitación recibida."""
        auth_state = await self.get_state(AuthState)

        with rx.session() as session:
            invitacion = session.get(Invitacion, invitacion_id)
            if not invitacion or invitacion.email_destino != auth_state.user_email:
                return

            invitacion.estado = "rechazado"
            session.add(invitacion)
            session.commit()

            await self.cargar_invitaciones()

    async def cancelar_invitacion(self, invitacion_id: int):
        """Cancela una invitación enviada."""
        auth_state = await self.get_state(AuthState)

        with rx.session() as session:
            invitacion = session.get(Invitacion, invitacion_id)
            if not invitacion or invitacion.emisor_id != auth_state.user_id:
                return

            invitacion.estado = "cancelado"
            session.add(invitacion)
            session.commit()

            await self.cargar_invitaciones()

    async def eliminar_vinculo(self, vinculo_id: int):
        """Elimina un vínculo existente."""
        auth_state = await self.get_state(AuthState)

        with rx.session() as session:
            vinculo = session.get(Vinculo, vinculo_id)
            if not vinculo:
                return

            if (
                vinculo.usuario_1_id != auth_state.user_id
                and vinculo.usuario_2_id != auth_state.user_id
            ):
                return

            session.delete(vinculo)
            session.commit()

            await self.cargar_vinculos()
