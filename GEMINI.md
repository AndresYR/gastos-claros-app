# GEMINI.md - Registro de Gastos

Este archivo proporciona contexto al agente AI de Windsurf para asistir en el desarrollo del proyecto.

---

## 📋 Resumen del Proyecto

**Nombre:** Sistema de Registro de Gastos  
**Framework:** Reflex (Python fullstack)
**Package Manager:** uv  
**Base de Datos:** PostgreSQL (via Supabase)  
**Estado:** En desarrollo - Fase de inicio  
**Objetivo:** MVP funcional en 11-13 días

### ¿Qué es este proyecto?

Una aplicación web para llevar un registro detallado de gastos personales con múltiples formas de pago (efectivo, débito, crédito), diseñada especialmente para gestionar tarjetas de crédito, seguimiento de cuotas, y categorización de gastos. Permite compartir visualización entre múltiples usuarios (parejas, familias).

---

## 🎯 Funcionalidades Core (MVP)

### 1. Autenticación de Usuarios
- Registro e inicio de sesión
- Sesiones persistentes
- Múltiples usuarios pueden usar la app

### 2. Gestión de Tarjetas
- Tarjetas de débito y crédito
- Tarjetas titulares y extensiones (vinculadas)
- Información: límite, día de cierre, día de vencimiento

### 3. Categorización de Gastos
- **14 categorías predefinidas:**
  - 🛒 Supermercado
  - 💊 Farmacia
  - 🍔 Comida
  - 🛍️ Compras
  - 🚗 Transporte
  - 🏠 Hogar
  - 💡 Servicios
  - 🎬 Entretenimiento
  - 👕 Ropa
  - 🏥 Salud
  - 📚 Educación
  - ⛽ Combustible
  - 📱 Tecnología
  - 💼 Otros
- **Categorías personalizadas por usuario:**
  - Cada usuario crea las suyas
  - Con ícono y color personalizado
  - Solo visibles para quien las creó

### 4. Registro de Gastos
- Monto, fecha, descripción
- **Categoría (obligatorio)**
- Forma de pago: efectivo, débito, crédito
- Tarjeta utilizada (si aplica)
- Cantidad de cuotas (si es crédito)
- Auto-generación de cuotas con fechas de vencimiento

### 5. Visualización Compartida
- Cada usuario ve sus propios gastos
- Vista consolidada de gastos entre usuarios seleccionados
- Útil para parejas/familias que comparten finanzas

### 6. Reportes Mensuales
- Total por forma de pago
- Total por tarjeta de crédito
- Total por categoría
- Cuotas pagadas y pendientes
- Desglose por usuario

---

## 🗄️ Modelo de Datos

### Usuario
```python
- id: str (PK, UUID - synced con auth.users)
- nombre: str
- email: str (unique)
- created_at: datetime
- updated_at: datetime (nullable)
```

### Categoria
```python
- id: int (PK)
- nombre: str
- es_predefinida: bool
- usuario_id: str (FK → Usuario, nullable)
- icono: str  # Emoji
- color: str  # Hex color
- created_at: datetime
```

**Reglas:**
- Si `es_predefinida = True` → `usuario_id = None` (disponible para todos)
- Si `es_predefinida = False` → `usuario_id` es obligatorio (privada del usuario)
- No se pueden eliminar categorías con gastos asociados

### Tarjeta
```python
- id: int (PK)
- nombre: str
- banco: str
- tipo: str  # "debito" o "credito"
- usuario_id: str (FK → Usuario)
- tarjeta_principal_id: int (FK → Tarjeta, nullable)
- limite: Decimal (nullable, solo crédito)
- dia_cierre: int (nullable, solo crédito, 1-31)
- dia_vencimiento: int (nullable, solo crédito, 1-31)
- created_at: datetime
```

**Reglas:**
- Si `tipo = "debito"` → límite, cierre, vencimiento deben ser `None`
- Si `tipo = "credito"` → límite, cierre, vencimiento son obligatorios
- Si `tarjeta_principal_id` tiene valor → es extensión de otra tarjeta

