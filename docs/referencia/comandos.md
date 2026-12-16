# Comandos

Cada verbo de `devkit`, sus argumentos y su código de salida. La ayuda
completa se obtiene con `devkit <verbo> --help`.

## Uso general

```text
devkit [--central RUTA] <verbo> [objetivo]
```

| Opción | Efecto |
| --- | --- |
| `--central RUTA` | repositorio central; pisa `DEVKIT_CENTRAL` y la clave `central` de [machine.toml](machine-toml.md) |
| `--version` | versión del motor |

El objetivo es `global`, el nombre de un proyecto, `.` o `todo`, el valor
por defecto. `.` es el proyecto cuyo destino contiene la carpeta actual. Un proyecto sin destino en esta máquina se omite en `todo` y es
error si se nombra.

## Verbos

| Verbo | Alias | Argumentos | Qué hace | Sale con 1 si… |
| --- | --- | --- | --- | --- |
| `status` | `estado` | `[objetivo]` | diferencias entre el repositorio y cada destino, por agente | hay diferencias |
| `plan` | `planificar` | `[objetivo]` | lo que `apply` crearía, cambiaría o borraría, sin escribir | hay cambios |
| `apply` | `restaurar` | `[objetivo] [--si]` | muestra el plan y, confirmado o con `--si`, copia la versión guardada al destino | no se confirmó |
| `pull` | `guardar` | `[objetivo] [--pr]` | trae al repositorio lo editado en el destino; con `--pr`, en una rama nueva con su PR | — |
| `check` | `validar` | `[objetivo]` | validador y costo de contexto de cada proyecto, con sus `muestras` | algún proyecto no pasa |
| `test` | `probar` | `<proyecto> [opciones…]` | casos de comportamiento de las reglas; las opciones van al probador | algún caso falla |
| `migrate` | `migrar` | `[--si]` | pasa `devkit.json` y los `devkit.lock.json` a `devkit.toml` y `devkit.lock` | no se confirmó |
| `doctor` | | | versiones y rutas que necesita el motor | falta Python 3.11, git o el central |
| `join` | `unir` | `<ruta>` | anota el repositorio clonado como central de esta máquina y lista los proyectos sin carpeta | — |

Todo verbo sale con 0 cuando no hay nada que señalar y con 2 ante un
error: `devkit.toml` inválido, un destino desconocido, el central sin
encontrar, un fallo de `pull --pr` o de `join`, o un uso incorrecto de los
argumentos. El motivo va a stderr. Así, un script o un hook distingue «hay
diferencias» (1) de «no se pudo mirar» (2).

## Detalles

- `apply` sin terminal, como en una sesión de un agente, no pregunta: sin
  `--si` termina con «Nada escrito».
- `apply` en un proyecto instala además el hook `commit-msg` de git, si
  `[global]` declara `verificador_de_commits` y el central o un pack traen
  ese script. Respeta un `commit-msg` propio y `core.hooksPath`.
- `check` y `test` corren el `validar` y el `probar` de cada agente activo
  que los declara.
- `pull <proyecto> --pr` guarda en una copia aparte (`git worktree`) sacada
  de la rama principal de `origin`, hace el commit, sube la rama
  `devkit/guardar-<proyecto>-<fecha>` y abre el PR con `gh`, si está
  instalado. No toca la rama ni los archivos de la central en uso. Se
  detiene sin escribir si el guardado caería fuera de esa central, como una
  pieza de un pack, y no admite una central dentro de WSL.
- `check` y `test` llaman a los scripts de la skill `configuring-ai-setup`
  instalada en la base global, que trae el pack de abitech. El tope de
  costo de `check` es de 20 000 tokens.
- `status`, `plan`, `apply` y `pull` se detienen sin escribir ante un
  error de `devkit.toml` que toque al objetivo: un valor fuera del esquema,
  como un `modo` mal escrito o una tabla desconocida, un perfil que no
  existe o algo en `mas` o `menos` que no está en la biblioteca. El error
  de otro proyecto no los detiene; `check` lo informa.
- `pull` se detiene sin escribir si guardaría algo dentro de un pack
  instalado desde PyPI, porque su próxima versión lo pisaría. Para editar
  un pack se instala en modo editable desde su repositorio.
- `check` muestra también los errores que no son de un proyecto, como una
  regla de `library/tech/` sin familia o un perfil que nombra una regla
  inexistente, y una ruta de una máquina en un `devkit.toml` versionado: el
  `destino` de un proyecto o los `espejos` de `[global]`.
- `check` sin objetivo revisa además la configuración de los proyectos sin
  destino en esta máquina. Así una integración continua sin
  `machine.toml`, como la de una organización con su `[global]` y sus
  `paquetes`, valida el repositorio solo con `devkit --central . check`.
- Con el agente `agents-md`, `check` exige que el `AGENTS.md` de cada
  proyecto quepa en los 32 KiB que lee Codex.
- `join` escribe solo la clave `central` de [machine.toml](machine-toml.md)
  y conserva el resto del archivo. No cambia un central ya anotado: eso se
  hace a mano.
- `doctor` informa también las versiones de `claude` y `uv`, sin exigirlas.

## Variables de entorno

| Variable | Efecto |
| --- | --- |
| `DEVKIT_CENTRAL` | repositorio central, después de `--central` |
| `XDG_CONFIG_HOME` | carpeta de `devkit/machine.toml`; por defecto, `~/.config` |
| `CODEX_HOME` | destino global de `agents-md`; por defecto, `~/.codex` |
