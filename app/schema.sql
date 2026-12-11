CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    usuario TEXT NOT NULL UNIQUE,
    pin TEXT NOT NULL UNIQUE,
    rol TEXT NOT NULL DEFAULT 'psicologo',
    coordinacion TEXT,
    activo INTEGER NOT NULL DEFAULT 1,
    creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS aprendices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    documento TEXT NOT NULL UNIQUE,
    nombre TEXT NOT NULL,
    apellido TEXT NOT NULL,
    correo TEXT,
    telefono TEXT,
    programa TEXT,
    ficha TEXT,
    estado TEXT NOT NULL DEFAULT 'Activo',
    observaciones TEXT,
    creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS atenciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    aprendiz_id INTEGER NOT NULL,
    usuario_id INTEGER,
    fecha TEXT NOT NULL,
    tipo TEXT NOT NULL,
    modalidad TEXT,
    coordinacion TEXT,
    motivo TEXT NOT NULL,
    descripcion TEXT,
    estado TEXT NOT NULL DEFAULT 'Abierta',
    creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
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
    accion TEXT NOT NULL,
    entidad TEXT,
    entidad_id INTEGER,
    detalle TEXT,
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_aprendices_documento ON aprendices(documento);
CREATE INDEX IF NOT EXISTS idx_atenciones_aprendiz ON atenciones(aprendiz_id);
CREATE INDEX IF NOT EXISTS idx_atenciones_usuario ON atenciones(usuario_id);
CREATE INDEX IF NOT EXISTS idx_atenciones_coordinacion ON atenciones(coordinacion);
CREATE INDEX IF NOT EXISTS idx_seguimientos_atencion ON seguimientos(atencion_id);