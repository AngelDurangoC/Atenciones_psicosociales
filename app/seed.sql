-- Usuarios de prueba para cada rol
INSERT OR IGNORE INTO usuarios (nombre, documento, usuario, pin, rol, coordinacion, activo) VALUES
('Administrador', '90000001', 'admin', '000000', 'administrador', 'General', 1),
('Coordinador', '90000002', 'coordinador', '111111', 'coordinador', 'General', 1),
('Profesional Psicológico', '90000003', 'profesional', '222222', 'profesional', 'General', 1),
('Aprendiz de prueba', '00000000', 'aprendiz1', '333333', 'aprendiz', 'General', 1);

-- Datos de aprendices (vinculados a usuarios de rol 'aprendiz')
INSERT OR IGNORE INTO aprendices (usuario_id, documento, nombre, apellido, correo, telefono, programa, ficha, estado) VALUES
(
    (SELECT id FROM usuarios WHERE usuario = 'aprendiz1'),
    '00000000',
    'Aprendiz',
    'de prueba',
    'aprendiz@example.invalid',
    NULL,
    'Programa de prueba',
    'PRUEBA-001',
    'Activo'
);

-- Restore demo PINs only when an existing seeded account has no PIN assigned.
UPDATE usuarios SET pin = '000000'
WHERE usuario = 'admin' AND rol = 'administrador' AND pin IS NULL
  AND NOT EXISTS (SELECT 1 FROM usuarios WHERE pin = '000000');
UPDATE usuarios SET pin = '111111'
WHERE usuario = 'coordinador' AND rol = 'coordinador' AND pin IS NULL
  AND NOT EXISTS (SELECT 1 FROM usuarios WHERE pin = '111111');
UPDATE usuarios SET pin = '222222'
WHERE usuario = 'profesional' AND rol = 'profesional' AND pin IS NULL
  AND NOT EXISTS (SELECT 1 FROM usuarios WHERE pin = '222222');
UPDATE usuarios SET pin = '333333'
WHERE usuario = 'aprendiz1' AND rol = 'aprendiz' AND pin IS NULL
  AND NOT EXISTS (SELECT 1 FROM usuarios WHERE pin = '333333');

UPDATE usuarios SET documento = '90000001'
WHERE usuario = 'admin' AND documento IS NULL
  AND NOT EXISTS (SELECT 1 FROM usuarios WHERE documento = '90000001');
UPDATE usuarios SET documento = '90000002'
WHERE usuario = 'coordinador' AND documento IS NULL
  AND NOT EXISTS (SELECT 1 FROM usuarios WHERE documento = '90000002');
UPDATE usuarios SET documento = '90000003'
WHERE usuario = 'profesional' AND documento IS NULL
  AND NOT EXISTS (SELECT 1 FROM usuarios WHERE documento = '90000003');
UPDATE usuarios SET documento = '00000000'
WHERE usuario = 'aprendiz1' AND documento IS NULL
  AND NOT EXISTS (SELECT 1 FROM usuarios WHERE documento = '00000000');

UPDATE aprendices
SET usuario_id = (SELECT id FROM usuarios WHERE usuario = 'aprendiz1')
WHERE documento = '00000000'
  AND usuario_id IS NULL
  AND NOT EXISTS (
      SELECT 1 FROM aprendices existente
      WHERE existente.usuario_id = (SELECT id FROM usuarios WHERE usuario = 'aprendiz1')
  );

INSERT INTO atenciones
    (aprendiz_id, usuario_id, fecha, tipo, coordinacion, motivo, descripcion, observaciones, estado)
SELECT a.id, u.id, '2025-01-15', 'Orientación', 'General',
       'Consulta de orientación inicial', 'Atención demostrativa para pruebas.',
       'Se acuerda realizar seguimiento.', 'Cerrada'
FROM aprendices a
JOIN usuarios u ON u.usuario = 'profesional'
             AND u.rol = 'profesional'
             AND u.activo = 1
WHERE a.documento = '00000000'
  AND NOT EXISTS (
      SELECT 1 FROM atenciones existente
      WHERE existente.aprendiz_id = a.id
        AND existente.fecha = '2025-01-15'
        AND existente.motivo = 'Consulta de orientación inicial'
  );

INSERT INTO seguimientos (atencion_id, fecha, descripcion, responsable_id, estado)
SELECT a.id, '2025-01-22', 'Seguimiento demostrativo de la atención inicial.', u.id, 'Completado'
FROM atenciones a
JOIN usuarios u ON u.usuario = 'profesional'
             AND u.rol = 'profesional'
             AND u.activo = 1
WHERE a.fecha = '2025-01-15'
  AND a.motivo = 'Consulta de orientación inicial'
  AND NOT EXISTS (
      SELECT 1 FROM seguimientos existente
      WHERE existente.atencion_id = a.id
        AND existente.descripcion = 'Seguimiento demostrativo de la atención inicial.'
  );