### Gasto
```python
- id: int (PK)
- monto: Decimal
- fecha: date
- descripcion: str (nullable)
- forma_pago: str  # "efectivo", "debito", "credito"
- usuario_id: str (FK → Usuario)
- tarjeta_id: int (FK → Tarjeta, nullable)
- categoria_id: int (FK → Categoria)  # OBLIGATORIO
- cantidad_cuotas: int (default: 1)
- created_at: datetime
```

**Reglas:**
- Si `forma_pago = "efectivo"` → `tarjeta_id = None`
- Si `forma_pago = "debito"` o `"credito"` → `tarjeta_id` obligatorio
- Si `forma_pago = "debito"` → `cantidad_cuotas = 1`
- `categoria_id` es siempre obligatorio

### Cuota
```python
- id: int (PK)
- gasto_id: int (FK → Gasto)
- numero_cuota: int
- monto: Decimal
- fecha_vencimiento: date
- pagada: bool (default: False)
- created_at: datetime
```

**Reglas:**
- Se generan automáticamente al crear un gasto
- `monto = gasto.monto / gasto.cantidad_cuotas`
- `fecha_vencimiento` se calcula según `tarjeta.dia_vencimiento`

---

## 🏗️ Arquitectura y Estructura

### Stack Tecnológico
```
Frontend + Backend: Reflex (Python)
Base de Datos: PostgreSQL (Supabase)
ORM: SQLAlchemy (incluido en Reflex)
Autenticación: Supabase Auth
Hosting: Reflex Cloud o Railway
```

### Autenticación (Supabase Auth)

Variables de entorno requeridas:
```
SUPABASE_URL=
SUPABASE_ANON_KEY=
```

 Notas:
 - Los tokens de sesión se persisten en el cliente usando `rx.LocalStorage`.
 - Rutas:
   - `/` requiere autenticación.
   - `/login` y `/registro` requieren usuario anónimo.
 - Al cargar una página protegida, `AuthState.require_auth` valida la sesión y redirige a `/login` si no hay sesión válida.

 Modelo de usuario:
 - Se mantiene una tabla `public.usuario` para perfil/relaciones, sincronizada con `auth.users`.
 - `Usuario.id` es UUID (`str`) y coincide con `auth.users.id`.
 - La contraseña NO se almacena en `public.usuario`.

 SQL (Supabase) - Trigger de sincronización `auth.users` → `public.usuario`:
 ```sql
 CREATE OR REPLACE FUNCTION public.sync_usuario_from_auth()
 RETURNS TRIGGER AS $$
 BEGIN
   IF (TG_OP = 'INSERT') THEN
     INSERT INTO public.usuario (id, email, nombre, created_at)
     VALUES (
       NEW.id,
       NEW.email,
       COALESCE(NEW.raw_user_meta_data->>'nombre', 'Usuario'),
       NOW()
     )
     ON CONFLICT (id) DO NOTHING;
   ELSIF (TG_OP = 'UPDATE') THEN
     UPDATE public.usuario
     SET email = NEW.email, updated_at = NOW()
     WHERE id = NEW.id;
   END IF;
   RETURN NEW;
 END;
 $$ LANGUAGE plpgsql SECURITY DEFINER;

 DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
 CREATE TRIGGER on_auth_user_created
   AFTER INSERT ON auth.users
   FOR EACH ROW EXECUTE FUNCTION public.sync_usuario_from_auth();

 DROP TRIGGER IF EXISTS on_auth_user_updated ON auth.users;
 CREATE TRIGGER on_auth_user_updated
   AFTER UPDATE ON auth.users
   FOR EACH ROW EXECUTE FUNCTION public.sync_usuario_from_auth();
 ```

 SQL (Supabase) - RLS base sugerida:
 ```sql
 ALTER TABLE usuario ENABLE ROW LEVEL SECURITY;
 CREATE POLICY "Usuarios ven su propio perfil"
 ON usuario FOR SELECT
 USING (auth.uid() = id);
 CREATE POLICY "Usuarios actualizan su propio perfil"
 ON usuario FOR UPDATE
 USING (auth.uid() = id);

 ALTER TABLE tarjeta ENABLE ROW LEVEL SECURITY;
 ALTER TABLE gasto ENABLE ROW LEVEL SECURITY;
 ALTER TABLE categoria ENABLE ROW LEVEL SECURITY;
 ```

