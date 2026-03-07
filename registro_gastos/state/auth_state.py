from __future__ import annotations

from typing import Any

import reflex as rx

from registro_gastos.supabase_client import get_supabase_client


class AuthState(rx.State):
    access_token: str = rx.LocalStorage(name="sb_access_token")
    refresh_token: str = rx.LocalStorage(name="sb_refresh_token")

    user_id: str = ""
    user_email: str = ""
    error: str = ""

    mostrando_confirmacion_logout: bool = False

    def toggle_confirmacion_logout(self):
        self.mostrando_confirmacion_logout = not self.mostrando_confirmacion_logout

    @rx.var
    def is_authenticated(self) -> bool:
        return bool(self.access_token)

    def _clear_error(self) -> None:
        self.error = ""

    def _set_error(self, message: str) -> None:
        self.error = message

    def _clear_session_local(self) -> None:
        self.access_token = ""
        self.refresh_token = ""
        self.user_id = ""
        self.user_email = ""
        self.mostrando_confirmacion_logout = False

    async def load_user(self) -> Any | None:
        self._clear_error()

        if not self.access_token:
            self.user_id = ""
            self.user_email = ""
            return None

        supabase = get_supabase_client()

        try:
            supabase.auth.set_session(self.access_token, self.refresh_token)
            response = supabase.auth.get_user(self.access_token)
            user = getattr(response, "user", None) if response else None
            self.user_id = getattr(user, "id", "") if user else ""
            email = getattr(user, "email", "") if user else ""
            self.user_email = email or ""
            return None
        except Exception:
            self._clear_session_local()
            return rx.redirect("/login")

    async def require_auth(self) -> Any | None:
        if not self.access_token:
            return rx.redirect("/login")
        return await self.load_user()

    def require_anon(self) -> Any | None:
        if self.access_token:
            return rx.redirect("/")
        return None

    async def login(self, form_data: dict[str, Any]) -> Any:
        self._clear_error()

        email = str(form_data.get("email", "")).strip()
        password = str(form_data.get("password", "")).strip()

        if not email or not password:
            self._set_error("Email y contraseña son obligatorios")
            return rx.noop()

        supabase = get_supabase_client()

        try:
            response = supabase.auth.sign_in_with_password(
                {"email": email, "password": password}
            )
            session = getattr(response, "session", None)
            if not session:
                self._set_error("No se pudo iniciar sesión")
                return rx.noop()

            self.access_token = getattr(session, "access_token", "") or ""
            self.refresh_token = getattr(session, "refresh_token", "") or ""
            self.user_email = email
            await self.load_user()
            return rx.redirect("/")
        except Exception:
            self._set_error("Credenciales inválidas o error de autenticación")
            return rx.noop()

    async def signup(self, form_data: dict[str, Any]) -> Any:
        self._clear_error()

        nombre = str(form_data.get("nombre", "")).strip()
        email = str(form_data.get("email", "")).strip()
        password = str(form_data.get("password", "")).strip()

        if not nombre or not email or not password:
            self._set_error("Nombre, email y contraseña son obligatorios")
            return rx.noop()

        supabase = get_supabase_client()

        try:
            response = supabase.auth.sign_up(
                {
                    "email": email,
                    "password": password,
                    "options": {"data": {"nombre": nombre}},
                }
            )
            session = getattr(response, "session", None)

            if session:
                self.access_token = getattr(session, "access_token", "") or ""
                self.refresh_token = getattr(session, "refresh_token", "") or ""
                self.user_email = email
                await self.load_user()
                return rx.redirect("/")

            return rx.redirect("/login")
        except Exception:
            self._set_error("No se pudo registrar el usuario")
            return rx.noop()

    async def logout(self) -> Any:
        self._clear_error()
        supabase = get_supabase_client()

        try:
            if self.access_token:
                supabase.auth.set_session(self.access_token, self.refresh_token)
                supabase.auth.sign_out()
        except Exception:
            pass

        self._clear_session_local()
        return rx.redirect("/login")
