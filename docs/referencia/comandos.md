# Comandos

Para consultar un verbo concreto. Al terminar, sabrá qué hace, qué
argumentos acepta y con qué código sale. Los ejemplos usan `mi-app` y
`acme`; cámbielos por los suyos. El flujo de cada día está en
[Trabajar a diario](../guias/trabajar-a-diario.md).
La ayuda completa, con ejemplos, se obtiene con `devkit <verbo> --help`, y
`devkit` sin verbo lista los verbos agrupados por momento de uso.

## Uso general

```text
devkit [--central RUTA] <verbo> [objetivo]
```

| Opción | Efecto |
| --- | --- |
| `--central RUTA` | repositorio de configuración principal; pisa `DEVKIT_CENTRAL` y la clave `central` de [machine.toml](machine-toml.md). Vale antes o después del verbo, y tras el verbo gana. En `test` va antes del proyecto |
| `--version` | versión del motor |
| `--si`, `--yes`, `-y` | en `apply` y `save`, escribe sin preguntar |

El objetivo es `global`, el nombre de un proyecto, `.` o `todo`, el valor
por defecto. `.` es el proyecto cuyo destino contiene la carpeta actual.
Un proyecto sin destino en esta máquina se omite en `todo` y es error si
se nombra.

## Verbos