### Seguridad RLS (fuente de verdad en repo)

- Migración versionada: `alembic/versions/f2b3c4d5e6f7_enable_rls_public_tables.py`
- Runbook y límites: `docs/security/supabase-rls.md`

**Boundary importante:** este cambio está orientado a proteger Supabase Data API (PostgREST) con RLS.
No implica hardening total del backend Reflex si usa conexión directa `DATABASE_URL` con roles que puedan bypass RLS.

`FORCE ROW LEVEL SECURITY` queda deshabilitado por defecto hasta validar rol backend sin `BYPASSRLS` y compatibilidad operativa.

**Deuda futura priorizada:** el hardening del backend directo a Postgres queda documentado para una etapa posterior bajo el cambio sugerido `harden-direct-postgres-backend-access`. No bloquea el MVP actual, pero debe encararse antes de una beta amplia o una app móvil pública.

### Estructura de Carpetas Esperada
```
proyecto/
├── .web/                 # Generado por Reflex
├── assets/               # Imágenes, CSS custom
├── docs/
│   └── Registro de Gastos/  # Documentación del proyecto
│       ├── BD - Registro de Gastos.md
│       ├── Plan de Trabajo - MVP Registro de Gastos.md
│       └── Descripción del Proyecto - Registro de Gasto.md
├── proyecto/             # Código fuente principal
│   ├── __init__.py
│   ├── proyecto.py       # Punto de entrada
│   ├── models/           # Modelos SQLAlchemy
│   │   ├── usuario.py
│   │   ├── categoria.py
│   │   ├── tarjeta.py
│   │   ├── gasto.py
│   │   └── cuota.py
│   ├── pages/            # Páginas de la app
│   │   ├── index.py
│   │   ├── login.py
│   │   ├── registro.py
│   │   ├── tarjetas.py
│   │   ├── categorias.py
│   │   ├── gastos.py
│   │   ├── reportes.py
│   │   └── compartido.py
│   ├── components/       # Componentes reutilizables
│   │   ├── navbar.py
│   │   ├── forms.py
│   │   └── tables.py
│   └── state/            # Estados de Reflex
│       ├── auth_state.py
│       ├── tarjeta_state.py
│       ├── categoria_state.py
│       ├── gasto_state.py
│       └── reporte_state.py
├── AGENT.md              # Este archivo
├── README.md             # Documentación pública
├── rxconfig.py           # Configuración de Reflex
└── requirements.txt      # Dependencias Python
```

---

## 📅 Plan de Desarrollo (Referencia)

**Fase Actual:** Configuración inicial

### Fases Siguientes:
1. ✅ Setup Inicial (Día 1)
2. ✅ Modelo de Datos (Día 1-2)
3. ⏳ Autenticación (Día 2-3)
4. ⏳ CRUD de Tarjetas (Día 3-4)
5. ⏳ CRUD de Categorías (Día 4-5)
6. ⏳ CRUD de Gastos (Día 5-7)
7. ⏳ Vista Compartida (Día 7-8)
8. ⏳ Reporte Mensual (Día 8-9)
9. ⏳ UI/UX y Pulido (Día 9-10)
10. ⏳ Testing (Día 10-11)
11. ⏳ Deploy (Día 11-12)

---

## 🔍 Convenciones de Código

### Nombres de Variables y Funciones
- **Snake_case:** para funciones, variables, archivos Python
- **PascalCase:** para clases, modelos
- Español para nombres de dominio (Usuario, Tarjeta, Gasto)
- Inglés para términos técnicos (state, event_handler)

### Modelos SQLAlchemy
```python
# Ejemplo de estructura esperada
class Categoria(rx.Model, table=True):
    id: int = Field(primary_key=True)
    nombre: str
    es_predefinida: bool = Field(default=False)
    usuario_id: Optional[int] = Field(foreign_key="usuario.id")
    icono: str
    color: str
    created_at: datetime = Field(default_factory=datetime.now)
```

