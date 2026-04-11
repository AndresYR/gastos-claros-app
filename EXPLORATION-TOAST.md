# Exploración: Implementación de Notificaciones Toast

## 📋 Resumen Ejecutivo

El proyecto **registro-gastos** necesita reemplazar los callouts estáticos actuales por notificaciones toast dinámicas para mejorar la UX. Reflex 0.8.26 incluye un componente nativo `rx.toast` basado en **Sonner** que es la opción recomendada.

---

## 🔍 Estado Actual

### Componente de Feedback Existente
Ubicación: `registro_gastos/components/feedback.py`

```python
def status_message(error_state: rx.Var, success_state: rx.Var) -> rx.Component:
    """Muestra mensajes de error o éxito de forma consistente."""
    return rx.fragment(
        rx.cond(
            error_state,
            rx.callout(error_state, icon="triangle_alert", color_scheme="red", ...),
        ),
        rx.cond(
            success_state,
            rx.callout(success_state, icon="check_circle", color_scheme="green", ...),
        ),
    )
```

### Problemas Identificados
1. **Estáticos**: Los mensajes aparecen inline en el formulario, no como notificación flotante
2. **Espacio**: Ocupan espacio en el layout y pueden empujar contenido
3. **Timing**: No desaparecen automáticamente
4. **Visibilidad**: Pueden quedar fuera de pantalla en formularios largos

### Estados que Usan Callouts
| State | Archivo | Variables |
|-------|---------|-----------|
| GastoFormState | `gasto_form_state.py` | `error`, `success` |
| TarjetaState | `tarjeta_state.py` | `error`, `success`, `extension_error`, `extension_success` |
| CategoriaState | `categoria_state.py` | `error`, `success` |
| VinculoState | `vinculo_state.py` | `error_invitacion`, `exito_invitacion` |

### Páginas que Usan `status_message`
- `gastos.py` - Formulario de gastos
- `tarjetas.py` - Formulario de tarjetas + extensiones
- `categorias.py` - Formulario de categorías
- `compartido.py` - Sistema de invitaciones

---

## 🎯 Opciones Técnicas Evaluadas

### Opción A: Toast Nativo de Reflex (`rx.toast`) ⭐ RECOMENDADA

**Descripción**: Usar el componente `rx.toast` incluido en Reflex 0.8+

**Pros:**
- ✅ Nativo del framework - sin dependencias externas
- ✅ API limpia con presets: `rx.toast.success()`, `rx.toast.error()`, etc.
- ✅ Integración directa con event handlers
- ✅ Customizable (posición, duración, acciones)
- ✅ Basado en Sonner (librería probada)
- ✅ Soporte para Tailwind V4 incluido

**Contras:**
- ⚠️ Requiere yield en handlers async
- ⚠️ Algunos bugs reportados en issues recientes (pero fixes merged)

**Ejemplo de uso:**
```python
class MyState(rx.State):
    @rx.event
    def save_data(self):
        # ... lógica de guardado
        yield rx.toast.success("Gasto guardado exitosamente")
        
    @rx.event  
    def handle_error(self):
        yield rx.toast.error("Error al procesar", description="Detalle del error")
```

---

### Opción B: Librería Externa (react-toastify via CustomComponent)

**Descripción**: Usar react-toastify o similar vía `rx.Component.create`

**Pros:**
- ✅ Más opciones de estilizado
- ✅ Comunidad React grande

**Contras:**
- ❌ Requiere código JavaScript/React custom
- ❌ Complejidad de integración
- ❌ Mantenimiento adicional
- ❌ Posibles conflictos de versiones

---

### Opción C: Custom con CSS/Tailwind

**Descripción**: Crear componente custom con animaciones CSS

**Pros:**
- ✅ Control total del diseño
- ✅ Sin dependencias

**Contras:**
- ❌ Mucho trabajo de desarrollo
- ❌ Gestión manual de estado/timing
- ❌ Re-inventar la rueda

---

## ✅ Recomendación: Opción A - rx.toast Nativo

### Justificación Técnica

