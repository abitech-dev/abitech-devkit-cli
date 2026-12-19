# Arquitectura y orquestación

Para quien evalúa devkit o va a mantener la configuración de un equipo.
Explica de dónde sale cada regla, quién la escribe en disco y qué recorrido
hace un cambio hasta llegar a todos. Cada término tiene su definición en
[Conceptos](conceptos.md).

## Las piezas

| Pieza | Qué es | Dónde vive |
| --- | --- | --- |
| Repositorio de configuración | repositorio de git con sus reglas, la elección de cada proyecto (`devkit.toml`) y la huella de lo adoptado (`devkit.lock`) | en su servidor de git, o solo en su disco |
| Pack | paquete de Python con reglas ya escritas, en base, biblioteca y perfiles | PyPI; el pack `estandar` es `abitechdev-devkit-pack` |
| Motor | el comando `devkit` | PyPI, `abitechdev-devkit` |
| `machine.toml` | las rutas de esta máquina | `~/.config/devkit/`, fuera de todo repositorio |
| Destino | carpeta donde un agente lee | `~/.claude` y la carpeta de cada proyecto |

## De dónde sale cada regla y a dónde llega

<div class="dk-diagrama" markdown>
[![El repositorio de configuración, el pack y machine.toml entran al núcleo del motor, que reparte entre los adaptadores claude y agents-md; estos escriben en la carpeta global y en cada proyecto, y save devuelve lo editado al repositorio](../diagramas/capas.svg#only-light)![El repositorio de configuración, el pack y machine.toml entran al núcleo del motor, que reparte entre los adaptadores claude y agents-md; estos escriben en la carpeta global y en cada proyecto, y save devuelve lo editado al repositorio](../diagramas/capas-dark.svg#only-dark)](../diagramas/capas.svg)
</div>

El motor no trae reglas. Las lee de dos fuentes y decide archivo por
archivo cuál gana. Su repositorio va por encima de los packs. Si trae
`global/rules/core/03-git-commits.md`, esa copia reemplaza a la del pack y
las demás reglas del pack siguen llegando, con sus actualizaciones.

El núcleo decide qué le toca a cada destino y no sabe de agentes. Cada
adaptador conoce un solo agente y escribe donde ese agente lee. Lo que un
agente no sabe cargar aparece como aviso en el plan. El hook `commit-msg`
lo instala el núcleo en todo proyecto, porque git ve cada commit, sea cual
sea el agente que lo escribió.

`machine.toml` guarda las rutas de cada máquina, el repositorio principal y
los adicionales, y queda fuera de todo repositorio. Por eso el mismo
`devkit.toml` sirve en Windows, en WSL y en macOS.

### Tres niveles de contenido

| Nivel | Qué es | Dónde vive |
| --- | --- | --- |
| [Base](conceptos.md) | lo que vale en todo proyecto | `global/` |
| [Biblioteca](conceptos.md) | cada tecnología o práctica en su archivo, elegible | `library/` y `profiles/` |
| Elección | qué lleva cada proyecto | `devkit.toml` y `devkit.lock` |

Una regla de la base sin `paths` carga en toda sesión. Lo que varía de un
proyecto a otro va a la biblioteca, y cada proyecto elige con perfiles
(`extends`), `mas` y `menos`.

- La biblioteca se ordena por familias (`library/tech/backend/django.md`)
  y el proyecto recibe la regla plana (`.claude/rules/tech/django.md`).
  Dos reglas con el mismo nombre chocarían, y el motor lo rechaza.
- `devkit.lock` guarda la huella de cada pieza adoptada. Así `status`
  separa «la biblioteca es más nueva» de «se editó en el proyecto», y cada
  proyecto adopta la versión nueva cuando aplica.

## Qué hace `devkit apply`

1. Lee `machine.toml` y ubica el repositorio de configuración
   (`--central`, `DEVKIT_CENTRAL` o la clave `central`).
2. Carga `devkit.toml`, suma los repositorios adicionales y descubre packs
   y adaptadores por sus *entry points*.
3. Valida la configuración del objetivo. Con un perfil inexistente o un
   `requiere` sin cumplir se detiene y no escribe.
4. Calcula el plan. Ejecuta la misma función que escribe, sobre un disco
   simulado, y lista cada archivo que crearía, cambiaría o borraría.
5. Pide confirmación. Fuera de una terminal no escribe sin `--si`.
6. Escribe. Cada adaptador copia la base o las reglas elegidas. En un
   proyecto, además, anota la huella en `devkit.lock`, actualiza
   `CLAUDE.local.md` y las exclusiones de git e instala el hook
   `commit-msg`.

El plan y la escritura son el mismo código, de modo que lo anunciado y lo
escrito no pueden diferir.

| Código de salida | Significa |
| --- | --- |
| 0 | sin novedad, o se escribió lo confirmado |
| 1 | hay diferencias, o no se confirmó |
| 2 | error; no se escribió nada |

## El recorrido de un cambio en un equipo

<div class="dk-diagrama" markdown>
[![Quien edita una regla la ve en devkit status y la propone con devkit save --pr; el repositorio de configuración recibe la rama, la integración continua la revisa y se fusiona; el resto del equipo recibe el aviso y aplica](../diagramas/recorrido.svg#only-light)![Quien edita una regla la ve en devkit status y la propone con devkit save --pr; el repositorio de configuración recibe la rama, la integración continua la revisa y se fusiona; el resto del equipo recibe el aviso y aplica](../diagramas/recorrido-dark.svg#only-dark)](../diagramas/recorrido.svg)
</div>

Una regla se corrige donde se nota el problema, que es dentro de un
proyecto. `devkit save --pr` la lleva al repositorio en una rama aparte y
abre el PR con `gh`, si está instalado. Hasta que alguien lo aprueba, la
regla solo cambia en la máquina de quien la editó.

El resto del equipo la recibe con `git pull` y `devkit apply`; devkit no
trae cambios por su cuenta. El aviso al abrir sesión lo da un hook del
pack. Una versión nueva del motor o del pack sigue el mismo camino desde
el PR que abre Dependabot.

Una persona sola usa el mismo recorrido sin los pasos de la rama, la
integración continua y la revisión. Edita, ejecuta `devkit save` y hace el
commit.

!!! note "Reglas de un pack"
    Si la regla editada viene de un pack instalado, `save` se detiene sin
    escribir, porque la próxima versión del pack la pisaría. Para cambiarla,
    copie el archivo con la misma ruta a `global/` o `library/` de su
    repositorio.

## Quién aporta qué

| Lo que obtiene | Claude Code | Pack | Motor |
| --- | --- | --- | --- |
| Una regla carga solo al tocar un archivo que coincide | sí, con `paths` | escribe las reglas con `paths` | no |
| La regla cambia la respuesta del agente | no | sí, es el texto de la regla | no |
| Las mismas reglas en todos los proyectos sin copiar a mano | no | no | sí, `apply` |
| Ver qué copia cambió y guardarla | no | aviso al abrir sesión | sí, `status` y `save` |
| Solo las reglas del stack de cada proyecto | no | perfiles | sí, `detect`, `extends`, `mas` y `menos` |
| Tope de contexto y regla que nunca carga | no | no | sí, `check` por proyecto |
| Casos de comportamiento de las reglas | no | el probador | `test` lo corre |
| La misma fuente para otros agentes | no | no | sí, `agents-md`, sin medir |

## Qué recibe cada agente

| Qué recibe | Claude Code (`claude`) | `AGENTS.md` (`agents-md`) |
| --- | --- | --- |
| Reglas | por ruta de archivo, con `paths` | un índice que el agente lee a demanda |
| Skills | sí | sí, en `.agents/` |
| Hooks y subagentes | sí | no |
| Escribe en | `~/.claude/`, `CLAUDE.md` y `.claude/` | `AGENTS.md` y `.agents/`; global en `~/.codex/AGENTS.md` y `~/.agents/` |

Las cifras de [Resultados medidos](resultados.md) se tomaron solo en
Claude Code. Las capacidades de cada adaptador están en
[Contratos](../referencia/contratos.md).

## Por qué copia en lugar de enlazar

Un agente de IA solo carga lo que está en su carpeta. Claude Code lee
reglas de `~/.claude/rules/` y de `.claude/rules/` del proyecto, y su
frontmatter solo admite `paths`.

| Alternativa | Por qué no basta | Fuente |
| --- | --- | --- |
| Reglas de usuario en `~/.claude/rules` con `paths` | sirven a una persona con un solo stack; no separan dos proyectos que comparten extensión, no se reparten a un equipo y no tienen versiones | [Memoria de Claude Code](https://code.claude.com/docs/en/memory) |
| Enlaces simbólicos a la biblioteca | piden aprobación por proyecto y la regla enlazada solo carga si no tiene `paths` | [Memoria de Claude Code](https://code.claude.com/docs/en/memory) |
| Plugins de Claude Code | llevan skills, hooks y subagentes, pero no reglas con `paths` | [Plugins](https://code.claude.com/docs/en/plugins) |
| `@import` desde `CLAUDE.md` | fuera del proyecto pide aprobación y carga en toda sesión | [Memoria de Claude Code](https://code.claude.com/docs/en/memory) |

Por eso la fuente vive en un repositorio y cada destino recibe una copia.
Copiar exige el camino de vuelta, que es `status` para ver lo editado en el
destino y `save` para guardarlo.

Si trabaja solo, con un único stack y en una sola máquina, las reglas de
usuario de Claude Code pueden bastarle. devkit empieza a rendir con el
segundo proyecto de otro stack, la segunda máquina o la segunda persona.

## Con qué está hecho

| Capa | Tecnología | Por qué |
| --- | --- | --- |
| Motor | Python 3.11 o superior, solo biblioteca estándar | ninguna dependencia que auditar (`dependencies = []`) |
| Extensión | *entry points* `devkit.packs` y `devkit.adaptadores`, leídos con `importlib.metadata` | un pack o un adaptador se instala como paquete, sin tocar el motor |
| Configuración | TOML (`devkit.toml`, `machine.toml`, `devkit.lock`) validado contra esquemas JSON Schema propios | se lee y se revisa en un PR |
| Git | hook `commit-msg`, `.git/info/exclude`, `git worktree` y `gh` para `save --pr` | la norma se cumple en git, sea cual sea el agente |
| Agentes | Claude Code (`~/.claude`, `.claude/`, reglas con `paths`) y el formato `AGENTS.md` con `.agents/` | un adaptador por formato |
| Distribución | uv y PyPI; atestación PEP 740, procedencia SLSA y SBOM CycloneDX por versión | lo instalado se comprueba contra el repositorio, según [Verificar una versión](../guias/verificar-una-version.md) |
| Pruebas | `unittest` en Python 3.11 a 3.14 sobre Linux, Windows y macOS | sin dependencias de desarrollo en el motor |

## Límites conocidos

- La carpeta global de la máquina suma la base de cada repositorio de
  configuración anotado. Ante el mismo archivo, gana el principal.
- `test` necesita un probador en la base, como el del pack `estandar`, y
  `claude` en el PATH. Con solo el motor sale con 2 y dice qué falta;
  `check` no lo necesita.
- Con `AGENTS.md` las reglas llegan como índice. El agente decide si las
  abre.
