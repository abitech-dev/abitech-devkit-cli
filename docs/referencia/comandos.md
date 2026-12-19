# Comandos

Cada verbo de `devkit`, sus argumentos y su código de salida. La ayuda
completa, con ejemplos, se obtiene con `devkit <verbo> --help`; `devkit`
sin verbo lista los verbos agrupados por momento de uso.

## Uso general

```text
devkit [--central RUTA] <verbo> [objetivo] [--central RUTA]
```

| Opción | Efecto |
| --- | --- |
| `--central RUTA` | repositorio de configuración principal; pisa `DEVKIT_CENTRAL` y la clave `central` de [machine.toml](machine-toml.md). Vale antes o después del verbo; tras el verbo, gana. En `test` va antes del proyecto, porque lo que lo sigue pasa al probador |
| `--version` | versión del motor |
| `--si`, `--yes`, `-y` | en `apply` y `save`, escribe sin preguntar |

El objetivo es `global`, el nombre de un proyecto, `.` o `todo`, el valor
por defecto. `.` es el proyecto cuyo destino contiene la carpeta actual. Un proyecto sin destino en esta máquina se omite en `todo` y es
error si se nombra.

## Verbos

| Verbo | Argumentos | Qué hace | Sale con 1 si… |
| --- | --- | --- | --- |
| `status` | `[objetivo]` | diferencias entre el repositorio y cada destino, por agente, y si el repositorio de configuración no trajo lo nuevo de `origin` | hay diferencias o falta un `git pull` |
| `plan` | `[objetivo]` | lo que `apply` crearía, cambiaría o borraría, sin escribir | hay cambios |
| `apply` | `[objetivo] [--si]` | muestra el plan y, confirmado o con `--si`, respalda lo que borra o cambia y copia la versión guardada al destino | no se confirmó |
| `save` | `[objetivo] [--si] [--pr]` | muestra lo que guardaría en el repositorio de configuración, con cada archivo que crea, cambia o borra, y, confirmado o con `--si`, guarda lo editado en el destino; con `--pr`, en una rama nueva con su PR, sin preguntar | no se confirmó |
| `check` | `[objetivo]` | valida la base, la biblioteca y cada proyecto, con el costo de sus `muestras` | algo no pasa |
| `test` | `<proyecto> [opciones…]` | casos de comportamiento de las reglas; las opciones van al probador | algún caso falla |
| `doctor` | | versiones y rutas que necesita el motor, los packs instalados y si la configuración carga | falta git, un pack no cumple el contrato, o el repositorio de configuración no se encuentra o no carga |
| `join` | `<ruta>` | anota el repositorio clonado como principal de esta máquina o, si ya tiene uno, lo suma como otra organización; lista los proyectos sin carpeta, que se anotan con `add` | — |
| `detect` | `[ruta] [--organizacion O]` | reglas de la biblioteca que detecta en la carpeta del proyecto y la entrada de `devkit.toml` que propone | no detecta ninguna |
| `add` | `[ruta] [--nombre N] [--perfil P] [--mas R…] [--modo M] [--organizacion O]` | declara el proyecto en el `devkit.toml` de su organización, copia la plantilla o guarda la configuración que el proyecto ya tiene y anota su carpeta en esta máquina; si ya está declarado, solo anota su carpeta | — |
| `init` | `<ruta>` | crea en una carpeta nueva el repositorio de configuración de una organización, con git, y lo anota como `join` | — |

Todo verbo sale con 0 cuando no hay nada que señalar y con 2 ante un
error: `devkit.toml` inválido, un destino desconocido, el repositorio de
configuración sin encontrar, un fallo de `save --pr`, de `join`, de `init` o de `add`, o un uso incorrecto de los
argumentos. El motivo va a stderr. Así, un script o un hook distingue «hay
diferencias» (1) de «no se pudo mirar» (2).

Un TOML o un JSON mal escrito (`devkit.toml`, `machine.toml`, un perfil,
`catalog.json`, un `settings.json`) o una regla con el frontmatter sin
cerrar también salen con 2: el mensaje nombra el archivo y, si se conoce,
la línea y la columna. Ctrl+C sale con 130 y «Interrumpido; nada más se
escribió.»; lo ya escrito queda.

## Detalles

- `plan` y `apply` nombran, junto a un `.json` que cambia, las claves de
  primer nivel que cambian, como `cambiar: settings.json (permissions,
  hooks)`.
- Si falta la carpeta de `[global]`, como `~/.claude` antes de abrir
  Claude Code, `plan` y `status` listan lo que `apply global` crearía y
  `apply` la crea. En `status`, `plan`, `apply` y `save`, un proyecto
  nombrado cuya carpeta no existe sale con 2 y dice qué ruta corregir en
  [machine.toml](machine-toml.md). Lo mismo un espejo de `global` que no
  existe, salvo en `save`, que no lee los espejos. En `todo` se omiten con
  un aviso.
