import reflex as rx

class EmojiPicker(rx.NoSSRComponent):
    """Wrapper para el componente emoji-picker-react."""
    
    # El nombre del paquete en npm
    library = "emoji-picker-react"
    
    # El nombre del componente exportado
    tag = "EmojiPicker"
    
    # Si es el export por defecto (en este caso sí)
    is_default = True

    # Props del componente
    theme: rx.Var[str] = "light"  # 'light', 'dark', 'auto'
    width: rx.Var[str] = "100%"
    height: rx.Var[str] = "400px"
    
    # Evento para capturar el emoji seleccionado
    # La librería devuelve un objeto con el emoji en la propiedad 'emoji'
    on_emoji_click: rx.EventHandler[lambda e: [e["emoji"]]]

emoji_picker = EmojiPicker.create
