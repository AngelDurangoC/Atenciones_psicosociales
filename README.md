# Sistema de Consolidado y Seguimiento de Atenciones Psicosociales

[![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Web%20Framework-black?logo=flask)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Estado](https://img.shields.io/badge/Estado-En%20desarrollo-orange)]()

Aplicación web desarrollada con **Python, Flask y SQLite**, orientada a centralizar el registro, consulta y seguimiento de las atenciones psicosociales realizadas a los aprendices.

El proyecto busca reemplazar el manejo manual de información mediante hojas de cálculo por una plataforma que facilite la organización de los casos, la consulta de antecedentes y la trazabilidad de las intervenciones.

---

## Tabla de contenido

- [Descripción](#descripción)
- [Objetivos](#objetivos)
- [Funcionalidades](#funcionalidades)
- [Roles de usuario](#roles-de-usuario)
- [Tecnologías](#tecnologías)
- [Requisitos previos](#requisitos-previos)
- [Instalación y ejecución](#instalación-y-ejecución)
- [Base de datos](#base-de-datos)
- [Seguridad y confidencialidad](#seguridad-y-confidencialidad)
- [Pruebas de aceptación](#pruebas-de-aceptación)
- [Alcance y consideraciones](#alcance-y-consideraciones)
- [Autoría](#autoría)

## Descripción

La Dimensión Psicosocial requiere una herramienta que permita administrar de manera organizada la información relacionada con las atenciones brindadas a los aprendices.

Actualmente, el uso de archivos y hojas de cálculo independientes puede dificultar la consulta de antecedentes, el seguimiento de los casos y la generación de información consolidada.

Esta aplicación propone centralizar dichos procesos en un sistema web con acceso por roles, persistencia de información mediante SQLite y lógica de aplicación desarrollada con Flask.

## Objetivos

### Objetivo general

Desarrollar una aplicación web para gestionar y hacer seguimiento a las atenciones psicosociales, mejorando la organización, consulta y trazabilidad de la información institucional.

### Objetivos específicos

- Centralizar el registro de las atenciones realizadas.
- Facilitar la consulta de aprendices y sus antecedentes.
- Mantener un historial cronológico de seguimientos.
- Identificar al profesional responsable de cada intervención.
- Proporcionar información consolidada para apoyar la gestión y toma de decisiones.
- Diferenciar el acceso a la información según el rol del usuario.

## Funcionalidades

El alcance funcional definido para el proyecto contempla los siguientes módulos:

### Registro de atenciones

- Registrar el aprendiz atendido.
- Almacenar la fecha de atención.
- Registrar el motivo de consulta.
- Guardar las observaciones correspondientes.
- Identificar al profesional responsable.

### Consulta de aprendices e historial

- Buscar aprendices por número de documento.
- Buscar aprendices por nombre.
- Consultar el historial de atenciones y antecedentes disponibles.

### Seguimiento de casos

- Registrar sesiones o seguimientos posteriores.
- Asociar cada seguimiento con su atención inicial.
- Conservar el orden cronológico de las intervenciones.
- Mantener la identificación del profesional responsable.

### Estadísticas y consolidado

- Consultar atenciones por profesional.
- Consultar atenciones por coordinación.
- Consultar información por periodo.

### Administración de usuarios y permisos

- Manejar perfiles diferenciados.
- Restringir el acceso de acuerdo con los permisos asignados.
- Contemplar registros de auditoría para apoyar la trazabilidad institucional.

> **Nota:** esta sección describe el alcance funcional del proyecto. La disponibilidad de cada característica depende de su implementación en la versión instalada.

## Roles de usuario

El sistema contempla cuatro perfiles de acceso:

| Rol | Propósito general |
|---|---|
| **Administrador** | Administrar usuarios, perfiles y permisos del sistema. |
| **Coordinador** | Consultar información consolidada e indicadores de gestión según sus permisos. |
| **Profesional** | Registrar atenciones, consultar antecedentes y documentar seguimientos. |
| **Aprendiz** | Acceder a las opciones habilitadas para su perfil. |

Los permisos específicos de cada rol deben definirse y aplicarse desde la lógica de autorización de la aplicación. La tabla anterior describe el propósito general de cada perfil, no sustituye la matriz detallada de permisos.

## Tecnologías

| Tecnología | Uso |
|---|---|
| **Python** | Lenguaje principal del proyecto. |
| **Flask** | Framework para desarrollar la aplicación web y gestionar sus rutas. |
| **SQLite** | Base de datos relacional para almacenar la información. |
| **HTML y CSS** | Estructura y presentación de las interfaces web. |
| **JavaScript** | Interacciones del lado del cliente, cuando se requieran. |

## Requisitos previos

Antes de ejecutar el proyecto, asegúrate de tener instalado:

- Python 3.
- pip, administrador de paquetes de Python.
- Un navegador web actualizado.
- Git (opcional, para clonar y gestionar el repositorio).

## Instalación y ejecución

Los siguientes pasos describen un flujo habitual para una aplicación Flask. Ajusta el nombre del archivo de entrada o el comando de ejecución si tu proyecto utiliza una configuración diferente.

### 1. Clonar el repositorio

```bash
git clone URL_DEL_REPOSITORIO
cd NOMBRE_DEL_PROYECTO
```

Si ya tienes el proyecto descargado, abre una terminal en la carpeta raíz.

### 2. Crear un entorno virtual

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar las dependencias

Si el proyecto incluye `requirements.txt`:

```bash
pip install -r requirements.txt
```

Si todavía no existe ese archivo, instala Flask en el entorno virtual:

```bash
pip install Flask
```

Para registrar las dependencias instaladas en el entorno:

```bash
pip freeze > requirements.txt
```

### 4. Configurar la aplicación

Verifica cuál es el archivo que inicia Flask y si el proyecto requiere variables de entorno o configuración adicional.

Si el punto de entrada es `app.py`, puedes iniciar el servidor en modo desarrollo con:

```bash
flask --app app run --debug
```

También puedes utilizar el comando definido por el propio proyecto, si cuenta con un mecanismo de arranque diferente.

### 5. Abrir la aplicación

Cuando Flask indique que el servidor está activo, abre en el navegador la dirección local que aparece en la terminal. Habitualmente es:

```text
http://127.0.0.1:5000
```

Para detener el servidor, vuelve a la terminal y presiona `Ctrl + C`.

## Base de datos

El proyecto utiliza **SQLite**, un motor de base de datos relacional ligero que almacena la información en un archivo local.

Su uso permite mantener los datos de la aplicación sin necesidad de configurar un servidor de base de datos independiente.

La estructura concreta de las tablas, las relaciones y el mecanismo de creación de la base de datos dependen de la implementación del proyecto.

**Recomendaciones:**

- Mantener copias de seguridad periódicas del archivo de base de datos.
- Evitar subir bases de datos con información real o confidencial al repositorio.
- No eliminar ni modificar manualmente la base de datos mientras la aplicación esté en uso.
- Proteger el acceso al archivo y al equipo donde se almacena.

## Seguridad y confidencialidad

Debido a que el sistema administra información relacionada con atenciones psicosociales, la confidencialidad debe ser una prioridad.

Se recomienda:

- Aplicar autenticación para identificar a los usuarios.
- Validar los permisos en el servidor, no solamente ocultar opciones en la interfaz.
- Proteger las contraseñas mediante mecanismos seguros de hash.
- Validar y sanitizar los datos recibidos.
- Limitar el acceso a historias y antecedentes según el rol autorizado.
- Mantener trazabilidad de las operaciones relevantes.
- No publicar credenciales, claves secretas ni información personal en el repositorio.
- Utilizar datos ficticios o anonimizados durante las pruebas y demostraciones.

## Pruebas de aceptación

Los escenarios de aceptación definidos para el proyecto incluyen:

| ID | Escenario | Resultado esperado |
|---|---|---|
| PA-01 | Registrar una atención válida | La atención queda almacenada. |
| PA-02 | Buscar un aprendiz existente | Se muestra su historial. |
| PA-03 | Registrar un seguimiento | Se actualiza la historia del caso. |
| PA-04 | Consultar atenciones por profesional | Se obtiene el resultado correspondiente. |
| PA-05 | Intentar acceder sin permisos | El sistema deniega el acceso. |
| PA-06 | Consultar antecedentes completos | Se presenta la información consolidada disponible. |

## Alcance y consideraciones

Este proyecto se desarrolla como solución al **Reto C: Sistema de Consolidado y Seguimiento de Atenciones Psicosociales**.

El documento de requerimientos también establece criterios relacionados con la confidencialidad, los perfiles de usuario, la consulta de antecedentes, los seguimientos y los indicadores de gestión.

La implementación debe validarse frente a esos criterios antes de considerar cada funcionalidad como terminada. Este README documenta el propósito y el alcance del sistema; no constituye por sí solo evidencia de que todas las pruebas hayan sido superadas.

## Autoría

Proyecto académico desarrollado en el marco de formación del **SENA**.

**Nombre del proyecto:** Sistema de Consolidado y Seguimiento de Atenciones Psicosociales  
**Tecnologías principales:** Python · Flask · SQLite

---

<p align="center">
  <strong>Sistema de Consolidado y Seguimiento de Atenciones Psicosociales</strong><br>
  <sub>Organización, seguimiento y trazabilidad de la atención psicosocial.</sub>
</p>
