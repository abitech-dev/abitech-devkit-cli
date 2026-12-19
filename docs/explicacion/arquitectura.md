# Arquitectura

Por qué `devkit` copia en lugar de enlazar, y cómo se reparten el trabajo
el núcleo, los packs y los adaptadores.

## Términos

| Término | Qué es |
| --- | --- |
| Repositorio de configuración | el repositorio git con `devkit.toml` que guarda la base, la biblioteca, los perfiles y los proyectos; lo crea `init` |
| Organización | quien es dueño de un repositorio de configuración: una persona, un equipo o una empresa |
| Principal | el primer repositorio de configuración que anota `join` en la máquina, en la clave `central` de `machine.toml`; los demás se suman en `[organizaciones]` |
| Pack | un paquete de Python con contenido de la misma forma que un repositorio de configuración, que este activa por nombre |
| Destino | la carpeta donde un agente carga lo suyo: la global, como `~/.claude`, o la de cada proyecto |

![devkit copia del repositorio de configuración a la carpeta global de cada agente y a cada proyecto, y trae de vuelta lo editado allí](../diagramas/flujo.svg#only-light)
![devkit copia del repositorio de configuración a la carpeta global de cada agente y a cada proyecto, y trae de vuelta lo editado allí](../diagramas/flujo-dark.svg#only-dark)

## Por qué copia

Un agente de IA solo carga lo que está en su carpeta. Claude Code, por
ejemplo, lee reglas de `~/.claude/rules/` y de `.claude/rules/` del
proyecto, y su frontmatter solo admite `paths`.

| Alternativa | Por qué no basta |
| --- | --- |
| Enlaces simbólicos a la biblioteca | piden aprobación por proyecto y la regla enlazada no carga igual por ruta |
| Plugins por tecnología | un plugin lleva skills, hooks y subagentes, pero no reglas con `paths` |
| `@import` desde `CLAUDE.md` | fuera del proyecto pide aprobación y carga en toda sesión |

Por eso la fuente vive en un repositorio y cada destino recibe una copia.
Copiar exige el camino de vuelta: `status` distingue lo editado en el
destino de lo que cambió en el repositorio, y `pull` lo guarda.

## Tres niveles de contenido

| Nivel | Qué es | Dónde vive |
| --- | --- | --- |
| Base | lo que vale en todo proyecto | `global/` |
| Biblioteca | cada tecnología o práctica en su archivo, elegible | `library/` y `profiles/` |
| Elección | qué lleva cada proyecto | `devkit.toml` y `devkit.lock` |

Una regla global carga en todo proyecto, use o no esa tecnología. Lo que
varía de un proyecto a otro va a la biblioteca, y cada proyecto elige con
perfiles (`extends`), `mas` y `menos`.

- La biblioteca se ordena por familias (`library/tech/backend/django.md`)
  y el proyecto recibe la regla plana (`.claude/rules/tech/django.md`).
  Dos reglas con el mismo nombre chocarían, y el motor lo rechaza.
- `devkit.lock` guarda la huella de cada pieza adoptada. Así `status`
  separa «la biblioteca es más nueva» de «se editó en el proyecto», y cada
  proyecto adopta la versión nueva cuando aplica.

## Capas: repositorio de configuración y packs

El contenido puede venir de packs, paquetes de Python que registran una
carpeta con la misma forma que un repositorio de configuración. El
repositorio va por encima: una organización suma piezas privadas o
reemplaza las del pack sin tocarlo. Las piezas que no nombran clientes se
publican en un pack; lo privado se queda en el repositorio.

Una máquina usa uno o varios repositorios de configuración:

| Caso | Repositorios en la máquina |
| --- | --- |
| Solo personal | el suyo, como principal |
| Una organización | el de la organización, como principal |
| Personal y organizaciones | el personal como principal, y el de cada organización sumado con `join` |

Cada proyecto se resuelve con el repositorio que lo declara y sus packs,
como en su CI. La carpeta global de la máquina suma la base de todos:
primero la del principal y luego la de cada organización.

## Núcleo y adaptadores

Cada agente lee sus instrucciones en un sitio y un formato propios.
Escribirlas una vez por agente las haría divergir, así que el motor se
parte en dos.

| Pieza | Qué hace | Sabe de agentes |
| --- | --- | --- |
| Núcleo (`config`, `biblioteca`, `modelo`, `fs`, `git`) | resuelve qué lleva cada destino, con claves neutras | no |
| Adaptador (`claude`, `agents-md`, o uno externo) | lo escribe donde y como su agente lo carga | solo del suyo |

- Cada adaptador declara sus capacidades. Lo que un agente no sabe cargar
  se avisa en el plan en lugar de omitirse en silencio.
- `plan` ejecuta el mismo `apply` sobre un disco simulado, de modo que
  lo anunciado y lo escrito no pueden diferir.
- Un manifiesto registra lo que generó cada adaptador. Apagar un agente
  retira solo eso y deja intacto lo que escribió el equipo.
- El adaptador `claude` trae el validador de `check`, con los límites de
  Claude Code. Un pack no lo reemplaza; solo le suma su revisión propia.

## Lo que no depende de un agente

La norma de commits la revisa el hook `commit-msg` de git que instala
`apply` con el `verificador_de_commits` de `[global]`. Un hook de agente
avisa solo a ese agente; git ve todo commit, sea quien sea el autor.

## Qué cambia entre máquinas

Las rutas de una máquina, el repositorio principal, los proyectos clonados
y los espejos, van en `machine.toml`, fuera de todo repositorio. Así el mismo
`devkit.toml` sirve en Windows, en WSL y en macOS.
