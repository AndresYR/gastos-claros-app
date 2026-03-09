import reflex as rx

def form_input(label: str, name: str, icon: str, placeholder: str, type: str = "text", required: bool = True) -> rx.Component:
    """Input de formulario estándar con icono."""
    return rx.vstack(
        rx.text(label, class_name="text-sm font-medium text-slate-700 dark:text-slate-300 ml-1"),
        rx.box(
            rx.box(icon, class_name="material-symbols-outlined absolute left-4 top-1/2 -translate-y-1/2 text-slate-400 text-lg"),
            rx.el.input(
                name=name,
                placeholder=placeholder,
                type=type,
                required=required,
                class_name="w-full pl-12 pr-4 py-3.5 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-[#2094f3] focus:border-[#2094f3] outline-none transition-all placeholder:text-slate-400 text-slate-900 dark:text-slate-100 text-sm",
            ),
            rx.cond(
                type == "password",
                rx.button(
                    rx.box("visibility", class_name="material-symbols-outlined text-xl"),
                    type="button",
                    variant="ghost",
                    class_name="absolute right-4 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 p-0 h-auto",
                ),
                rx.fragment()
            ),
            class_name="relative w-full"
        ),
        spacing="2", align_items="start", width="100%",
    )

def form_button(text: str, type: str = "submit") -> rx.Component:
    """Botón principal de formulario."""
    return rx.button(
        text,
        type=type,
        class_name="w-full bg-[#2094f3] hover:bg-[#2094f3]/90 text-white font-bold py-4 rounded-xl transition-all shadow-lg shadow-[#2094f3]/20 active:scale-[0.98] mt-4",
    )