1. **Framework nativo**: Ya viene incluido, no hay dependencias nuevas
2. **API consistente**: Presets para success/error/warning/info
3. **Mínimo esfuerzo**: Reemplazar callouts por yield de toast
4. **Mantenible**: Actualizaciones vienen con Reflex

### Configuración Requerida

```python
# rxconfig.py - El toast provider ya viene incluido en rx.App
# No se necesita configuración adicional
```

---

## 📐 Esquema de Implementación Propuesto

### 1. Crear Componente Toast Helper
Ubicación: `registro_gastos/components/toast.py`

```python
import reflex as rx

def toast_success(message: str, description: str = None) -> rx.event.EventSpec:
    """Muestra toast de éxito."""
    return rx.toast.success(
        message,
        description=description,
        duration=4000,
    )

def toast_error(message: str, description: str = None) -> rx.event.EventSpec:
    """Muestra toast de error."""
    return rx.toast.error(
        message,
        description=description,
        duration=6000,
    )
```

### 2. Actualizar States

**Antes:**
```python
async def save(self):
    # ... validación
    self.success = "Gasto creado"
    return GastoState.load_gastos
```

**Después:**
```python
@rx.event
async def save(self):
    # ... validación
    yield rx.toast.success("Gasto creado exitosamente")
    yield GastoState.load_gastos
```

### 3. Puntos de Integración

#### GastoFormState (`registro_gastos/state/gasto_form_state.py`)
- Línea 190: `self.success = "Gasto creado"` → `yield rx.toast.success("Gasto creado")`
- Línea 204: `self.success = "Gasto actualizado"` → `yield rx.toast.success("Gasto actualizado")`
- Línea 233: `self.success = "Gasto eliminado"` → `yield rx.toast.success("Gasto eliminado")`
- Líneas 148, 154, 157, 160, 163, 169, 176, 178, 195, 223: Errores → `yield rx.toast.error()`

#### TarjetaState (`registro_gastos/state/tarjeta_state.py`)
- Línea 374: `self.success = "Tarjeta creada"` → `yield rx.toast.success()`
- Línea 392: `self.success = "Tarjeta actualizada"` → `yield rx.toast.success()`
- Línea 415: `self.success = "Tarjeta eliminada"` → `yield rx.toast.success()`
- Línea 198: `self.extension_success = ...` → `yield rx.toast.success()`
- Múltiples errores: → `yield rx.toast.error()`

#### CategoriaState (`registro_gastos/state/categoria_state.py`)
- Línea 156: `self.success = "Categoría creada"` → `yield rx.toast.success()`
- Línea 186: `self.success = "Categoría actualizada"` → `yield rx.toast.success()`
- Línea 212: `self.success = "Categoría eliminada"` → `yield rx.toast.success()`

#### VinculoState (`registro_gastos/state/vinculo_state.py`)
- Línea 148: `self.exito_invitacion = ...` → `yield rx.toast.success()`
- Múltiples errores: → `yield rx.toast.error()`

### 4. Limpiar Feedback.py

Opción A (Conservar para estados vacíos):
- Mantener `empty_state()`
- Eliminar o deprecate `status_message()`

Opción B (Eliminar completamente):
- Mover `empty_state()` a otro archivo (ej: `components/empty_states.py`)

### 5. Actualizar Páginas

Remover llamadas a `status_message()` en:
- `registro_gastos/pages/gastos.py` (línea 425)
- `registro_gastos/pages/tarjetas.py` (líneas 139, 302)
- `registro_gastos/pages/categorias.py` (línea 134)
- `registro_gastos/pages/compartido.py` (línea 139)

---

## 🔧 Cambios de API Importantes

### Pattern: Handler sin return → yield

**Antes:**
```python
def toggle_formulario(self):
    self.mostrar_formulario = not self.mostrar_formulario
    if not self.mostrar_formulario:
        self._reset_form()
```

**Después (para handlers que muestran toast):**
```python
@rx.event
def toggle_formulario(self):
    self.mostrar_formulario = not self.mostrar_formulario
    if not self.mostrar_formulario:
        self._reset_form()
    # Si necesitas mostrar toast después de reset:
    # yield rx.toast.info("Formulario limpiado")
```

