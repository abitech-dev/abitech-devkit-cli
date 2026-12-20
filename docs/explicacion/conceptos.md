# Conceptos

Para quien empieza con devkit y quiere entender las palabras de las guías.
Al terminar, sabrá qué es cada pieza y dónde vive.

devkit guarda las reglas de sus agentes en un repositorio de git y copia a
cada destino lo que le toca. El sitio, la ayuda del comando y sus mensajes
usan estas palabras siempre con el mismo sentido. Al pasar el cursor sobre
un término subrayado, el sitio muestra su definición.

## ¿Qué recibe el agente?

| Término | Qué es | Ejemplo |
| --- | --- | --- |
| Regla | archivo Markdown con una convención que el agente sigue | `rules/tech/python.md` |
| Skill | carpeta con un procedimiento que el agente abre cuando la tarea lo pide | `skills/committing-changes/` |
| Hook | script que el agente o git ejecutan ante un evento | `hooks/check_commit_message.py` |

## ¿Dónde viven las reglas?

| Término | Qué es | Ejemplo |
| --- | --- | --- |
| Repositorio de configuración | repositorio de git con las reglas de una persona o un equipo y la lista de sus proyectos; no contiene código | `acme-devkit-config/` |
| Organización | dueña de un repositorio de configuración, sea una persona, un equipo o una empresa | `acme`, el nombre de la carpeta sin `-devkit-config` |
| Organización principal y adicional | la primera organización que anota una máquina es la principal; las que se suman después son adicionales | `acme` principal y `cliente` adicional |
| Pack | paquete de Python con reglas ya escritas; el repositorio de configuración puede reemplazar cualquiera de sus archivos | `abitechdev-devkit-pack`, registrado como `estandar` |
| Capa | cada fuente de archivos de una organización, primero su repositorio de configuración y luego sus packs | `global/` del repositorio pisa al del pack |
| Base | reglas, skills y hooks que valen en todo proyecto de la máquina | `global/`, que llega a `~/.claude` y a cada proyecto compartido |
| Biblioteca | reglas y skills por tecnología o práctica, de las que cada proyecto elige | `library/tech/backend/django.md` |
| Familia | carpeta de la biblioteca que agrupa tecnologías afines; el proyecto recibe la regla sin ella | `library/tech/backend/` |
| Perfil | lista con nombre de piezas de la biblioteca para un stack | `python-cli` |
| `extends` | clave de un proyecto en `devkit.toml` que nombra su perfil | `extends = ["python-cli"]` |
| `mas` y `menos` | claves de un proyecto que suman o quitan piezas de la biblioteca a su perfil | `mas = ["http-client"]` y `menos = ["python-testing"]` |
| Proyecto | repositorio de código declarado en `devkit.toml` | `[proyectos.mi-app]` |
| Muestras | archivos del proyecto con los que `check` mide el costo de contexto | `muestras = ["src/PaymentManager.php"]` |

## ¿A dónde llegan?

| Término | Qué es | Ejemplo |
| --- | --- | --- |
| Destino | carpeta donde un agente lee sus instrucciones; hay una global y una por proyecto | `~/.claude` y `mi-app/.claude/` |
| Espejo | otra carpeta global que recibe la misma base | la carpeta `.claude` de WSL |
| Modo | `privado` deja las reglas fuera del git del proyecto y `compartido` las versiona | `modo = "privado"` |
| Objetivo | a qué destino apunta un verbo | `global`, `mi-app`, `.` o `todo` |

## ¿Qué hace el trabajo?

| Término | Qué es | Ejemplo |
| --- | --- | --- |
| Motor | el comando `devkit`, que no trae reglas propias | `abitechdev-devkit` en PyPI |
| Adaptador | la parte del motor que escribe la configuración de un agente en su formato | `claude` y `agents-md` |
| Huella | el hash de cada pieza que adoptó un proyecto, guardado en `devkit.lock` | separa «la biblioteca cambió» de «se editó en el proyecto» |
| Probador | script de la base que corre los casos de comportamiento de las reglas para `devkit test` | `check_rule_behavior.py` del pack `estandar` |

## ¿Cómo se usa?

- Los verbos de cada día, `status`, `plan`, `apply` y `save`, están en
  [Trabajar a diario](../guias/trabajar-a-diario.md).
- Una persona usa un repositorio propio y un equipo comparte el suyo.
  [Empezar](../tutoriales/index.md) lleva a la guía de cada caso.
- Quien trabaja para varias organizaciones sigue
  [Varias organizaciones](../guias/varias-organizaciones.md).

## Siguiente paso

- [Cómo funciona](arquitectura.md), con el recorrido de una regla.
- [Empezar](../tutoriales/index.md), para instalarlo.