### Estados de Reflex
```python
# Separar estados por dominio
class CategoriaState(rx.State):
    categorias: list[Categoria] = []
    categoria_actual: Optional[Categoria] = None
    
    def cargar_categorias(self):
        # Predefinidas + personalizadas del usuario
        pass
    
    def crear_categoria(self, nombre: str, icono: str, color: str):
        # Validar unicidad por usuario
        pass
```

---

## ⚠️ Consideraciones Importantes

### Validaciones Críticas
1. **Categoría obligatoria:** Todo gasto debe tener una categoría
2. **Tarjeta según forma de pago:** 
   - Efectivo → `tarjeta_id = None`
   - Débito/Crédito → `tarjeta_id` obligatorio
3. **Cuotas solo en crédito:** Débito siempre es 1 cuota
4. **Categorías personalizadas:** Solo visibles para su creador
5. **No eliminar categorías con gastos:** Validar antes de delete

### Cálculos Importantes
```python
# Generación de cuotas
def generar_cuotas(gasto: Gasto):
    monto_cuota = gasto.monto / gasto.cantidad_cuotas
    for i in range(1, gasto.cantidad_cuotas + 1):
        fecha_venc = calcular_fecha_vencimiento(
            gasto.fecha, 
            gasto.tarjeta.dia_vencimiento,
            i
        )
        Cuota(
            gasto_id=gasto.id,
            numero_cuota=i,
            monto=monto_cuota,
            fecha_vencimiento=fecha_venc,
            pagada=False
        )
```

### Seed de Categorías Predefinidas
Cuando se inicialice la BD, ejecutar seed para crear las 14 categorías predefinidas con sus íconos y colores (ver lista completa en sección "Funcionalidades Core").

---

## 🎨 UI/UX Guidelines

### Componentes Clave
- **Selector de categoría:** Mostrar íconos + colores + nombres
- **Lista de gastos:** Incluir badge de categoría colorido
- **Formulario de gasto:** Selector de categoría obligatorio
- **Reportes:** Gráficos visuales por categoría (fase post-MVP)

