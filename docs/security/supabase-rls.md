# Supabase RLS en tablas `public`

## Objetivo de esta remediación

Cerrar el alerta de Supabase Security Advisor `rls_disabled_in_public` de forma **durable y versionada en repo**.

La fuente de verdad es la migración Alembic:

- `alembic/versions/f2b3c4d5e6f7_enable_rls_public_tables.py`
- `alembic/versions/a7c9e1d2f4b6_enable_rls_on_alembic_version.py`

Tablas cubiertas:

- `usuario`
- `categoria`
- `tarjeta`
- `gasto`
- `cuota`
- `invitacion`
- `vinculo`
- `alembic_version` (metadata de Alembic, requerida para cerrar el hallazgo residual en Security Advisor)

## Límite de seguridad (MUY IMPORTANTE)

Esta remediación protege el acceso vía **Supabase Data API** (PostgREST) con JWT (`auth.uid()`) y políticas RLS.

**No equivale a hardening completo del backend Reflex** cuando éste usa conexión directa por `DATABASE_URL`.

- Si el rol de `DATABASE_URL` tiene `BYPASSRLS` (ej: `postgres`), puede saltar RLS.
- En ese caso, las validaciones de permisos del backend siguen siendo obligatorias.

## Decisión sobre FORCE RLS

En esta versión se deja `NO FORCE ROW LEVEL SECURITY`.

Razón: el rol observado por `DATABASE_URL` fue `postgres` con `rolbypassrls = true`, y forzar RLS sin rediseñar el rol de backend no da una mejora real y puede introducir riesgos operativos.

Antes de evaluar `FORCE RLS`, primero:

1. Migrar backend a un rol sin `BYPASSRLS`.
2. Validar ownership de tablas y flujos de escritura internos.
3. Recién ahí, evaluar `ALTER TABLE ... FORCE ROW LEVEL SECURITY` tabla por tabla.

## Deuda priorizada para una etapa futura

Este hardening **NO bloquea el MVP actual**, pero debe encararse antes de exponer la app como producto real para terceros (por ejemplo, beta amplia o app móvil publicada en Play Store).

### Cuándo hacerlo

- Antes de abrir la app a usuarios reales fuera de pruebas controladas.
- Antes de publicar una app móvil que use el mismo backend.
- Antes de depender de que la base de datos sea la última línea de defensa para datos financieros de terceros.

### Alcance recomendado para el próximo cambio

Nombre sugerido del cambio futuro: `harden-direct-postgres-backend-access`.

Objetivo del primer incremento:

1. Separar credencial de runtime vs credencial administrativa/migraciones.
2. Dejar de usar un rol con `BYPASSRLS` en el backend normal.
3. Propagar la identidad del usuario autenticado al contexto SQL transaccional.
4. Endurecer primero flujos owner-scoped (perfil propio, tarjetas propias, gastos propios, cuotas propias).
5. Dejar para una fase posterior los flujos cross-user/compartidos más complejos y la evaluación de `FORCE RLS`.

### Razón arquitectónica

Hoy la app tiene autenticación de usuario, pero la sesión SQL del backend no hereda automáticamente esa identidad. Mientras el runtime use un rol privilegiado, parte de la autorización sigue dependiendo de checks en Python. Eso puede ser aceptable en una etapa temprana, pero no es la postura final deseable para una app pública.

## Matriz resumida de políticas

- `usuario`: lectura/actualización solo propio perfil (`id = auth.uid()`).
- `categoria`: lectura de predefinidas + propias; CRUD solo categorías propias no predefinidas.
- `tarjeta`: CRUD owner-only (`usuario_id = auth.uid()`).
- `gasto`: CRUD owner-only + lectura compartida entre usuarios vinculados.
- `cuota`: hereda acceso desde `gasto` (owner o vinculado para lectura; owner para escritura).
- `invitacion`: lectura para emisor o destinatario (resuelto por `auth.uid() -> usuario.email`); escrituras del emisor.
- `vinculo`: lectura/inserción/eliminación para cualquiera de los dos participantes.

## Validaciones operativas

### 1) Confirmar estado RLS/FORCE

```sql
SELECT
  c.relname,
  c.relrowsecurity AS rls_enabled,
  c.relforcerowsecurity AS force_rls,
  pg_get_userbyid(c.relowner) AS table_owner
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relname IN ('usuario','categoria','tarjeta','gasto','cuota','invitacion','vinculo','alembic_version')
ORDER BY c.relname;
```

### 2) Inspeccionar políticas aplicadas

```sql
SELECT
  tablename,
  policyname,
  cmd,
  roles,
  qual,
  with_check
FROM pg_policies
WHERE schemaname = 'public'
  AND tablename IN ('usuario','categoria','tarjeta','gasto','cuota','invitacion','vinculo','alembic_version')
ORDER BY tablename, policyname;
```

> Nota: `public.alembic_version` no requiere políticas de negocio; con RLS habilitado y sin policies queda inaccesible para roles no privilegiados, que es el objetivo de seguridad para esta tabla de metadata.

### 3) Verificar riesgo del rol backend

```sql
SELECT current_user, session_user;

SELECT rolname, rolbypassrls, rolsuper
FROM pg_roles
WHERE rolname = current_user;
```

### 4) Security Advisor

Re-ejecutar Security Advisor en Supabase y verificar que desaparece `rls_disabled_in_public` para las tablas cubiertas.

## Rollback

Rollback técnico con Alembic:

```bash
uv run alembic downgrade f2b3c4d5e6f7
```

El downgrade de esta migración deshabilita RLS en `alembic_version`.

Para revertir también la remediación base de tablas de dominio:

```bash
uv run alembic downgrade 9451dd8d4da3
```
