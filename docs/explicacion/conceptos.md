# Conceptos

`devkit` usa estas palabras con un sentido fijo. Esta página las define una
vez, y el resto del sitio, la ayuda del comando y sus mensajes las usan
siempre igual.

## Términos

| Término | Qué es | Ejemplo |
| --- | --- | --- |
| Regla | archivo Markdown con una convención que el agente sigue | `rules/tech/python.md` |
| Skill | carpeta con un procedimiento que el agente abre cuando la tarea lo pide | `skills/committing-changes/` |
| Hook | script que el agente o git ejecutan ante un evento | `hooks/check_commit_message.py` |
| Repositorio de configuración | repositorio de git con las reglas de una persona o de un equipo y la lista de sus proyectos; no contiene código de los proyectos | `acme-devkit-config/` |
| Principal y adicional | el primer repositorio de configuración que anota una máquina es el principal, y los que `devkit join` suma después son adicionales | la clave `central` y la tabla `[organizaciones]` de `machine.toml` |
| Organización | quien es dueño de un repositorio de configuración, que puede ser una persona, un equipo o una empresa | `acme`, el nombre de la carpeta sin `-devkit-config` |
| Pack | paquete de Python con reglas ya escritas; el repositorio de configuración va por encima y puede reemplazar cualquiera de sus archivos | `abitechdev-devkit-pack`, registrado como `estandar` |
| Base | lo que vale en todo proyecto de la máquina | `global/`, que llega a `~/.claude` |
| Biblioteca | reglas por tecnología o práctica, de las que cada proyecto elige | `library/tech/backend/django.md` |
| Perfil | lista con nombre de piezas de la biblioteca para un stack | `extends = ["python-cli"]`, ajustado con `mas` y `menos` |
| Proyecto | repositorio de código declarado en `devkit.toml` | `[proyectos.mi-app]` |
| Destino | carpeta donde un agente lee sus instrucciones; hay una global y una por proyecto | `~/.claude` y `mi-app/.claude/` |
| Modo | `privado` deja las reglas fuera del git del proyecto y `compartido` las versiona | `modo = "privado"` |
| Motor | el comando `devkit`, que no trae reglas propias | `abitechdev-devkit` en PyPI |
| Adaptador | la parte del motor que escribe para un agente, en su formato | `claude` y `agents-md` |
| Huella | el hash de cada pieza que adoptó un proyecto, guardado en `devkit.lock` | separa «la biblioteca cambió» de «se editó en el proyecto» |

`central` queda solo como nombre de la clave de `machine.toml` y de la
opción `--central`. En el texto se dice «repositorio de configuración».

## Los cuatro verbos del día a día

| Verbo | Sentido | Qué hace |
| --- | --- | --- |
| `status` | ninguno | dice qué archivo difiere entre el repositorio y cada destino |
| `plan` | ida | dice qué escribiría `apply`, sin escribir |
| `apply` | ida | copia del repositorio de configuración a cada destino |
| `save` | vuelta | guarda en el repositorio lo que se editó en un destino |

## Tres formas de usarlo

| Caso | Repositorios de configuración | Dónde vive el repositorio |
| --- | --- | --- |
| Una persona con sus proyectos | uno propio, como principal | una carpeta con git en su máquina, con remoto o sin él |
| Un equipo | el del equipo, como principal en cada máquina | el servidor de git del equipo, con revisión por PR |
| Una persona que trabaja para un empleador y en proyectos propios | el del empleador como principal y el propio como adicional | cada uno donde lo guarde su dueño |

En el tercer caso, cada proyecto recibe solo lo de su organización, y
`~/.claude` reúne la base de las dos. La guía
[Sumarse a un equipo y trabajar a diario](../guias/sumarse-a-un-equipo.md#varias-organizaciones)
explica qué se comparte entre ellas y qué no.
