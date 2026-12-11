CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    documento TEXT UNIQUE,
    usuario TEXT NOT NULL UNIQUE,
    pin TEXT NOT NULL UNIQUE
        CHECK (length(pin) BETWEEN 4 AND 6 AND pin NOT GLOB '*[^0-9]*'),
    rol TEXT NOT NULL DEFAULT 'aprendiz'
        CHECK (rol IN ('aprendiz', 'profesional', 'coordinador', 'administrador')),
    coordinacion TEXT,
    activo INTEGER NOT NULL DEFAULT 1,
    creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS aprendices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER UNIQUE,
    documento TEXT NOT NULL UNIQUE,
    nombre TEXT NOT NULL,
    apellido TEXT NOT NULL,
    correo TEXT,
    telefono TEXT,
    programa TEXT,
    ficha TEXT,
    estado TEXT NOT NULL DEFAULT 'Activo',
    observaciones TEXT,
    creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS solicitudes_atencion (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    aprendiz_id INTEGER NOT NULL,
    fecha_solicitud TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fecha_cita TEXT,
    tipo_solicitud TEXT NOT NULL,
    motivo TEXT NOT NULL,
    descripcion TEXT,
    estado TEXT NOT NULL DEFAULT 'Pendiente',
    creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (aprendiz_id) REFERENCES aprendices(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS atenciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    solicitud_id INTEGER,
    aprendiz_id INTEGER NOT NULL,
    usuario_id INTEGER,
    fecha TEXT NOT NULL,
    tipo TEXT NOT NULL,
    modalidad TEXT,
    coordinacion TEXT,
    motivo TEXT NOT NULL,
    descripcion TEXT,
    observaciones TEXT NOT NULL DEFAULT '',
    estado TEXT NOT NULL DEFAULT 'Abierta',
    creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (solicitud_id) REFERENCES solicitudes_atencion(id) ON DELETE SET NULL,
    FOREIGN KEY (aprendiz_id) REFERENCES aprendices(id) ON DELETE CASCADE,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS seguimientos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    atencion_id INTEGER NOT NULL,
    fecha TEXT NOT NULL,
    descripcion TEXT NOT NULL,
    responsable_id INTEGER,
    estado TEXT NOT NULL DEFAULT 'Pendiente',
    creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (atencion_id) REFERENCES atenciones(id) ON DELETE CASCADE,
    FOREIGN KEY (responsable_id) REFERENCES usuarios(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS auditoria (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER,
    usuario_nombre TEXT,
    accion TEXT NOT NULL,
    entidad TEXT,
    entidad_id INTEGER,
    detalle TEXT,
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE SET NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_aprendices_usuario_id ON aprendices(usuario_id);
CREATE UNIQUE INDEX IF NOT EXISTS uq_usuarios_documento ON usuarios(documento);
CREATE UNIQUE INDEX IF NOT EXISTS idx_usuarios_pin ON usuarios(pin);
CREATE INDEX IF NOT EXISTS idx_aprendices_documento ON aprendices(documento);
CREATE INDEX IF NOT EXISTS idx_solicitudes_aprendiz ON solicitudes_atencion(aprendiz_id);
CREATE INDEX IF NOT EXISTS idx_atenciones_aprendiz ON atenciones(aprendiz_id);
CREATE INDEX IF NOT EXISTS idx_atenciones_usuario ON atenciones(usuario_id);
CREATE INDEX IF NOT EXISTS idx_atenciones_solicitud ON atenciones(solicitud_id);
CREATE INDEX IF NOT EXISTS idx_atenciones_coordinacion ON atenciones(coordinacion);
CREATE INDEX IF NOT EXISTS idx_seguimientos_atencion ON seguimientos(atencion_id);
CREATE INDEX IF NOT EXISTS idx_auditoria_fecha ON auditoria(fecha);

CREATE TRIGGER IF NOT EXISTS auditoria_no_update
BEFORE UPDATE ON auditoria
BEGIN
    SELECT RAISE(ABORT, 'Los registros de auditoría son inmutables');
END;

CREATE TRIGGER IF NOT EXISTS auditoria_no_delete
BEFORE DELETE ON auditoria
BEGIN
    SELECT RAISE(ABORT, 'Los registros de auditoría son inmutables');
END;