### Paleta de Colores (sugerida)
- Primario: Azul (#2196F3)
- Secundario: Verde (#4CAF50)
- Acento: Naranja (#FF9800)
- Peligro: Rojo (#F44336)
- Las categorías usan sus propios colores

---

## 📚 Recursos y Referencias

### Documentación del Proyecto
Toda la documentación detallada está en: `Registro de Gastos/`

1. **BD - Registro de Gastos.md**
   - Diagrama ER completo
   - Tipos de datos
   - Reglas de negocio
   - Consultas SQL de ejemplo

2. **Plan de Trabajo - MVP Registro de Gastos.md**
   - Cronograma detallado
   - Tareas por fase
   - Stack tecnológico
   - Entregables esperados

3. **Descripción del Proyecto - Registro de Gasto.md**
   - Visión general del producto
   - Casos de uso
   - Ejemplos prácticos
   - Beneficios

### Links Útiles
- Reflex Docs: https://reflex.dev/docs
- Supabase: https://supabase.com/docs
- SQLAlchemy: https://docs.sqlalchemy.org/

---

## 🚀 Comandos Útiles

```bash
# Iniciar servidor de desarrollo
reflex run

# Crear migración
reflex db makemigrations

# Aplicar migraciones
reflex db migrate

# Exportar para producción
reflex export

# Limpiar caché
reflex clear
```

---

## 💡 Sugerencias para el Agente

### Cuando te pida crear modelos:
1. Revisar primero `Registro de Gastos/BD - Registro de Gastos.md`
2. Seguir exactamente los tipos de datos especificados
3. Incluir todas las validaciones mencionadas en "Reglas de Negocio"
4. Crear índices según la sección "Índices Recomendados"

### Cuando te pida crear formularios:
1. Categoría debe ser un selector visual (íconos + colores)
2. Validar en frontend según las reglas (ej: débito no permite >1 cuota)
3. Mostrar campos condicionales (ej: tarjeta solo si no es efectivo)

### Cuando te pida crear reportes:
1. Incluir siempre desglose por categoría
2. Mostrar cuotas pendientes vs pagadas
3. Filtros por fecha, usuario, forma de pago, categoría

### Cuando te pida ayuda con queries:
1. Consultar ejemplos en `Registro de Gastos/BD - Registro de Gastos.md` → sección "Consultas Típicas"
2. Usar JOINs apropiados (LEFT JOIN para tarjetas, INNER JOIN para categorías)
3. Considerar índices al diseñar queries

---

## 🐛 Problemas Conocidos / A Tener en Cuenta

1. **División de monto en cuotas:** Puede generar decimales impares (ej: $100 en 3 cuotas = $33.33, $33.33, $33.34). Implementar redondeo inteligente.

2. **Cálculo de fechas de vencimiento:** Si el día de vencimiento cae en un mes sin ese día (ej: 31 en febrero), usar el último día del mes.

3. **Categorías predefinidas:** Al actualizar la app, NO sobrescribir categorías predefinidas existentes. Solo agregar nuevas si es necesario.

4. **Eliminación en cascada:** Al eliminar un gasto, eliminar automáticamente sus cuotas. Al eliminar un usuario, considerar qué hacer con gastos compartidos.

---

## ⚠️ APIs Obsoletas de Reflex - NO USAR

### **CRÍTICO: EventSpec ya NO existe**

❌ **NO usar:**
```python
# OBSOLETO - NO FUNCIONA
from reflex.event import EventSpec

def mi_handler() -> EventSpec:
    return rx.redirect("/")
```

✅ **Usar en su lugar:**
```python
# CORRECTO - API actual de Reflex
def mi_handler(self):
    return rx.redirect("/")

# Para event handlers con decorador
@rx.event
async def mi_handler_async(self):
    # código
    return rx.redirect("/")
```

### **Decoradores de Eventos**

✅ **Forma correcta:**
```python
class MiState(rx.State):
    @rx.event
    async def cargar_datos(self):
        # código async
        pass
    
    def procesar_form(self, form_data: dict):
        # código sync (sin decorador necesario)
        pass
```

### **Formularios y Submit Handlers**

✅ **Forma correcta:**
```python
rx.form(
    rx.input(name="email"),
    rx.button("Enviar", type="submit"),
    on_submit=MiState.procesar_form,  # Sin EventSpec
)
```

### **Redirects**

✅ **Siempre usar `return`:**
```python
def login(self, form_data: dict):
    # validaciones
    if success:
        return rx.redirect("/dashboard")  # ✅ CON return
    else:
        self.error = "Error"
        # NO return si no hay redirect
```

### **Event Chains (múltiples acciones)**

✅ **Forma correcta de encadenar eventos:**
```python
def guardar_y_redirigir(self):
    self.guardar_datos()
    return rx.redirect("/lista")

# O usando yield para múltiples retornos
def proceso_complejo(self):
    yield rx.call_script("console.log('Iniciando')")
    self.procesar()
    yield rx.redirect("/completado")
```

**NOTA IMPORTANTE:** Si encuentras código con `EventSpec` en ejemplos antiguos de Reflex, ignorarlo. La API cambió en versiones recientes.

---

## ✅ Checklist de Implementación

Al completar cada feature, verificar:

- [ ] Modelo creado con todas las relaciones
- [ ] Validaciones de negocio implementadas
- [ ] Estado de Reflex con handlers necesarios
- [ ] Página/componente UI funcional
- [ ] CRUD completo (Create, Read, Update, Delete)
- [ ] Permisos de usuario verificados
- [ ] Queries optimizadas con índices
- [ ] Datos de prueba insertados
- [ ] Documentado en código con comentarios

---

## 🎯 Objetivos de Calidad

- **Prioridad 1:** Funcionalidad correcta (sin bugs críticos)
- **Prioridad 2:** Experiencia de usuario fluida
- **Prioridad 3:** Código limpio y mantenible
- **Prioridad 4:** Optimización de performance

Este es un MVP, así que velocidad > perfección, pero siempre manteniendo calidad base.

---

**Última actualización:** 2025-02-17  
**Versión del documento:** 1.0
