CREATE TABLE rol (
  id_rol INTEGER PRIMARY KEY,
  nombre TEXT NOT NULL UNIQUE          -- PROFESIONAL, COORDINADOR, ADMINISTRADOR
);

CREATE TABLE coordinacion (
  id_coordinacion INTEGER PRIMARY KEY,
  nombre TEXT NOT NULL UNIQUE
);

CREATE TABLE usuario (
  id_usuario INTEGER PRIMARY KEY,
  nombres TEXT NOT NULL,
  apellidos TEXT NOT NULL,
  activo INTEGER NOT NULL DEFAULT 1,
  id_rol INTEGER NOT NULL REFERENCES rol(id_rol),
  id_coordinacion INTEGER REFERENCES coordinacion(id_coordinacion)
);

CREATE TABLE aprendiz (
  id_aprendiz INTEGER PRIMARY KEY,
  tipo_documento TEXT NOT NULL,
  numero_documento TEXT NOT NULL UNIQUE,
  nombres TEXT NOT NULL,
  apellidos TEXT NOT NULL,
  ficha TEXT
);
CREATE INDEX idx_aprendiz_nombre ON aprendiz(apellidos, nombres);

CREATE TABLE atencion (
  id_atencion INTEGER PRIMARY KEY,
  fecha TEXT NOT NULL,                 -- ISO 8601 (YYYY-MM-DD)
  motivo_consulta TEXT NOT NULL,
  observaciones TEXT NOT NULL,
  creado_en TEXT NOT NULL DEFAULT (datetime('now')),
  id_aprendiz INTEGER NOT NULL REFERENCES aprendiz(id_aprendiz),
  id_profesional INTEGER NOT NULL REFERENCES usuario(id_usuario)
);
CREATE INDEX idx_atencion_aprendiz ON atencion(id_aprendiz, fecha);

CREATE TABLE seguimiento (
  id_seguimiento INTEGER PRIMARY KEY,
  fecha TEXT NOT NULL,
  observaciones TEXT NOT NULL,
  creado_en TEXT NOT NULL DEFAULT (datetime('now')),
  id_atencion INTEGER NOT NULL REFERENCES atencion(id_atencion),
  id_profesional INTEGER NOT NULL REFERENCES usuario(id_usuario)
);

CREATE TABLE auditoria (
  id_auditoria INTEGER PRIMARY KEY,
  accion TEXT NOT NULL,
  entidad TEXT NOT NULL,
  id_entidad INTEGER,
  detalle TEXT,
  fecha TEXT NOT NULL DEFAULT (datetime('now')),
  id_usuario INTEGER REFERENCES usuario(id_usuario)
);