| Verbo | Argumentos | Qué hace | Sale con 1 si… |
| --- | --- | --- | --- |
| [`status`](#status) | `[objetivo]` | dice qué difiere entre el repositorio y cada destino | hay diferencias o falta un `git pull` |
| [`plan`](#plan) | `[objetivo]` | dice qué crearía, cambiaría o borraría `apply`, sin escribir | hay cambios |
| [`apply`](#apply) | `[objetivo] [--si]` | respalda y copia la versión guardada a cada destino | no se confirmó |
| [`save`](#save) | `[objetivo] [--si] [--pr]` | guarda en el repositorio lo editado en un destino | no se confirmó |
| [`check`](#check) | `[objetivo]` | valida la base, la biblioteca y cada proyecto | algo no pasa |
| [`test`](#test) | `<proyecto> [opciones…]` | corre los casos de comportamiento de las reglas | algún caso falla |
| [`doctor`](#doctor) | | revisa versiones, rutas, packs y si la configuración carga | falta git, un pack no cumple el contrato, o el repositorio de configuración no se encuentra o no carga |
| [`join`](#join) | `<ruta>` | anota en esta máquina un repositorio de configuración clonado | — |
| [`detect`](#detect) | `[ruta] [--organizacion O]` | propone las reglas de la biblioteca para un proyecto | no detecta ninguna |
| [`add`](#add) | `[ruta] [--nombre N] [--perfil P] [--mas R…] [--modo M] [--organizacion O]` | declara el proyecto y anota su carpeta en esta máquina | — |
| [`init`](#init) | `<ruta>` | crea el repositorio de configuración de una organización, con git | — |

## Códigos de salida

Todo verbo sale con 0 cuando no hay nada que señalar y con 2 ante un
error. El motivo va a stderr. Así, un script o un hook distingue «hay
diferencias» (1) de «no se pudo mirar» (2).

Salen con 2:

- un `devkit.toml` inválido o un destino desconocido;
- un repositorio de configuración que no se encuentra, salvo en `doctor`,
  que lo informa y sale con 1;
- un fallo de `save --pr`, `join`, `init` o `add`;
- un uso incorrecto de los argumentos;
- un TOML o un JSON mal escrito, como `devkit.toml`, `machine.toml`, un
  perfil, `catalog.json` o un `settings.json`, y una regla con el
  frontmatter sin cerrar. El mensaje nombra el archivo y, si se conoce, la
  línea y la columna.

Ctrl+C sale con 130 y «Interrumpido; nada más se escribió.». Lo ya escrito
queda.

## Lo común a status, plan, apply y save

- Un error de `devkit.toml` que toca al objetivo los detiene sin escribir.
  Cuenta un valor fuera del esquema, como un `modo` mal escrito o una tabla
  desconocida, un perfil que no existe y un nombre de `mas` o `menos` que
  no está en la biblioteca.
- El error de otro proyecto no los detiene; `check` lo informa.
- Un proyecto nombrado cuya carpeta no existe sale con 2 y dice qué ruta
  corregir en [machine.toml](machine-toml.md). Lo mismo un espejo de
  `global` que no existe, salvo en `save`, que no lee los espejos.
- En `todo`, esos proyectos y espejos se omiten con un aviso.

## status

Dice qué difiere entre el repositorio de configuración y cada destino.

```bash
devkit status mi-app
```

- Compara cada destino con el repositorio de configuración, por agente.
- Consulta el `origin` de cada repositorio de configuración. Si tiene
  commits sin traer, pide el `git pull`.
- `status global` compara también las claves de `settings.json` que nombra
  `claves_de_ajustes`, en el destino y en cada espejo. Las informa en una
  línea `distintos: settings.json (permissions, hooks)`, las mismas que el
  plan dice que cambian.
- Si falta la carpeta de `[global]`, como `~/.claude` antes de abrir Claude
  Code, lista lo que `apply global` crearía.
- En un proyecto informa también, en una línea `mi-app (git)`, lo que
  `apply` cambiaría en el hook `commit-msg`, lo mismo que dice el plan.

## plan

Dice qué crearía, cambiaría o borraría `apply`, sin escribir.

```bash
devkit plan global
```

- Junto a un `.json` que cambia nombra las claves de primer nivel que
  cambian, como `cambiar: settings.json (permissions, hooks)`.
- Si borra archivos, cierra la lista del destino con una línea `ATENCIÓN`
  que dice cuántos son y dónde quedará su respaldo.
- Si falta la carpeta de `[global]`, lista lo que `apply global` crearía.

## apply

Copia la versión guardada a cada destino, tras mostrar el plan y respaldar.

```bash
devkit apply mi-app
```

- Muestra el plan y pregunta. Con `--si`, escribe sin preguntar.
- Sin terminal, como en la sesión de un agente, no pregunta. Sin `--si`,
  termina con «Nada escrito».
- Tras confirmar, copia cada archivo que va a borrar o cambiar a
  `respaldos/<AAAAMMDD-HHMMSS>/<destino>/`, junto a
  [machine.toml](machine-toml.md), con su ruta dentro del destino.
- Lo que escribe fuera del destino, como la versión guardada de un
  proyecto, se respalda bajo `fuera-del-destino/` con su ruta completa.
- Una línea dice dónde quedó el respaldo. Si solo crea archivos, no deja
  respaldo. Otro `apply` en el mismo segundo suma `-2`, `-3`… a la carpeta
  y no pisa el anterior.
- Si falta la carpeta de `[global]`, la crea.
- En un proyecto instala además el hook `commit-msg` de git, si `[global]`
  declara `verificador_de_commits` y el repositorio o un pack traen ese
  script. Respeta un `commit-msg` propio y `core.hooksPath`.
- El hook corre una copia del script, `.git/hooks/devkit-commit-msg.py`,
  así reinstalar devkit con otro Python no lo rompe.

### apply --pr

- No pregunta, porque el PR es la revisión. Pide un proyecto o `todo`;
  omite los privados y la carpeta global, que no tienen PR.
- Por cada proyecto compartido aplica en una copia aparte
  (`git worktree`) sacada de la rama principal de `origin` y hace el
  commit `chore(devkit): aplicar la configuración`.
- Sube la rama `devkit/aplicar-<fecha>` y abre el PR con `gh`, si está
  instalado, con la cuenta del alias SSH (`github-<cuenta>`) o del dueño
  del remoto.
- No cambia la rama ni los archivos de la carpeta del proyecto. Admite un
  proyecto dentro de WSL.
- Si `main` ya tiene la configuración, o una rama `devkit/aplicar-*`
  pendiente propone el mismo contenido, no sube nada y lo dice.
- `devkit.lock` y la versión guardada en el repositorio de configuración
  cambian como en un `apply`.

## save

Guarda en el repositorio de configuración lo editado en un destino.

```bash
devkit save mi-app
```

- Muestra cada archivo que crearía, cambiaría o borraría en el repositorio
  de configuración y pregunta. Con `--si`, guarda sin preguntar.
- Sin terminal y sin `--si`, termina con «Nada escrito».
- Si borra archivos del repositorio, cierra la lista con una línea
  `ATENCIÓN`. No deja respaldo, porque lo guardado está en git.
- Se detiene sin escribir si guardaría algo dentro de un pack instalado
  desde PyPI, porque su próxima versión lo pisaría. Un pack se edita
  instalado en modo editable desde su repositorio.

### save --pr

- No pregunta. Guarda en una copia aparte (`git worktree`) sacada de la
  rama principal de `origin` y hace el commit.
- Sube la rama `devkit/guardar-<proyecto>-<fecha>` y abre el PR con `gh`,
  si está instalado, con la cuenta de GitHub del remoto, igual que
  `apply --pr`.
- No cambia la rama del repositorio en uso. Si este tiene sin commit un
  archivo igual al que subió la rama, como lo que escribieron `add` y
  `apply`, lo devuelve a su último commit, para que el `git pull` tras
  fusionar el PR no se detenga. Nombra los que difieren y los deja.
- Si la tabla `[proyectos.<proyecto>]` de `devkit.toml` difiere de la de
  `origin`, como tras `devkit add`, la rama la lleva junto con la huella
  del proyecto en `devkit.lock`. Las tablas de otros proyectos no viajan.
- Si guarda una pieza en la `library/` del repositorio, la rama lleva
  también su huella en la entrada del proyecto en `devkit.lock`. Así el
  `apply` tras fusionar no deja `devkit.lock` cambiado. Las demás piezas
  conservan la huella que tenían, aunque la biblioteca vaya por delante.
- Se detiene sin escribir si el guardado caería fuera de ese repositorio,
  como una pieza de un pack. No admite un repositorio dentro de WSL.

## check

Valida la base, la biblioteca y cada proyecto, con su costo de contexto.

```bash
devkit check mi-app
```

- Valida con el motor, sin scripts de un pack, las reglas, skills,
  `CLAUDE.md` y hooks de cada proyecto. Las compara con la base de su
  organización, leída de sus capas y no de `~/.claude`.
- Mide el costo de contexto de cada una de las `muestras` del proyecto.
  Pasar de 31 000 tokens es error.
- Muestra también los errores que no son de un proyecto, como una regla de
  `library/tech/` sin familia o un perfil que nombra una regla inexistente.
- Revisa el `devkit.toml` de cada organización tal como está escrito. Una
  clave de una máquina, como el `destino` de un proyecto, los `espejos` de
  `[global]` o `[organizaciones]`, da un error que dice que va en
  `machine.toml`.
- Sin objetivo, revisa además los proyectos sin destino en esta máquina, y
  la base y la biblioteca de cada organización tal como están en su
  repositorio y sus packs.
- Por eso una integración continua sin `machine.toml` valida el
  repositorio solo con `devkit --central . check`, sin la skill
  `configuring-ai-setup`.
- Falla si `devkit.lock` no corresponde a los packs instalados, es decir,
  si `apply` cambiaría, sumaría o quitaría en él la huella de una pieza que
  viene de un pack. Las piezas de `library/` del propio repositorio no
  cuentan, porque `save` las cambia antes de que cada proyecto las adopte.
  Un proyecto sin entrada en `devkit.lock` aún no aplicó nada y tampoco
  cuenta.
- Ese error aparece tras subir la versión del pack en `requirements.txt`.
  Con esa versión instalada, corra `devkit apply` en cada proyecto que
  nombra y suba `devkit.lock` en el mismo PR. Así el `apply` de cada
  persona no deja `devkit.lock` cambiado sin commit.

    ```text
    mi-app:
      ERROR  devkit.lock no corresponde a los packs instalados en tech/python.md. Con la versión de requirements.txt instalada, corra `devkit apply mi-app` y suba devkit.lock en el mismo PR que la versión.
      1 error, 0 avisos
    ```

- El resumen de cada proyecto cuenta también esos errores de
  configuración.

- Corre el `validar` de cada agente activo que lo declara. Sin objetivo o
  con `global`, corre además su `validar_base` en cada organización.
- Con el agente `agents-md`, exige que el `AGENTS.md` de cada proyecto
  quepa en los 32 KiB que lee Codex.

## test

Corre los casos de comportamiento de las reglas en sesiones de `claude`.

```bash
devkit test mi-app
```

- Corre el probador de casos que trae la base de la organización, en su
  repositorio o en un pack como `estandar`, y abre sesiones con `claude`.
- Las opciones que siguen al proyecto pasan al probador. Por eso
  `--central` va antes del proyecto.
- Corre también el `probar` de cada agente activo que lo declara.
- Sin probador, sin casos o sin `claude` en el PATH, sale con 2 y dice qué
  falta. `check` no lo necesita.

## doctor

Revisa versiones, rutas, packs y si la configuración carga.

```bash
devkit doctor
```

- No escribe nada.
- Muestra la versión del motor y cada pack instalado con su versión, su
  distribución y si es `editable` o una copia `instalado`.
- La línea `config` nombra el repositorio de configuración. Carga la
  configuración como cualquier verbo y, si falla, la línea `carga` dice por
  qué.
- Si el repositorio tiene `requirements.txt`, compara la versión de
  `abitechdev-devkit` que fija con la instalada. Si difieren, da el
  `uv tool install --force` que las iguala, sin contarlo como fallo.
- Informa las versiones de `claude`, `uv` y del Python que llaman los
  hooks, sin exigirlas. Es `python` o, si la máquina solo tiene `python3`,
  este, que `apply global` pone en el `settings.json` de la máquina.
- Si ese Python falta o no responde a `--version`, como el alias de
  Microsoft Store, avisa que los hooks no correrán.
- Si es `python3`, avisa que los hooks de un proyecto compartido no
  correrán. Su `settings.json` lo comparte el equipo y llama a `python`,
  que en Debian o Ubuntu trae `sudo apt install python-is-python3`.

## join

Anota en esta máquina un repositorio de configuración ya clonado.

```bash
devkit join ~/dev/acme-devkit-config
```

- Anota el repositorio clonado como principal de esta máquina. Si ya hay
  uno, lo suma como otra organización.
- Escribe solo la clave `central` de [machine.toml](machine-toml.md), o una
  línea de `[organizaciones]` si ya hay principal, y conserva el resto del
  archivo.
- El nombre de la organización es el de su carpeta sin `-devkit-config`.
- No cambia un principal ya anotado; eso se hace a mano.
- Lista los proyectos sin carpeta en esta máquina, que se anotan con `add`.

## detect

Propone las reglas de la biblioteca para la carpeta de un proyecto.

```bash
devkit detect ~/dev/mi-app
```

- Lee las señales `detectar` del catálogo de cada capa
  ([contratos](contratos.md#catalogjson)).
- Propone el perfil que cubre más reglas detectadas sin traer una regla
  detectable que el proyecto no usa.
- Suma en `mas` lo que el perfil no cubre y las reglas que el catálogo
  exige con `requiere`, también las que se exigen de forma indirecta.
- No escribe nada. Usa la biblioteca y los perfiles de la principal o, con
  `--organizacion`, los de esa organización, como `add`.

## add

Declara un proyecto en `devkit.toml` y anota su carpeta en esta máquina.

```bash
devkit add ~/dev/mi-app --modo compartido
```

- Sin `--perfil` ni `--mas`, usa la propuesta de `detect`. Sin nada
  detectado, declara el proyecto sin reglas de la biblioteca.
- Escribe al final del `devkit.toml` de la organización y conserva sus
  comentarios.
- En una carpeta que ya tiene `CLAUDE.md` o `.claude/`, guarda lo que el
  proyecto tiene, como `devkit save`, sin `.claude/settings.local.json`.
  Así el primer `apply` no pisa ese `CLAUDE.md` ni lo guardado de
  `.claude/`.
- La plantilla solo da el `CLAUDE.md` guardado si el proyecto no trae uno.
  Sale de `projects/_plantilla/CLAUDE.md` del repositorio o, si este no la
  tiene, de la que trae devkit, y `add` lo dice en una línea.

### En qué organización declara

- Con un solo repositorio de configuración en la máquina, en el principal.
- Con varios, `--organizacion` lo elige por su nombre en
  [machine.toml](machine-toml.md). Es el de la carpeta del principal sin
  `-devkit-config` o el de su línea en `[organizaciones]`.
- Sin la opción, en una terminal pregunta cuál, por número o nombre. Fuera
  de ella sale con 2 y lista las opciones.
- El perfil, `--mas` y la detección se resuelven con la biblioteca, los
  perfiles y los packs de esa organización.

### Cuándo se detiene sin escribir

- El perfil o una pieza de `--mas` no existe.
- La máquina anota otra carpeta con ese nombre.
- El nombre no sirve. `global`, `todo` y `.` están reservados, y el nombre
  lleva solo letras, números, guion y guion bajo, sin empezar por guion.
  Una carpeta con un nombre así se declara con `--nombre`.
- `check` rechazaría la entrada, como una regla de `--mas` sin otra que
  requiere. El error lista lo que falta y el `--perfil` y `--mas` con que
  repetir.

### Un proyecto ya declarado

- En la principal o en otra organización, `add` no lo vuelve a declarar ni
  copia la plantilla. Solo anota su carpeta en `[destinos]` de
  [machine.toml](machine-toml.md).
- Es el paso de quien se suma a un equipo, en la carpeta de cada proyecto
  que tenga clonado.
- Si esa carpeta ya está anotada, lo dice y sale con 0.
- Con `--perfil`, `--mas`, `--modo` o un `--organizacion` que no es la
  suya, se detiene, porque la declaración se edita en su `devkit.toml`.

## init

Crea el repositorio de configuración de una organización, con git.

```bash
devkit init ~/dev/acme-devkit-config
```

- Crea la carpeta con git y la anota como `join`.
- Escribe `devkit.toml` con `[global]`, `projects/_plantilla/`,
  `requirements.txt` con la versión del motor y de cada pack declarado, la
  CI que corre `devkit --central . check`, Dependabot y el README.
- Antes de escribir mira qué packs hay instalados. Con el pack `estandar`,
  lo declara en `paquetes` con las rutas de su base, y el README lleva su
  diagrama.
- Con otro pack, lo declara. Sin ninguno, deja `paquetes = []`. En los dos
  casos la base empieza con una regla de ejemplo,
  `global/rules/core/00-ejemplo.md`, que `apply global` copia.
- No escribe la licencia, que elige quien administra el repositorio.

## Variables de entorno

| Variable | Efecto |
| --- | --- |
| `DEVKIT_CENTRAL` | repositorio de configuración principal, después de `--central` |
| `XDG_CONFIG_HOME` | carpeta de `devkit/machine.toml`; por defecto, `~/.config` |
| `CODEX_HOME` | destino global de `agents-md`; por defecto, `~/.codex` |
