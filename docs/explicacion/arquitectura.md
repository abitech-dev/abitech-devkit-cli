# Cómo funciona

Para quien mantiene la configuración de un equipo o evalúa devkit. Al
terminar, sabrá cómo una regla llega del repositorio a cada proyecto y
cómo vuelve un cambio.

## ¿Qué piezas hay?

| Pieza | Qué es | Dónde vive |
| --- | --- | --- |
| Repositorio de configuración | repositorio de git con sus reglas, la elección de cada proyecto (`devkit.toml`) y la huella de lo adoptado (`devkit.lock`) | en su servidor de git, o solo en su disco |
| Pack | paquete de Python con reglas ya escritas, en base, biblioteca y perfiles | PyPI; el pack `estandar` es `abitechdev-devkit-pack` |
| Motor | el comando `devkit` | PyPI, `abitechdev-devkit` |
| `machine.toml` | las rutas de esta máquina | `~/.config/devkit/`, fuera de todo repositorio |
| Destino | carpeta donde un agente lee | `~/.claude` y la carpeta de cada proyecto |

## ¿De dónde sale cada regla?

<div class="dk-diagrama" markdown>
[![El repositorio de configuración, el pack y machine.toml entran al núcleo del motor, que reparte entre los adaptadores claude y agents-md; estos escriben en la carpeta global y en cada proyecto, y save devuelve lo editado al repositorio](../diagramas/capas.svg#only-light)![El repositorio de configuración, el pack y machine.toml entran al núcleo del motor, que reparte entre los adaptadores claude y agents-md; estos escriben en la carpeta global y en cada proyecto, y save devuelve lo editado al repositorio](../diagramas/capas-dark.svg#only-dark)](../diagramas/capas.svg)
</div>

- El motor no trae reglas. Las lee del repositorio de configuración y de
  los packs, y decide archivo por archivo cuál gana.
- Su repositorio va por encima de los packs. Una copia de
  `global/rules/core/03-git-commits.md` reemplaza a la del pack, y las
  demás reglas del pack siguen llegando.
- El motor decide qué le toca a cada destino y no sabe de agentes. Cada
  adaptador conoce un solo agente y escribe donde ese agente lee.
- `machine.toml` guarda las rutas de cada máquina, fuera de todo
  repositorio. Por eso el mismo `devkit.toml` sirve en Windows, WSL y
  macOS.

??? detalle "Avisos y el hook de commits"

    - Lo que un agente no sabe cargar aparece como aviso en el plan.
    - El hook `commit-msg` lo instala el motor en todo proyecto, porque git
      ve cada commit, sea cual sea el agente que lo escribió.

## ¿Cómo se ordena el contenido?

| Nivel | Qué es | Dónde vive |
| --- | --- | --- |
| [Base](conceptos.md) | lo que vale en todo proyecto | `global/` |
| [Biblioteca](conceptos.md) | cada tecnología o práctica en su archivo, elegible | `library/` y `profiles/` |
| Elección | qué lleva cada proyecto | `devkit.toml` y `devkit.lock` |

- Una regla de la base sin `paths` carga en toda sesión. Lo que varía de un
  proyecto a otro va a la biblioteca.
- Cada proyecto elige de la biblioteca con perfiles (`extends`), `mas` y
  `menos`.
- La biblioteca se ordena por familias, como `library/tech/backend/`, y el
  proyecto recibe la regla sin ella. Dos reglas con el mismo nombre
  chocarían, y el motor lo rechaza.
- `devkit.lock` guarda la huella de cada pieza adoptada. Así `status`
  separa «la biblioteca es más nueva» de «se editó en el proyecto».

## ¿Qué hace devkit apply?

- Calcula el plan con la misma función que escribe, sobre un disco
  simulado. Lo anunciado y lo escrito no pueden diferir.
- Pide confirmación. Fuera de una terminal no escribe sin `--si`.
- Los códigos de salida están en
  [Comandos](../referencia/comandos.md#códigos-de-salida).

??? detalle "Los seis pasos de apply"

    1. Lee `machine.toml` y ubica el repositorio de configuración
       (`--central`, `DEVKIT_CENTRAL` o la clave `central`).
    2. Carga `devkit.toml` y suma los repositorios adicionales. Encuentra
       los packs y adaptadores instalados por el nombre con que se
       registran, según [Contratos](../referencia/contratos.md).
    3. Valida la configuración del objetivo. Se detiene sin escribir ante un
       perfil inexistente o una pieza que exige otra ausente, según su
       [`requiere`](../referencia/contratos.md#catalogjson).
    4. Calcula el plan. Ejecuta la misma función que escribe, sobre un disco
       simulado, y lista cada archivo que crearía, cambiaría o borraría.
    5. Pide confirmación. Fuera de una terminal no escribe sin `--si`.
    6. Escribe. Cada adaptador copia la base o las reglas elegidas. En un
       proyecto, además, anota la huella en `devkit.lock`, actualiza
       `CLAUDE.local.md` y las exclusiones de git e instala el hook
       `commit-msg`.

## ¿Cómo viaja un cambio en un equipo?

<div class="dk-diagrama" markdown>
[![Quien edita una regla la ve en devkit status y la propone con devkit save --pr; el repositorio de configuración recibe la rama, la integración continua la revisa y se fusiona; el resto del equipo recibe el aviso y aplica](../diagramas/recorrido.svg#only-light)![Quien edita una regla la ve en devkit status y la propone con devkit save --pr; el repositorio de configuración recibe la rama, la integración continua la revisa y se fusiona; el resto del equipo recibe el aviso y aplica](../diagramas/recorrido-dark.svg#only-dark)](../diagramas/recorrido.svg)
</div>

- Una regla se corrige donde se nota el problema, dentro de un proyecto.
- `devkit save --pr` la lleva al repositorio en una rama aparte. Hasta que
  alguien aprueba el PR, la regla solo cambia en la máquina de quien la
  editó.
- El resto del equipo la recibe con `git pull` y `devkit apply`. devkit no
  trae cambios por su cuenta, y un hook del pack avisa al abrir sesión.
- Una versión nueva del motor o del pack sigue el mismo camino desde el PR
  que abre Dependabot.

Una persona sola edita, ejecuta `devkit save` y hace el commit. Los pasos
están en [Trabajar a diario](../guias/trabajar-a-diario.md).

## ¿Quién aporta qué?

Claude Code carga las reglas por ruta. El pack escribe las reglas y el
probador. El motor las reparte, detecta lo editado, mide el contexto y
corre las pruebas.

??? detalle "Qué aporta cada parte"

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

## ¿Y los otros agentes?

Los agentes que leen `AGENTS.md` reciben las reglas como índice. La
comparación está en
[Usar AGENTS.md](../guias/usar-agents-md.md#qué-recibe-cada-agente).

## ¿Por qué copia en lugar de enlazar?

- Un agente de IA solo carga lo que está en su carpeta.
- Claude Code lee reglas de `~/.claude/rules/` y de `.claude/rules/` del
  proyecto, y su frontmatter solo admite `paths`.
- Por eso la fuente vive en un repositorio y cada destino recibe una
  copia. Copiar exige el camino de vuelta, que es `status` y `save`.

??? detalle "Alternativas y sus fuentes"

    | Alternativa | Por qué no basta | Fuente |
    | --- | --- | --- |
    | Reglas de usuario en `~/.claude/rules` con `paths` | sirven a una persona con un solo stack; no separan dos proyectos que comparten extensión, no se reparten a un equipo y no tienen versiones | [Memoria de Claude Code](https://code.claude.com/docs/en/memory) |
    | Enlaces simbólicos a la biblioteca | piden aprobación por proyecto y la regla enlazada solo carga si no tiene `paths` | [Memoria de Claude Code](https://code.claude.com/docs/en/memory) |
    | Plugins de Claude Code | llevan skills, hooks y subagentes, pero no reglas con `paths` | [Plugins](https://code.claude.com/docs/en/plugins) |
    | `@import` desde `CLAUDE.md` | fuera del proyecto pide aprobación y carga en toda sesión | [Memoria de Claude Code](https://code.claude.com/docs/en/memory) |

Si trabaja solo, con un único stack y en una sola máquina, las reglas de
usuario de Claude Code pueden bastarle. devkit empieza a rendir con el
segundo proyecto de otro stack, la segunda máquina o la segunda persona.

## ¿Qué límites tiene?

- La carpeta global de la máquina suma la base de cada repositorio de
  configuración anotado. Ante el mismo archivo, gana el principal.
- `test` necesita un probador en la base, como el del pack `estandar`, y
  `claude` en el PATH. `check` no lo necesita.
- Con `AGENTS.md` las reglas llegan como índice. El agente decide si las
  abre.

## Siguiente paso

- [Privado o compartido](modos.md), para elegir el modo de cada proyecto.
- [Resultados medidos](resultados.md), con lo que se midió.
