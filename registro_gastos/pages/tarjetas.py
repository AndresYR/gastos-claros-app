import reflex as rx
from registro_gastos.models.tarjeta import Tarjeta
from registro_gastos.state.auth_state import AuthState
from registro_gastos.state.tarjeta_state import TarjetaState

def _navbar_item(icon: str, label: str, href: str, active: bool = False) -> rx.Component:
    return rx.link(
        rx.vstack(
            rx.box(
                icon,
                class_name=f"material-symbols-outlined {'fill-1' if active else ''} text-[24px]",
            ),
            rx.text(label, class_name="text-[10px] font-medium"),
            spacing="1",
            align_items="center",
            class_name=f"py-1 {'text-[#2094f3]' if active else 'text-slate-500 dark:text-slate-400'}",
        ),
        href=href,
        class_name="flex flex-col items-center justify-center",
    )

def _card_item(t: Tarjeta) -> rx.Component:
    is_credito = t.tipo == "credito"
    border_color = rx.cond(is_credito, "border-[#2094f3]", "border-green-500")
    icon_name = rx.cond(is_credito, "credit_card", "account_balance_wallet")
    icon_color = rx.cond(is_credito, "text-[#2094f3]", "text-green-500")
    badge_bg = rx.cond(is_credito, "bg-[#2094f3]/10", "bg-green-100 dark:bg-green-900/30")
    badge_text_color = rx.cond(is_credito, "text-[#2094f3]", "text-green-600 dark:text-green-400")

    return rx.box(
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.box(
                        rx.box(icon_name, class_name=f"material-symbols-outlined {icon_color}"),
                        class_name="h-10 w-16 bg-slate-100 dark:bg-slate-800 rounded-md flex items-center justify-center overflow-hidden",
                    ),
                    rx.spacer(),
                    rx.box(
                        rx.text(t.tipo.upper(), class_name=f"px-2 py-1 {badge_text_color} text-[10px] font-bold rounded uppercase"),
                        class_name=badge_bg,
                    ),
                    width="100%",
                    align_items="start",
                    margin_bottom="3",
                ),
                rx.heading(t.nombre, class_name="font-bold text-lg"),
                rx.text(t.banco, class_name="text-sm text-slate-500 dark:text-slate-400 mb-4"),
                
                rx.cond(
                    is_credito,
                    rx.grid(
                        rx.vstack(
                            rx.text("Cierre", class_name="text-[10px] uppercase text-slate-400 font-semibold"),
                            rx.text(t.dia_cierre.to_string(), class_name="text-sm font-medium"),
                            spacing="0", align_items="start",
                        ),
                        rx.vstack(
                            rx.text("Vencimiento", class_name="text-[10px] uppercase text-slate-400 font-semibold"),
                            rx.text(t.dia_vencimiento.to_string(), class_name="text-sm font-medium text-red-500"),
                            spacing="0", align_items="start",
                        ),
                        columns="2",
                        spacing="2",
                        class_name="pt-3 border-t border-slate-50 dark:border-slate-800 w-full",
                    ),
                    rx.box(
                        rx.vstack(
                            rx.text("Tipo de Tarjeta", class_name="text-[10px] uppercase text-slate-400 font-semibold"),
                            rx.text("Débito", class_name="text-sm font-medium"),
                            spacing="0", align_items="start",
                        ),
                        class_name="pt-3 border-t border-slate-50 dark:border-slate-800 w-full",
                    )
                ),
                rx.hstack(
                    rx.button(
                        rx.box("edit", class_name="material-symbols-outlined text-sm"),
                        on_click=lambda: [TarjetaState.start_edit(t.id), TarjetaState.set_mostrar_formulario(True)],
                        variant="ghost", size="1", color_scheme="gray"
                    ),
                    rx.button(
                        rx.box("delete", class_name="material-symbols-outlined text-sm"),
                        on_click=lambda: TarjetaState.delete(t.id),
                        variant="ghost", size="1", color_scheme="red"
                    ),
                    spacing="2",
                    class_name="mt-2 pt-2 border-t border-slate-50 dark:border-slate-800 w-full justify-end",
                ),
                spacing="1",
                align_items="start",
            ),
            class_name="p-4",
        ),
        class_name=f"bg-white dark:bg-slate-900 rounded-xl overflow-hidden shadow-sm border-l-4 {border_color} w-full",
    )

