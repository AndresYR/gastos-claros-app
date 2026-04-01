-- ============================================
-- HABILITAR RLS Y CREAR POLÍTICAS DE SEGURIDAD
-- Ejecutar en SQL Editor de Supabase
-- ============================================

-- ============================================
-- USUARIO
-- ============================================
ALTER TABLE usuario ENABLE ROW LEVEL SECURITY;

-- El usuario puede leer su propio registro
CREATE POLICY "usuario_solo_propio" ON usuario
    FOR SELECT USING (auth.uid() = id);

-- Solo el usuario puede actualizar su propio registro
CREATE POLICY "usuario_actualiza_propio" ON usuario
    FOR UPDATE USING (auth.uid() = id);

-- No se permite delete ni insert público


-- ============================================
-- CATEGORIA
-- ============================================
ALTER TABLE categoria ENABLE ROW LEVEL SECURITY;

-- Cualquier usuario puede leer categorías predefinidas
CREATE POLICY "categoria_lee_predefinidas" ON categoria
    FOR SELECT USING (es_predefinida = true);

-- Usuarios pueden leer sus propias categorías
CREATE POLICY "categoria_lee_propias" ON categoria
    FOR SELECT USING (usuario_id = auth.uid());

-- Usuarios pueden crear sus propias categorías
CREATE POLICY "categoria_inserta_propia" ON categoria
    FOR INSERT WITH CHECK (usuario_id = auth.uid());

-- Usuarios pueden actualizar sus propias categorías
CREATE POLICY "categoria_actualiza_propia" ON categoria
    FOR UPDATE USING (usuario_id = auth.uid());

-- Usuarios pueden eliminar sus propias categorías
CREATE POLICY "categoria_elimina_propia" ON categoria
    FOR DELETE USING (usuario_id = auth.uid());


-- ============================================
-- TARJETA
-- ============================================
ALTER TABLE tarjeta ENABLE ROW LEVEL SECURITY;

-- Usuarios pueden leer sus propias tarjetas
CREATE POLICY "tarjeta_lee_propia" ON tarjeta
    FOR SELECT USING (usuario_id = auth.uid());

-- Usuarios pueden crear tarjetas propias
CREATE POLICY "tarjeta_inserta_propia" ON tarjeta
    FOR INSERT WITH CHECK (usuario_id = auth.uid());

-- Usuarios pueden actualizar sus propias tarjetas
CREATE POLICY "tarjeta_actualiza_propia" ON tarjeta
    FOR UPDATE USING (usuario_id = auth.uid());

-- Usuarios pueden eliminar sus propias tarjetas
CREATE POLICY "tarjeta_elimina_propia" ON tarjeta
    FOR DELETE USING (usuario_id = auth.uid());


-- ============================================
-- GASTO
-- ============================================
ALTER TABLE gasto ENABLE ROW LEVEL SECURITY;

-- Usuarios pueden leer sus propios gastos
CREATE POLICY "gasto_lee_propio" ON gasto
    FOR SELECT USING (usuario_id = auth.uid());

-- Usuarios pueden crear sus propios gastos
CREATE POLICY "gasto_inserta_propio" ON gasto
    FOR INSERT WITH CHECK (usuario_id = auth.uid());

-- Usuarios pueden actualizar sus propios gastos
CREATE POLICY "gasto_actualiza_propio" ON gasto
    FOR UPDATE USING (usuario_id = auth.uid());

-- Usuarios pueden eliminar sus propios gastos
CREATE POLICY "gasto_elimina_propio" ON gasto
    FOR DELETE USING (usuario_id = auth.uid());


-- ============================================
-- CUOTA
-- ============================================
ALTER TABLE cuota ENABLE ROW LEVEL SECURITY;

-- Permite acceso a cuotas de gastos del usuario
-- (Se une con gasto para filtrar por usuario)
CREATE POLICY "cuota_lee_propia" ON cuota
    FOR SELECT USING (
        EXISTS (SELECT 1 FROM gasto WHERE gasto.id = cuota.gasto_id AND gasto.usuario_id = auth.uid())
    );

CREATE POLICY "cuota_inserta_propia" ON cuota
    FOR INSERT WITH CHECK (
        EXISTS (SELECT 1 FROM gasto WHERE gasto.id = cuota.gasto_id AND gasto.usuario_id = auth.uid())
    );

CREATE POLICY "cuota_actualiza_propia" ON cuota
    FOR UPDATE USING (
        EXISTS (SELECT 1 FROM gasto WHERE gasto.id = cuota.gasto_id AND gasto.usuario_id = auth.uid())
    );

CREATE POLICY "cuota_elimina_propia" ON cuota
    FOR DELETE USING (
        EXISTS (SELECT 1 FROM gasto WHERE gasto.id = cuota.gasto_id AND gasto.usuario_id = auth.uid())
    );


-- ============================================
-- VINCULO (para datos compartidos)
-- ============================================
ALTER TABLE vinculo ENABLE ROW LEVEL SECURITY;

-- Usuarios pueden leer vínculos donde son parte
CREATE POLICY "vinculo_lee_propio" ON vinculo
    FOR SELECT USING (usuario_1_id = auth.uid() OR usuario_2_id = auth.uid());

-- Usuarios pueden crear vínculos donde son usuario_1
CREATE POLICY "vinculo_inserta_propio" ON vinculo
    FOR INSERT WITH CHECK (usuario_1_id = auth.uid());

-- No se permite actualizar o eliminar vínculos directamente


-- ============================================
-- INVITACION
-- ============================================
ALTER TABLE invitacion ENABLE ROW LEVEL SECURITY;

-- Usuarios pueden leer invitaciones que enviaron o recibieron
CREATE POLICY "invitacion_lee_propia" ON invitacion
    FOR SELECT USING (emisor_id = auth.uid());

-- Usuarios pueden crear invitaciones propias
CREATE POLICY "invitacion_inserta_propia" ON invitacion
    FOR INSERT WITH CHECK (emisor_id = auth.uid());

-- Usuarios pueden actualizar sus propias invitaciones
CREATE POLICY "invitacion_actualiza_propia" ON invitacion
    FOR UPDATE USING (emisor_id = auth.uid());

-- Usuarios pueden eliminar sus propias invitaciones
CREATE POLICY "invitacion_elimina_propia" ON invitacion
    FOR DELETE USING (emisor_id = auth.uid());