- `status global` compara también las claves de `settings.json` que nombra
  `claves_de_ajustes`, en el destino y en cada espejo, y las informa en
  una línea `distintos: settings.json (permissions, hooks)`, las mismas
  que el plan dice que cambian.
- `plan` y `apply` cierran la lista de un destino con una línea
  `ATENCIÓN` si borran archivos: cuántos y dónde quedará su respaldo.
- `apply`, tras confirmar, copia cada archivo que va a borrar o cambiar a
  `respaldos/<AAAAMMDD-HHMMSS>/<destino>/`, junto a
  [machine.toml](machine-toml.md), con su ruta dentro del destino; lo que
  escribe fuera del destino, como la versión guardada de un proyecto, va
  bajo `fuera-del-destino/` con su ruta completa. Una línea dice dónde
  quedó. Si solo crea archivos, no deja respaldo. Otro `apply` en el mismo
  segundo suma `-2`, `-3`… a la carpeta y no pisa el respaldo anterior.
- `apply` y `save` sin terminal, como en una sesión de un agente, no
  preguntan: sin `--si` terminan con «Nada escrito».
- `save` cierra la lista de un destino con una línea `ATENCIÓN` si borra
  archivos del repositorio. No deja respaldo: lo guardado está en git.
- `apply` en un proyecto instala además el hook `commit-msg` de git, si
  `[global]` declara `verificador_de_commits` y el repositorio o un pack traen
  ese script. Respeta un `commit-msg` propio y `core.hooksPath`.
- `check` y `test` corren el `validar` y el `probar` de cada agente activo
  que los declara. `check` sin objetivo o con `global` corre además su
  `validar_base` en cada organización.
- `save <proyecto> --pr` guarda en una copia aparte (`git worktree`) sacada
  de la rama principal de `origin`, hace el commit, sube la rama
  `devkit/guardar-<proyecto>-<fecha>` y abre el PR con `gh`, si está
  instalado. No toca la rama ni los archivos del repositorio en uso. Si la
  tabla `[proyectos.<proyecto>]` de `devkit.toml` difiere de la de
  `origin`, como tras `devkit add`, la rama la lleva junto con la huella del
  proyecto en `devkit.lock`; las tablas de otros proyectos no viajan. Se
  detiene sin escribir si el guardado caería fuera de ese repositorio, como
  una pieza de un pack, y no admite un repositorio dentro de WSL.
- `check <proyecto>` valida con el motor, sin scripts de un pack, las
  reglas, skills, `CLAUDE.md` y hooks del proyecto. Las compara con la base
  de su organización, leída de sus capas y no de `~/.claude`, y mide el
  costo de cada una de sus `muestras`; pasar de 31 000 tokens es error.
- `test` corre el probador de casos que trae la base de la organización,
  en su repositorio o en un pack como `estandar`, y abre sesiones con
  `claude`. Sin probador, sin casos o sin `claude` en el PATH sale con 2 y
  dice qué falta; `check` no lo necesita.
- `status`, `plan`, `apply` y `save` se detienen sin escribir ante un
  error de `devkit.toml` que toque al objetivo: un valor fuera del esquema,
  como un `modo` mal escrito o una tabla desconocida, un perfil que no
  existe o algo en `mas` o `menos` que no está en la biblioteca. El error
  de otro proyecto no los detiene; `check` lo informa.
- `save` se detiene sin escribir si guardaría algo dentro de un pack
  instalado desde PyPI, porque su próxima versión lo pisaría. Para editar
  un pack se instala en modo editable desde su repositorio.
- `check` muestra también los errores que no son de un proyecto, como una
  regla de `library/tech/` sin familia o un perfil que nombra una regla
  inexistente. Revisa el `devkit.toml` de cada organización tal como está
  escrito; una clave de una máquina, como el `destino` de un proyecto, los
  `espejos` de `[global]` o `[organizaciones]`, dice que va en
  `machine.toml`.
- `check` sin objetivo revisa además la configuración de los proyectos sin
  destino en esta máquina, y la base y la biblioteca de cada organización
  tal como están en su repositorio y sus packs. Así una integración continua
  sin `machine.toml`, como la de una organización con su `[global]` y sus
  `paquetes`, valida el repositorio solo con `devkit --central . check`,
  sin la skill `configuring-ai-setup`.
- Con el agente `agents-md`, `check` exige que el `AGENTS.md` de cada
  proyecto quepa en los 32 KiB que lee Codex.