### Conversiones Necesarias

Los handlers async que retornan deben cambiar a `@rx.event` y usar `yield`:

```python
# ANTES
async def save(self) -> Any:
    # ...
    self.success = "Mensaje"
    return SomeState.refresh

# DESPUÉS  
@rx.event
async def save(self):
    # ...
    yield rx.toast.success("Mensaje")
    yield SomeState.refresh
```

---

## 📊 Estimación de Esfuerzo

| Tarea | Complejidad | Tiempo Est. |
|-------|-------------|-------------|
| Crear componente toast helper | Baja | 15 min |
| Actualizar GastoFormState | Media | 30 min |
| Actualizar TarjetaState | Media | 30 min |
| Actualizar CategoriaState | Baja | 15 min |
| Actualizar VinculoState | Baja | 15 min |
| Limpiar páginas (remover status_message) | Baja | 20 min |
| Testing y ajustes | Media | 30 min |
| **Total** | - | **~2.5 horas** |

---

## ⚠️ Consideraciones y Riesgos

### 1. Yield en Handlers
- Todos los handlers que muestren toast deben usar `@rx.event` decorator
- Los handlers sync pueden necesitar conversión a async

### 2. Orden de Ejecución
- Los yields se ejecutan en orden
- Si hay `return` después de `yield`, el return ignora los yields previos

### 3. Compatibilidad
- Reflex 0.8.26 soporta rx.toast
- Verificar que el toast provider esté incluido (viene en rx.App por defecto)

### 4. UX Considerations
- Toast de éxito: 4 segundos (suficiente para leer)
- Toast de error: 6 segundos (más tiempo para procesar)
- Posición: top-right por defecto (no interfiere con navegación móvil)

---

## 🎨 Integración con Diseño Actual

### Colores del Proyecto
El proyecto usa un esquema de colores consistente:
- Primary: `#2094f3` (azul)
- Error: `red` color scheme
- Success: `green` color scheme

### Tailwind V4
El plugin TailwindV4 está configurado en `rxconfig.py`. Los toasts de rx.toast respetarán los estilos del tema automáticamente.

### Responsive Design
- Los toasts se posicionan en esquina superior derecha
- En móvil, pueden ajustarse a top-center
- No interfiere con el bottom navigation bar

---

## 📝 Checklist de Implementación

- [ ] Crear `registro_gastos/components/toast.py` con helpers
- [ ] Actualizar `GastoFormState` para usar yield toast
- [ ] Actualizar `TarjetaState` para usar yield toast  
- [ ] Actualizar `CategoriaState` para usar yield toast
- [ ] Actualizar `VinculoState` para usar yield toast
- [ ] Remover calls a `status_message()` en páginas
- [ ] Decidir destino de `empty_state()` (feedback.py u otro)
- [ ] Testing de todos los flujos CRUD
- [ ] Verificar en móvil (responsive)
- [ ] Documentar en CHANGELOG.md

---

## 🔗 Referencias

- **Documentación oficial**: https://reflex.dev/docs/library/overlay/toast/
- **Issues relevantes**: 
  - #2981 - Initial toast component
  - #3186 - Add toast component (merged)
  - #3422 - Promote toast to main namespace (merged)
  - #4792 - Add toast.loading (merged)
  - #6160 - Bug report (open, related to yield)
- **Repositorio Sonner**: https://github.com/emilkowalski/sonner

---

## 👨‍💻 Notas del Desarrollador

La implementación es **directa y de bajo riesgo**. El rx.toast ya viene integrado en la versión actual de Reflex del proyecto. El patrón de cambio es mecánico: reemplazar asignación a `self.success`/`self.error` por `yield rx.toast.success/error()`.

El beneficio UX es significativo: notificaciones flotantes que no interrumpen el flujo de trabajo del usuario, con auto-dismiss y mejor visibilidad.

**Recomendación: Proceder con Opción A (rx.toast nativo).**

---

*Exploración completada: 2026-04-02*
*Proyecto: registro-gastos*
*Stack: Reflex 0.8.26 + Tailwind V4 + Supabase*