def _tarjeta_form() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.heading(
                    rx.cond(TarjetaState.tarjeta_id_editando, "Editar Tarjeta", "Nueva Tarjeta"),
                    class_name="text-lg font-bold"
                ),
                rx.spacer(),
                rx.button(
                    rx.box("close", class_name="material-symbols-outlined text-slate-400"),
                    on_click=TarjetaState.toggle_formulario,
                    variant="ghost",
                    size="1",
                ),
                width="100%",
                align_items="center",
                margin_bottom="2",
            ),
            rx.form(
                rx.vstack(
                    rx.vstack(
                        rx.text("Nombre de la tarjeta", class_name="text-xs font-semibold text-slate-500 mb-1"),
                        rx.el.input(
                            placeholder="Ej: Mi Débito Galicia",
                            value=TarjetaState.nombre,
                            on_change=TarjetaState.set_nombre,
                            class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                        ),
                        width="100%", spacing="0", align_items="start",
                    ),
                    rx.vstack(
                        rx.text("Banco emisor", class_name="text-xs font-semibold text-slate-500 mb-1"),
                        rx.el.input(
                            placeholder="Ej: Galicia, Santander...",
                            value=TarjetaState.banco,
                            on_change=TarjetaState.set_banco,
                            class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                        ),
                        width="100%", spacing="0", align_items="start",
                    ),
                    rx.vstack(
                        rx.text("Tipo de tarjeta", class_name="text-xs font-semibold text-slate-500 mb-1"),
                        rx.select(
                            ["debito", "credito"],
                            value=TarjetaState.tipo,
                            on_change=TarjetaState.set_tipo,
                            class_name="w-full h-11 px-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] text-sm",
                        ),
                        width="100%", spacing="0", align_items="start",
                    ),
                    rx.cond(
                        TarjetaState.tipo == "credito",
                        rx.vstack(
                            rx.vstack(
                                rx.text("Límite de crédito", class_name="text-xs font-semibold text-slate-500 mb-1"),
                                rx.el.input(
                                    placeholder="Ej: 500000",
                                    value=TarjetaState.limite,
                                    on_change=TarjetaState.set_limite,
                                    class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                                ),
                                width="100%", spacing="0", align_items="start",
                            ),
                            rx.grid(
                                rx.vstack(
                                    rx.text("Cierre (Día)", class_name="text-xs font-semibold text-slate-500 mb-1"),
                                    rx.el.input(
                                        placeholder="Ej: 20",
                                        value=TarjetaState.dia_cierre,
                                        on_change=TarjetaState.set_dia_cierre,
                                        class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                                    ),
                                    spacing="0", align_items="start",
                                ),
                                rx.vstack(
                                    rx.text("Venc. (Día)", class_name="text-xs font-semibold text-slate-500 mb-1"),
                                    rx.el.input(
                                        placeholder="Ej: 2",
                                        value=TarjetaState.dia_vencimiento,
                                        on_change=TarjetaState.set_dia_vencimiento,
                                        class_name="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 focus:ring-2 focus:ring-[#2094f3] focus:border-transparent outline-none transition-all text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
                                    ),
                                    spacing="0", align_items="start",
                                ),
                                columns="2",
                                spacing="3",
                                width="100%",
                            ),
                            rx.hstack(
                                rx.checkbox(
                                    checked=TarjetaState.compartir_gastos,
                                    on_change=TarjetaState.set_compartir_gastos,
                                ),
                                rx.text("Compartir con extensiones", class_name="text-xs text-slate-500"),
                                spacing="2",
                                align_items="center",
                                width="100%",
                                class_name="pt-1",
                            ),
                            width="100%",
                            spacing="4",
                        ),
                    ),
                    rx.button(
                        rx.cond(TarjetaState.tarjeta_id_editando, "Actualizar", "Crear Tarjeta"),
                        on_click=TarjetaState.save,
                        class_name="w-full py-4 rounded-xl bg-[#2094f3] text-white font-bold shadow-lg shadow-[#2094f3]/25 mt-4 transition-all active:scale-95",
                    ),
                    spacing="4",
                    width="100%",
                ),
            ),
            width="100%",
            max_width="380px",
            padding="6",
            class_name="bg-white dark:bg-slate-900 rounded-3xl shadow-2xl border border-slate-100 dark:border-slate-800",
        ),
        class_name="fixed inset-0 z-50 flex items-center justify-center p-6 bg-slate-900/60 backdrop-blur-sm",
    )