- `join` escribe solo la clave `central` de [machine.toml](machine-toml.md),
  o una línea de `[organizaciones]` si ya hay principal, y conserva el resto
  del archivo. El nombre de la organización es el de su carpeta sin
  `-devkit-config`. No cambia un principal ya anotado; eso se hace a mano.
- `init` escribe `devkit.toml` con `[global]`, `projects/_plantilla/`,
  `requirements.txt` con la versión del motor y de cada pack declarado, la
  CI que corre `devkit --central . check`, Dependabot y el README. Antes de
  escribir mira qué packs hay instalados. Con el pack `estandar`, lo declara
  en `paquetes` con las rutas de su base y el README lleva su diagrama.
  Con otro pack, lo declara; sin ninguno, deja `paquetes = []`. En los dos
  casos la base empieza con una regla de ejemplo,
  `global/rules/core/00-ejemplo.md`, que `apply global` copia. Falta la
  licencia, que elige quien administra el repositorio.
- `detect` lee las señales `detectar` del catálogo de cada capa
  ([contratos](contratos.md#catalogjson)). Propone el perfil que cubre más
  reglas detectadas sin traer una regla detectable que el proyecto no usa,
  y suma en `mas` lo que el perfil no cubre y las reglas que el catálogo
  exige con `requiere`, también las que se exigen de forma indirecta. No
  escribe nada. Usa la biblioteca y los perfiles de la principal o, con
  `--organizacion`, los de esa organización, como `add`.
- `add` sin `--perfil` ni `--mas` usa la propuesta de `detect`; sin
  nada detectado, declara el proyecto sin reglas de la biblioteca. Escribe
  al final del `devkit.toml` de la organización y conserva sus
  comentarios. Con un solo repositorio de configuración en la máquina, es
  el principal. Con varios, `--organizacion` lo elige por su nombre en
  [machine.toml](machine-toml.md): el de la carpeta del principal sin
  `-devkit-config` o el de su línea en `[organizaciones]`. Sin la opción,
  en una terminal pregunta cuál, por número o nombre; fuera de ella sale
  con 2 y lista las opciones. El perfil, `--mas` y la detección se
  resuelven con la biblioteca, los perfiles y los packs de esa
  organización. Se detiene sin escribir si el perfil o una
  pieza de `--mas` no existe, si la máquina anota otra carpeta con ese
  nombre o si el nombre no sirve: `global`,
  `todo` y `.` están reservados, y el nombre lleva solo letras, números,
  guion y guion bajo, sin empezar por guion. Una carpeta con un nombre así
  se declara con `--nombre`. También se detiene si `check` rechazaría la
  entrada, como una regla de `--mas` sin otra que requiere; el error lista
  todo lo que falta y el `--perfil` y `--mas` con que repetir.
- `add` en una carpeta que ya tiene `CLAUDE.md` o `.claude/` guarda lo que
  el proyecto tiene, como `devkit save`, sin `.claude/settings.local.json`.
  Así el primer `apply` no pisa ese `CLAUDE.md` ni lo guardado de
  `.claude/`. La plantilla solo da el `CLAUDE.md` guardado si el proyecto
  no trae uno.
- `add` sobre un proyecto ya declarado, en la principal o en otra
  organización, no lo vuelve a declarar ni copia la plantilla: solo anota
  su carpeta en `[destinos]` de [machine.toml](machine-toml.md). Es el
  paso de quien se suma a un equipo, en la carpeta de cada proyecto que
  tenga clonado. Si esa carpeta ya está anotada, lo dice y sale con 0;
  con `--perfil`, `--mas`, `--modo` o un `--organizacion` que no es la
  suya se detiene, porque la declaración se edita en su `devkit.toml`.
- `doctor` no escribe nada. Muestra la versión del motor y cada pack
  instalado con su versión, su distribución y si es `editable` o una copia
  `instalado`. La línea `config` nombra el repositorio de configuración. Carga la
  configuración como cualquier verbo y, si falla, la línea `carga` dice
  por qué. Si el repositorio tiene `requirements.txt`,
  compara la versión de `abitechdev-devkit` que fija con la instalada y, si
  difieren, da el `uv tool install --force` que las iguala, sin contarlo
  como fallo. Informa también las versiones de `claude`, `uv` y del
  `python` del PATH, el que llaman los hooks, sin exigirlas. Si ese
  `python` falta o no responde a `--version`, como el alias de Microsoft
  Store, avisa que los hooks no correrán.

## Variables de entorno

| Variable | Efecto |
| --- | --- |
| `DEVKIT_CENTRAL` | repositorio de configuración principal, después de `--central` |
| `XDG_CONFIG_HOME` | carpeta de `devkit/machine.toml`; por defecto, `~/.config` |
| `CODEX_HOME` | destino global de `agents-md`; por defecto, `~/.codex` |
