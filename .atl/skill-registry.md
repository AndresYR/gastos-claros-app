# Skill Registry - Registro de Gastos

Este registro mapea las capacidades de los agentes a las necesidades técnicas del proyecto.

## User Skills Trigger Table

| Skill | Match Pattern | Trigger Context |
|-------|---------------|-----------------|
| reflex-dev | `*.py`, `rxconfig.py` | Desarrollo de componentes, estados y eventos de Reflex. |
| supabase-postgres-best-practices | `*.sql`, `supabase_client.py` | Diseño de esquemas, RLS, queries y performance en Postgres/Supabase. |
| python-performance-optimization | `*.py` | Optimización de cuellos de botella, manejo de memoria y profiling. |
| go-testing | `*.go` | Testing en Go (si aplica fuera del core). |
| judgment-day | `*` | Revisión adversarial y control de calidad crítico. |

## Compact Rules

### reflex-dev
- **CRÍTICO**: No usar `EventSpec` (API obsoleta). Usar `rx.event` o handlers directos en el State.
- **Frontend**: Componentes en `registro_gastos/components`, páginas en `pages/`.
- **State**: Dividir lógica por dominio en `registro_gastos/state/`.
- **Styling**: Preferir Vanilla CSS (o Tailwind V4 si ya está integrado) siguiendo el sistema de diseño del proyecto.

### supabase-postgres-best-practices
- **Seguridad**: RLS es obligatorio. El `auth.uid()` debe coincidir con `usuario.id`.
- **Performance**: Evitar N+1 en cuotas de gastos. Usar índices en `usuario_id` y `categoria_id`.
- **Esquema**: Nombres de tablas en singular (Usuario, Tarjeta) según `GEMINI.md`.

### python-performance-optimization
- **Uso**: Aplicar al calcular fechas de vencimiento de cuotas y reportes mensuales complejos.
- **Métrica**: Priorizar latencia en la UI de Reflex.

## Project Conventions
- **Naming**: `snake_case` para funciones/archivos, `PascalCase` para modelos (en Español).
- **Idioma**: Dominio en Español (Gasto, Cuota), técnica en Inglés (State, event_handler).
- **Arquitectura**: Modelos SQLAlchemy con `rx.Model`. Sincronización con `auth.users` via triggers SQL.