def tarjetas_page() -> rx.Component:
    return rx.box(
        rx.box(
            # Header
            rx.box(
                rx.vstack(
                    rx.hstack(
                        rx.hstack(
                            rx.link(
                                rx.box("arrow_back_ios", class_name="material-symbols-outlined text-slate-600 dark:text-slate-400"),
                                href="/",
                            ),
                            rx.heading("Mis Tarjetas", class_name="text-xl font-bold tracking-tight"),
                            spacing="3",
                            align_items="center",
                        ),
                        rx.hstack(
                            rx.button(
                                rx.box("search", class_name="material-symbols-outlined"),
                                variant="ghost", size="2",
                            ),
                            rx.button(
                                rx.box("more_vert", class_name="material-symbols-outlined"),
                                variant="ghost", size="2",
                            ),
                            spacing="1",
                        ),
                        justify_content="space-between",
                        align_items="center",
                        width="100%",
                    ),
                    spacing="0",
                    width="100%",
                ),
                class_name="sticky top-0 z-10 bg-[#f5f7f8]/80 dark:bg-[#101a22]/80 backdrop-blur-md px-4 py-4 border-b border-slate-200 dark:border-slate-800",
            ),
            # Main Content
            rx.box(
                rx.vstack(
                    rx.cond(
                        TarjetaState.error,
                        rx.callout(TarjetaState.error, icon="triangle_alert", color_scheme="red", class_name="w-full"),
                    ),
                    rx.cond(
                        TarjetaState.success,
                        rx.callout(TarjetaState.success, icon="check", color_scheme="green", class_name="w-full"),
                    ),
                    # Info Banner
                    rx.box(
                        rx.hstack(
                            rx.hstack(
                                rx.box(
                                    rx.box("group", class_name="material-symbols-outlined"),
                                    class_name="bg-[#2094f3] text-white p-2 rounded-lg",
                                ),
                                rx.vstack(
                                    rx.text("Gestión Familiar", class_name="font-bold text-sm"),
                                    rx.text("Tus extensiones aparecen aquí automáticamente", class_name="text-xs text-slate-600 dark:text-slate-400"),
                                    spacing="0", align_items="start",
                                ),
                                spacing="3",
                            ),
                            rx.box("chevron_right", class_name="material-symbols-outlined text-slate-400"),
                            justify_content="space-between",
                            align_items="center",
                            width="100%",
                        ),
                        class_name="mb-4 p-4 bg-[#2094f3]/10 rounded-xl border border-[#2094f3]/20 w-full",
                    ),
                    # Cards List
                    rx.cond(
                        TarjetaState.tarjetas,
                        rx.grid(
                            rx.foreach(TarjetaState.tarjetas, _card_item),
                            columns="1",
                            spacing="4",
                            width="100%",
                        ),
                        rx.vstack(
                            rx.box("credit_card", class_name="material-symbols-outlined text-6xl text-slate-200 dark:text-slate-800 mb-2"),
                            rx.text("No tienes tarjetas registradas", class_name="text-slate-400 text-sm"),
                            width="100%", align_items="center", padding_y="12",
                        )
                    ),
                    # Configuration Section
                    rx.vstack(
                        rx.heading("Configuración", class_name="text-lg font-bold mt-8 mb-4"),
                        rx.vstack(
                            rx.hstack(
                                rx.hstack(
                                    rx.box("notifications", class_name="material-symbols-outlined text-slate-500"),
                                    rx.text("Recordatorios de vencimiento", class_name="text-sm font-medium"),
                                    spacing="3",
                                ),
                                rx.box("chevron_right", class_name="material-symbols-outlined text-slate-400 text-sm"),
                                justify_content="space-between", width="100%", align_items="center",
                                class_name="p-4 bg-white dark:bg-slate-900 rounded-lg shadow-sm w-full"
                            ),
                            rx.hstack(
                                rx.hstack(
                                    rx.box("category", class_name="material-symbols-outlined text-slate-500"),
                                    rx.text("Categorías personalizadas", class_name="text-sm font-medium"),
                                    spacing="3",
                                ),
                                rx.box("chevron_right", class_name="material-symbols-outlined text-slate-400 text-sm"),
                                justify_content="space-between", width="100%", align_items="center",
                                class_name="p-4 bg-white dark:bg-slate-900 rounded-lg shadow-sm w-full"
                            ),
                            spacing="1",
                            width="100%",
                        ),
                        align_items="start",
                        width="100%",
                    ),
                    spacing="4",
                    width="100%",
                    padding_y="4",
                    padding_x="4",
                ),
                width="100%",
            ),
            # Formulario Modal
            rx.cond(
                TarjetaState.mostrar_formulario,
                _tarjeta_form(),
            ),
            # Floating Action Button
            rx.button(
                rx.box("add", class_name="material-symbols-outlined text-3xl"),
                on_click=lambda: [TarjetaState.start_create(), TarjetaState.set_mostrar_formulario(True)],
                class_name="fixed bottom-24 right-6 size-14 rounded-full bg-[#2094f3] shadow-lg shadow-[#2094f3]/40 text-white active:scale-95 transition-transform flex items-center justify-center z-20",
            ),
            # Bottom Navigation
            rx.box(
                rx.grid(
                    _navbar_item("dashboard", "Dashboard", "/"),
                    _navbar_item("receipt_long", "Gastos", "/gastos"),
                    _navbar_item("credit_card", "Tarjetas", "/tarjetas", active=True),
                    _navbar_item("category", "Categorías", "/categorias"),
                    _navbar_item("query_stats", "Reportes", "/reporte-mensual"),
                    _navbar_item("group", "Compartido", "/"),
                    columns="6",
                    align_items="center",
                    class_name="max-w-[430px] mx-auto",
                ),
                class_name="fixed bottom-0 left-0 right-0 z-50 bg-white/90 dark:bg-slate-900/90 backdrop-blur-xl border-t border-slate-200 dark:border-slate-800 px-2 pb-6 pt-2",
            ),
            class_name="relative mx-auto max-w-[430px] min-h-screen bg-[#f5f7f8] dark:bg-[#101a22] flex flex-col pb-32 w-full",
        ),
        class_name="bg-[#f5f7f8] dark:bg-[#101a22] font-display text-slate-900 dark:text-slate-100 antialiased overflow-x-hidden min-h-screen flex justify-center",
        on_mount=TarjetaState.load_tarjetas,
    )
