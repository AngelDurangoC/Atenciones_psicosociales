# Sistema de Consolidado y Seguimiento de Atenciones Psicosociales

Aplicación web (Python · Flask · SQLite) para registrar, consultar y dar seguimiento a las atenciones psicosociales de los aprendices del SENA, con acceso diferenciado por rol mediante PIN.

Proyecto desarrollado como solución al **Reto C**.

> **Versión de prueba.** Los PIN incluidos son de demostración. Antes de usar datos reales deben cambiarse y aplicarse las recomendaciones de la sección de seguridad.

---

## Estructura del proyecto

```
reto_c/
├── run.py                 # punto de entrada
├── requirements.txt       # Flask, pytest
├── docs/diagramas/        # casos de uso, MER y flujo (PNG + fuente Mermaid .mmd)
├── instance/
│   └── consolidado.db     # base SQLite con datos de demostración
├── app/
│   ├── __init__.py        # create_app(), login por PIN, registro de blueprints
│   ├── config.py          # ruta de la base de datos y SECRET_KEY
│   ├── db.py              # conexión, init_db (schema.sql) y seed_db (seed.sql)
│   ├── schema.sql         # DDL del modelo relacional
│   ├── seed.sql           # usuarios de prueba y datos demostrativos
│   ├── auth.py            # control de acceso por rol, bloqueo de PIN, inactividad
│   ├── auditoria.py       # registrar_accion()
│   ├── models/            # consultas SQL por entidad
│   ├── services/          # historial consolidado del aprendiz
│   ├── routes/            # blueprints por caso de uso
│   ├── templates/         # vistas Jinja2 (layout con menú por rol)
│   └── static/            # CSS y JavaScript
└── tests/                 # pruebas de aceptación PA-01 a PA-06 y pruebas del PIN
```

## Roles y PIN de prueba

No hay usuario ni contraseña: cada persona ingresa con su PIN (4 a 6 dígitos). El PIN identifica al usuario y su rol determina el menú y las rutas permitidas.

| Rol | PIN de prueba | Qué puede hacer |
|---|:-:|---|
| Aprendiz | `333333` | Solicitar atención y consultar sus solicitudes e historial. |
| Profesional | `222222` | Buscar aprendices, registrar atenciones y seguimientos, consultar antecedentes. |
| Coordinador | `111111` | Consultar estadísticas con filtros. |
| Administrador | `000000` | Gestionar perfiles, roles y PIN; consultar la auditoría. |

## Instalación y ejecución

**1. Crear el entorno virtual e instalar dependencias**

Windows (PowerShell):

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Linux / macOS:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**2. Ejecutar la aplicación**

```bash
python run.py
```

Abre `http://127.0.0.1:5000` en el navegador e ingresa con uno de los PIN de la tabla.

**Base de datos.** Al iniciar, la aplicación crea las tablas desde `app/schema.sql` y carga los datos de `app/seed.sql` si faltan. El archivo `instance/consolidado.db` ya incluye datos de demostración. Para reiniciar la base desde cero, elimina el archivo y vuelve a ejecutar la aplicación.

## Pruebas de aceptación

```bash
python -m pytest -v
```

| ID | Escenario | Archivo |
|---|---|---|
| PA-01 | Registrar atención válida | `tests/test_atenciones.py` |
| PA-02 | Buscar aprendiz existente | `tests/test_aprendices.py` |
| PA-03 | Registrar seguimiento | `tests/test_seguimientos.py` |
| PA-04 | Consultar atenciones por profesional | `tests/test_estadisticas.py` |
| PA-05 | Usuario sin permisos intenta acceder | `tests/test_permisos.py` |
| PA-06 | Consultar antecedentes completos | `tests/test_aprendices.py` |

Las pruebas usan una base temporal y no modifican `instance/consolidado.db`.

## Control de acceso

- **PIN por usuario:** cada usuario tiene un PIN único, y su rol se valida en el servidor en cada ruta, no solo en el menú.
- **Bloqueo:** tras 3 PIN incorrectos seguidos, el ingreso se bloquea 5 minutos. Cada intento fallido queda en la auditoría.
- **Inactividad:** la sesión caduca tras 1 hora sin actividad, para todos los roles.
- **Auditoría:** los ingresos, cierres de sesión, solicitudes, atenciones, seguimientos y cambios de usuarios quedan registrados. La tabla de auditoría no admite modificaciones ni borrados.

## Seguridad y limitaciones

Este es un sistema sin login completo. Por eso debe tenerse en cuenta:

- **Los PIN se guardan en texto plano** en la base de datos. Para uso real deben guardarse como hash (por ejemplo, con `werkzeug.security`).
- **El bloqueo de intentos vive en memoria** y solo protege una instancia del servidor. Si el servidor se reinicia, el contador se reinicia.
- **Quien conoce un PIN accede como ese usuario**, sin una identidad verificada adicional.
- **Cambia la `SECRET_KEY`** con la variable de entorno `SECRET_KEY` antes de cualquier despliegue.
- No publiques `instance/consolidado.db` con datos reales ni credenciales en repositorios públicos.
- Usa datos ficticios o anonimizados durante las pruebas y demostraciones.

## Tecnologías

| Tecnología | Uso |
|---|---|
| Python 3 | Lenguaje principal |
| Flask 3.1 | Aplicación web y rutas |
| SQLite | Base de datos relacional en archivo local |
| Jinja2, HTML y CSS | Vistas y diseño |
| JavaScript | Interacciones en el cliente |
| pytest | Pruebas de aceptación |

## Autoría

Proyecto académico desarrollado en el marco de formación del **SENA**.
