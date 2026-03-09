import reflex as rx

def card_container(*children, class_name: str = "", **props) -> rx.Component:
    """Contenedor base para todas las cards del sistema.
    Unifica sombras, bordes, redondeado y fondo adaptable al modo oscuro.
    """
    base_style = "bg-white dark:bg-slate-900 rounded-xl shadow-sm border border-slate-100 dark:border-slate-800 overflow-hidden w-full"
    return rx.box(
        *children,
        class_name=f"{base_style} {class_name}",
        **props
    )

def stat_card(icon: str, label: str, value: rx.Component | str, color_class: str) -> rx.Component:
    """Card de estadística rápida (usada en Dashboard)."""
    return card_container(
        rx.vstack(
            rx.hstack(
                rx.box(
                    icon,
                    class_name=f"material-symbols-outlined text-[16px] {color_class}",
                ),
                rx.text(
                    label,
                    class_name=f"text-[9px] font-bold uppercase tracking-tight {color_class}",
                ),
                spacing="1",
                align_items="center",
            ),
            rx.box(
                value if isinstance(value, rx.Component) else rx.text(value),
                class_name="text-sm font-bold truncate"
            ),
            spacing="1",
            align_items="start",
        ),
        class_name="p-3"
    )
