# Changelog

Los cambios de cada versión, según [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y [Semantic Versioning](https://semver.org/lang/es/).

## [Sin publicar]

### Corregido

- `check` ya no avisa de que `rules/project/choices.md` va sin `paths`:
  la elección de prácticas carga al abrir la sesión a propósito. `apply`
  la escribe con líneas de hasta 80 caracteres y una práctica por línea.

- `web-security`, `performance`, `python-package` y `angular` citaban una
  regla que no siempre viaja con ellas, y `check` lo marcaba como error en
  el proyecto. Una prueba del pack exige que cada regla cite solo la base
  o lo que requiere.

## [0.12.2] - 2026-12-21

### Añadido

- Función opcional `errores(configuracion, etiqueta)` en el contrato de
  adaptadores. `check` imprime lo que devuelve junto con los errores de
  configuración, antes de cada `validar`.

### Corregido

- El resumen de `check` contaba 0 errores aunque `AGENTS.md` pasara del
  tope de Codex, porque `agents-md` lo informaba después del resumen.

- En una máquina sin `python`, `apply global` también registra con
  `python3` el hook escrito en forma de shell (`"command": "python x.py"`),
  y `save` lo guarda de nuevo con `python`.

- `apply --pr` y `save --pr` en un repositorio sin el remoto `origin`
  mostraban el error crudo de `git fetch`. Ahora dicen cómo agregarlo, con
  la ruta de Linux si el repositorio vive en WSL.

- `check` terminaba con una traza si a `[global]` le faltaba `rutas` o
  `destino`. Ahora informa la clave que falta y sale con 1.

## [0.12.1] - 2026-12-21

### Corregido

- `apply --pr` y `save --pr` fallaban en todo proyecto de WSL, porque el
  shell de la distribución leía los paréntesis y los `%` de las órdenes de
  git. Ahora git corre en WSL sin pasar por el shell.

## [0.12.0] - 2026-12-21

### Añadido

- Hook `select_github_account.py` del pack. Al abrir una sesión en un
  repositorio de GitHub elige la cuenta de `gh` por el alias SSH
  (`github-<cuenta>`) o el dueño del remoto, y los comandos Bash ya no
  anteponen `GH_TOKEN`. Guarda la orden que pide el token, nunca el token,
  y calla si no halla una cuenta iniciada o si `GH_TOKEN` ya existe.
- El mismo hook recuerda esperar la CI con `gh pr checks --watch` o
  `gh run watch` en segundo plano, en lugar de bucles con `sleep`.
- Servidores MCP en la biblioteca (`library/mcp/<nombre>.json`). Un perfil
  los elige con `mcp` y un proyecto con `mas` y `menos`, y `apply` los
  escribe en `.mcp.json` sin tocar los servidores propios del proyecto.
  `check` rechaza un secreto escrito en lugar de `${VARIABLE}`.
- El pack trae el servidor `laravel-boost`, para proyectos con
  `laravel/boost` instalado. Guía «Usar servidores MCP».
- `devkit apply --pr` lleva la configuración a cada proyecto compartido en
  un PR propio, sin tocar su carpeta de trabajo. Admite proyectos dentro de
  WSL y no sube una rama igual a otra que sigue pendiente.
- `save --pr` y `apply --pr` abren el PR con la cuenta de `gh` del remoto,
  por su alias SSH o su dueño.

### Corregido

- `save --pr` borra la carpeta temporal que contenía su copia de trabajo.

## [0.11.1] - 2026-12-20

### Corregido

- La huella de una skill con varios archivos en `devkit.lock` es la misma
  en Linux, macOS y Windows. Antes, un lock escrito en Windows fallaba en
  la integración continua sobre Linux.

## [0.11.0] - 2026-12-20

### Añadido

- El sitio se ordena en seis pestañas, que son Inicio, Empezar, Día a
  día, Entender, Referencia y Extender. Suma una portada nueva, una página
  404 en español, metadatos para redes sociales y un glosario que se lee
  al pasar el cursor sobre cada término.
- «Empezar» ofrece cuatro caminos. Con Claude Code, la persona responde
  unas preguntas y ve el plan antes de que se escriba nada. Los otros son
  «Para usted, a mano», «Para su equipo» y «Sumarse a un equipo». Cada
  guía va por pasos, con la salida que debería ver.
- Páginas nuevas «Trabajar a diario», «Varias organizaciones»,
  «Conceptos», «Antes de adoptarlo» y «Contenido del pack».
- «Cómo funciona», antes «Arquitectura y orquestación», explica con dos
  diagramas de dónde sale cada regla y qué recorrido hace un cambio.
- Los dos tutoriales se unen en «Probar en una carpeta aparte», con pasos
  para Bash y PowerShell y un commit que rechaza el hook. «Repositorio de
  configuración a mano» pasa a la guía «Empezar sin el pack»; las
  direcciones de los tutoriales anteriores dejan de existir.
- Las dos distribuciones declaran en PyPI el sitio, la documentación,
  las incidencias y el changelog, y el pack, sus clasificadores.
- `--yes` y `-y` valen como `--si` en `apply` y `save`, y la pregunta
  `[s/N]` acepta también `y` y `yes`. La ayuda y los errores de uso de
  argparse salen en español: «uso», «argumentos», «opciones»,
  «argumentos desconocidos», «faltan argumentos» y «opción no válida».
- `devkit --help` agrupa los verbos en Empezar, A diario y Calidad, y la
  ayuda de cada verbo dice para qué sirve y trae ejemplos. `devkit` sin
  verbo muestra esa ayuda y sale con 0.
- El README del pack `estandar` dice para quién es, qué impone cada pieza
  y cómo reemplazarla o quitarla, y que los hooks necesitan `python` en
  el PATH. Una prueba ata sus conteos a los archivos del pack.
- El pack `estandar` declara `revisar_regla`: `check` avisa de historial
  en una regla (un ticket o una fecha), de títulos en mayúsculas y, en las
  reglas propias de un proyecto, de la prosa de más de 80 caracteres.
- Un pack puede sumar avisos propios a cada regla que valida `check` con
  la función opcional `revisar_regla(relativa, texto)`, documentada en
  «Contratos de packs y adaptadores».
- `check` sin objetivo o con `global` valida con el motor la base y la
  biblioteca de cada organización desde el central y sus packs: líneas,
  frontmatter, skills, referencias, nombres, frases repetidas y los hooks
  de `agents/claude/settings.json`. `devkit --central . check` lo hace en
  la CI sin `~/.claude` y sin scripts de un pack.
- `apply` respalda cada archivo que va a borrar o cambiar, también
  `settings.json`, en `respaldos/<fecha>/` junto a `machine.toml`, y dice
  dónde quedó. El plan avisa cuántos archivos borra. El primer
  `apply global` borraba sin respaldo las reglas, hooks y permisos propios.
- `doctor` muestra la versión del motor y cada pack instalado con su
  versión y si es editable, carga la configuración e informa si falla,
  avisa si `requirements.txt` del central fija otra versión del motor y
  muestra el `python` del PATH que llaman los hooks, con un aviso si falta
  o no responde, como el alias de Microsoft Store.
- `add` en la carpeta de un proyecto ya declarado, como tras `join`, solo
  anota esa carpeta en `machine.toml`; no hace falta editarlo a mano. Con
  `--perfil`, `--mas` o `--modo` se detiene: la declaración se edita en
  `devkit.toml`.
- `add --organizacion <nombre>` declara el proyecto en esa organización,
  con su biblioteca, sus perfiles y sus packs. Con más de un repositorio
  de configuración y sin la opción, `add` pregunta en una terminal y,
  fuera de ella, sale con 2 y lista las organizaciones. Declaraba en la
  principal sin preguntar. `detect --organizacion` propone con la
  biblioteca y los perfiles de esa organización.
- `--central` vale también después del verbo, como en
  `devkit status --central .`.
- La guía «Guardar sus preferencias personales» dice dónde van las reglas,
  skills, permisos y notas propias para que `apply` no los toque, qué
  carpetas son de devkit y cómo versionar una regla personal en una
  segunda organización sin que llegue a un proyecto compartido.
- «Para su equipo» muestra cómo proteger `main` con `gh api`, con PR
  obligatorio, squash, el check de la integración continua y sin borrar ni
  forzar la rama.
- `check` falla si `devkit.lock` no corresponde a los packs instalados,
  cuando `apply` cambiaría en él la huella de una pieza de un pack. El
  error pide correr `apply` y subir `devkit.lock` en el mismo PR de la
  versión, para que el `apply` de cada persona no lo deje cambiado sin
  commit y detenga el `git pull` siguiente.

### Cambiado

- El repositorio que crea `init` suma `agents` a `rutas`, así el subagente
  que nombra la skill `configuring-ai-setup` llega a `~/.claude`. Trae
  `.github/CODEOWNERS` con un marcador, y su CI corre en todo PR, también
  en uno que solo toca el README, sin guardar las credenciales del
  checkout. Dependabot agrupa las distribuciones de devkit con el prefijo
  `build(devkit)`.
- El README que crea `init` sigue al de un repositorio en uso, con pasos
  numerados, cómo mantener las reglas al día y cómo dar de alta un
  proyecto con `save --pr`. Pierde la insignia de agentes, ya no da por
  creada la carpeta `global/` y su sección «Licencia» declara los derechos
  reservados de la organización.
- En un repositorio sin `projects/_plantilla/CLAUDE.md`, `add` parte de la
  plantilla de `CLAUDE.md` que trae devkit y lo dice en una línea. El
  proyecto quedaba sin `CLAUDE.md` de partida.
- `check` cuenta los tokens con 2,25 bytes por token, medidos con
  `claude -p`, y su tope sube de 20 000 a 31 000 tokens. Salvo lo que carga
  entre 69 750 y 70 000 bytes, cada archivo queda del mismo lado del tope.
  La constante `CARACTERES_POR_TOKEN` del validador se llama
  `BYTES_POR_TOKEN`; un script que la lea cambia el nombre.
- «Resultados medidos» rotula cada cifra por su dueño (motor, pack o Claude
  Code), con columnas «Con la regla» y «Sin la regla», la fecha, la versión
  y el commit de cada medición. Las 600 sesiones se repiten con
  `claude-haiku-5-5` sin la configuración de usuario, más una muestra de un
  caso por regla con `claude-sonnet-5-5`. La salida por caso de las dos
  corridas queda versionada.
- El sitio se publica con cada versión estable, desde `release.yml`. Un
  push a `main` solo lo compila, y el sitio no enseña lo que PyPI aún no
  trae.
- `devkit test` no guarda las sesiones de `claude -p` en el historial.
- `pull` se llama `save`, sin alias: en git, `pull` trae lo del remoto, y
  este verbo hace lo contrario. Como `apply`, `save` muestra cada archivo
  que crea, cambia o borra en el repositorio de configuración, con una
  línea `ATENCIÓN` si borra, y escribe tras confirmar o con `--si`. Fuera
  de una terminal y sin `--si` no escribe y sale con 1. `save --pr` hace
  lo que hacía `pull --pr`. Para migrar:
  - En scripts y CI, `devkit pull` pasa a `devkit save --si`.
  - `devkit apply <proyecto>` renueva el `CLAUDE.local.md` de cada
    proyecto, que nombraba `devkit pull`.
- La ayuda, los mensajes y la documentación llaman «repositorio de
  configuración» al repositorio que crea `init`, y «principal» al primero
  que anota `join` en la máquina; «central» deja de ser un término
  público. `doctor` muestra ese repositorio en la línea `config` y si la
  configuración carga en la línea `carga`. La opción `--central`, la
  variable `DEVKIT_CENTRAL` y la clave `central` de `machine.toml` no
  cambian.
- El contrato de adaptadores pasa a la versión 2: `ejecutar` recibe el
  verbo de la CLI (`status`, `apply` o `save`) en lugar de `estado`,
  `guardar` o `restaurar`, y lee los proyectos en `configuracion["proyectos"]`,
  como en `devkit.toml`, no en `configuracion["projects"]`. Un adaptador
  propio cambia esas cadenas y declara `API_VERSION = 2`; con la 1, el
  motor lo rechaza y lo dice.
- `apply` informa «archivos aplicados»; decía «archivos restaurados»,
  también en el primer `apply`, que no restaura nada.
- El pack `abitech` se llama `estandar`, sin alias del nombre anterior; la
  distribución sigue siendo `abitechdev-devkit-pack`. `init` lo declara con
  ese nombre y su plantilla. Para migrar, cambie `paquetes = ["abitech"]`
  por `["estandar"]` en el `devkit.toml` de cada organización.
- El pack `estandar` pasa de CC BY 4.0 a Apache 2.0, la licencia del
  motor. Una sola licencia cubre reglas, skills y código, y Apache 2.0
  suma la concesión de patentes que CC BY no da al código de los hooks.
- La base y la biblioteca del pack `estandar` no nombran a ABItech:
  `tech/readme.md` y las plantillas de `preparing-repositories` piden
  `<titular>`, `<marca>`, `<vendor>` y `<dueño>` en lugar de «ABItech Perú»,
  `abitechdev` y `abitech-dev`. Una prueba del pack lo vigila.
- `agents/claude/settings.json` se combina por clave de primer nivel: cada
  clave de `claves_de_ajustes` sale de la primera capa que la trae, y
  `pull` la devuelve allí. Un central suma `enabledPlugins` sin copiar los
  permisos y hooks del pack; antes el archivo salía entero de una capa.
- El pack `estandar` y la plantilla de `init` ya no habilitan plugins de
  terceros (`frontend-design`, `ui-ux-pro-max`, `diagram-design`): el pack
  quita `enabledPlugins` y `extraKnownMarketplaces` de su `settings.json`
  y la plantilla los quita de `claves_de_ajustes`. Quien los quiera los
  declara en `agents/claude/settings.json` de su central.
- El plan de `plan` y `apply` nombra las claves de primer nivel de un
  `.json` que cambia, como `settings.json (permissions, hooks)`; solo
  decía `cambiar: settings.json`.
- El sdist de `abitechdev-devkit-pack` ya no incluye las pruebas.
- `check` avisa, sin dar error, de una regla del stack cuyos patrones aún
  no coinciden con ningún archivo del proyecto, y sugiere `menos` si no la
  usa. Un proyecto recién dado de alta fallaba con lo que propuso `detect`.
- `check` y los verbos que escriben revisan el `devkit.toml` de cada
  organización tal como está escrito, no solo el del central, y `[global]`
  no admite claves fuera del esquema. El `destino` de un proyecto, los
  `espejos` o `[organizaciones]` en un `devkit.toml` son un error que dice
  que van en `machine.toml`, y ya no se usan. Los errores nombran la ruta
  de su `devkit.toml`.
- `doctor` sin `machine.toml` dice que ningún proyecto tiene carpeta en
  esta máquina.
- Toda organización lleva su `[global]`. Sin él, `check` da
  `falta «global»` y solo se detienen los verbos sobre sus proyectos;
  antes sus proyectos tomaban la base de la principal.
- Una organización con `[global]` y sin `paquetes` ya no recibe los
  packs de la principal; declara en su `devkit.toml` los que usa.
- `check <proyecto>` valida con el motor y ya no necesita
  `skills/configuring-ai-setup/scripts/validate.py` en `~/.claude`: funciona
  con solo el motor instalado. Compara el proyecto con la base de su
  organización leída de sus capas, no con `~/.claude`, y no repite en cada
  proyecto los avisos de la base. De `~/.claude` valida las reglas
  personales y las de la base de su organización editadas allí sin
  guardar, también con `check global`; la base de otra organización solo
  cuenta en el costo. El costo de cada muestra sale como `costo al tocar
  <muestra>`.

### Eliminado

- La distribución `abitechdev-devkit-vscode` y su comando `devkit-vscode`.
  El repositorio entrega dos distribuciones, el motor y el pack. Los perfiles
  de VS Code dejan de ser parte del producto.
- El plugin y el marketplace de Claude Code del pack (`/plugin install
  abitech@abitech-devkit`). El pack llega por devkit, que trae también las
  reglas; quien lo usaba como plugin lo desinstala con `/plugin uninstall`.
- La skill `naming-repositories` y las reglas 5 y 6 de `core/01`, el
  estándar de nombres de repositorios y paquetes de ABItech, salen del
  pack `estandar` con sus casos de comportamiento. La plantilla de `init`
  deja de nombrarla. Un central que la usa quita
  `skills/naming-repositories` de `rutas` o la trae en su `global/`.
- Los scripts del README de un paquete publicado de `preparing-repositories`
  (`logo_paquete.py`, `plantilla_paquete.py`, `ejemplo_paquete.py` y
  `license-tabler.txt`) y la sección «Logo del paquete» de su
  `templates.md`. Generaban la identidad visual de ABItech y dependían del
  plugin `diagram-design`.
- `skills/configuring-ai-setup/scripts/validate.py` del pack `estandar`, sin
  salida de compatibilidad: lo hace `devkit check`. Para migrar:
  - Una CI que llama a `.../configuring-ai-setup/scripts/validate.py` por
    su ruta borra ese paso; `devkit --central . check` ya valida la base y
    la biblioteca.
  - `validate.py <raiz> --costo <archivo>` pasa a `devkit check
    <proyecto>`, con el archivo en `muestras` de `devkit.toml`.
  - `--base`, `--biblioteca` y `--tope` sobran: la base sale de las capas
    y el tope es de 20 000 tokens.
- `[organizaciones]` en `devkit.toml`. Cada máquina anota sus
  organizaciones en `machine.toml`, como ya hace `devkit join`.
- El aviso para un repositorio con `devkit.json`, que indicaba convertirlo
  con `uvx abitechdev-devkit==0.7.0 migrate`. Ahora recibe el error de que
  le falta `devkit.toml`.

### Corregido

- Si `gh` no puede abrir el PR, como cuando no tiene sesión, `save --pr`
  ya no incrusta su error en la línea de la rama. Lo resume en una línea
  propia que pide abrir el PR en el remoto.
- `plan`, `apply` y `save` listan los archivos en el mismo orden en
  Windows, Linux y macOS, alfabético sin distinguir mayúsculas.
- `check` antes del primer `apply` de un proyecto ya no dice que
  `devkit.lock` no corresponde a los packs instalados. Un proyecto sin
  huella aún no está desfasado. El resumen «N errores» cuenta también los
  errores de configuración que imprime antes.
- `save --pr` halla la rama principal aunque el remoto no la declare,
  como uno creado con `git init --bare` que deja su HEAD en `master`. Usa
  `origin/main`, `origin/master` o la rama que sigue la actual. Si no
  halla ninguna, da el `git remote set-head origin <rama>` que la fija.
- El hook `commit-msg` de git corre una copia del verificador junto a él,
  en `.git/hooks/devkit-commit-msg.py`. Reinstalar devkit con otro Python
  ya no hace fallar cada commit hasta el siguiente `apply`. `status` dice
  lo que `apply` cambiaría en el hook, como el plan.
- En una máquina sin `python` y con `python3`, como Ubuntu sin
  `python-is-python3`, `apply global` registra los hooks con `python3` y
  `save global` los guarda con `python`. Un proyecto compartido conserva
  `python`, y `doctor` avisa que sus hooks no correrán y cómo arreglarlo.
  En Linux, `doctor` ya no habla del alias de Microsoft Store.
- `save --pr` de una pieza de la `library/` del repositorio lleva en la
  rama su huella nueva en `devkit.lock`, así el `apply` del proyecto tras
  fusionar ya no deja el bloqueo cambiado sin commit.
- `save --pr` tras `add` deja la copia local del repositorio de
  configuración en su rama y sin los cambios que subió, así el `git pull`
  tras fusionar el PR ya no se detiene. Lo que difiere de la rama queda y
  se nombra. Sin `projects/_plantilla/`, `save --pr` ya no falla con una
  traza al no hallar la carpeta del proyecto.
- Los conteos concuerdan con el número: «1 archivo aplicado», «1
  diferencia», «1 cambio», «1 error». El hook `check_config_drift.py`
  reconoce «1 diferencia», y una prueba pasa la salida real de `status`
  por sus expresiones.
- `check` revisa la configuración una vez y recorre la biblioteca un
  número fijo de veces, sea cual sea el número de proyectos. La revisaba
  una vez más por proyecto, y con 40 proyectos tardaba unos 30 segundos.
- Un compartido excluye con `claudeMdExcludes` la regla de la base que
  `rutas` nombra por archivo, como `rules/core/00-ejemplo.md` de `init`
  sin packs; el patrón terminaba en `/**` y Claude Code la cargaba dos
  veces.
- `test` busca el probador de casos en la base de la organización, en el
  central o en sus packs, y no en `~/.claude`. Sin probador sale con 2 y un
  mensaje que no nombra un pack; salía con 1. Sin casos o sin `claude` en
  el PATH también sale con 2 y dice qué falta, sin traza. Sin sesión de
  `claude`, el probador del pack `estandar` sale con 2 y lo dice, en lugar
  de dar por fallidos todos los casos.
- `check` de un proyecto compartido de una organización secundaria ya no
  avisa «la copia del proyecto difiere de la global» cuando su copia es la
  de su organización; la comparaba con `~/.claude`, que reúne las de todas.
- Una organización de `machine.toml` con el nombre de la principal es un
  error; la reemplazaba sin aviso.
- Una ruta relativa en `[organizaciones]` de `machine.toml` parte de la
  carpeta actual, como `central` y `[destinos]`; partía del central.
- `status` de un proyecto, y con él el aviso al abrir sesión, consulta
  `origin` solo en el repositorio de su organización; avisaba de cambios
  sin traer en el de otra.
- Con `--central` en una organización secundaria, el aviso «destinos de
  proyectos que no existen» ya no nombra los proyectos de la principal.
- Con varias organizaciones, cada proyecto se resuelve con la suya: su
  `global/`, su `library/`, sus `profiles/`, sus `paquetes` y su
  `[global]`, igual que en su CI. El compartido de una organización
  copiaba también la base de la otra, con sus reemplazos, y un perfil, una
  pieza de la biblioteca o un pack de una organización secundaria daban
  «el perfil no existe». `~/.claude` sigue reuniendo las bases de todas,
  ahora también con los packs de cada una: primero la principal con sus
  packs, después cada organización con los suyos. Un error
  en la configuración de una organización ya no detiene los verbos sobre
  un proyecto de otra.
- `add` en un proyecto con `CLAUDE.md` o `.claude/` propios guarda esa
  configuración en el repositorio; la plantilla solo da el `CLAUDE.md` que
  el proyecto no trae. El primer `apply` pisaba el `CLAUDE.md` del
  proyecto con la plantilla y borraba sus reglas propias.
- `apply global` crea la carpeta de `[global]` si falta, como `~/.claude`
  antes de abrir Claude Code; decía «se omite» y salía con 0. Un proyecto
  nombrado sin carpeta o un espejo que no existe salen con 2 y dicen qué
  ruta corregir; `pull global` no mira los espejos, que no lee. En `todo`
  se siguen omitiendo con aviso.
- `status global` informa las claves de `settings.json` que difieren del
  repositorio. Decía «sin diferencias» mientras `plan` anunciaba cambiar
  `settings.json`.
- Un TOML o un JSON mal escrito, una regla con el frontmatter sin cerrar o
  dos reglas con el mismo nombre en `library/tech/` dan un error con el
  archivo y la línea, sin traza de Python. Una ruta de Windows con `\` en
  `machine.toml` sugiere usar barras `/`.
- `devkit.toml`, `machine.toml` o un JSON con BOM, como el UTF-8 que
  escribe PowerShell 5.1, se leen; daban «mal escrito en la línea 1,
  columna 1».
- Una regla cuyo frontmatter cierra con `---` en la última línea, sin
  salto, se lee; decía que el frontmatter no cierra.
- Ctrl+C, también en la pregunta de `apply`, sale con 130 sin traza.
- `global`, `todo` y `.` quedan reservados: `add` los rechaza y pide
  `--nombre`, y `check` marca como error un proyecto con ese nombre. Una
  carpeta llamada `global` redirigía la base global a ese proyecto. El
  nombre de un proyecto lleva solo letras, números, guion y guion bajo.
- `detect` y `add` proponen también las reglas que exige el catálogo, como
  `tanstack-query` para `react`, y `add` no escribe una entrada que `check`
  rechazaría: lista todo lo que falta y el `--perfil` y `--mas` con que
  repetir.
- `join` y el error «no tiene destino en esta máquina» indican correr
  `devkit add` en la carpeta del proyecto, en lugar de editar
  `machine.toml` a mano.
- `init` sin el pack `estandar` crea un repositorio que funciona con solo el
  motor: `paquetes` con los packs instalados y una regla de ejemplo en
  `global/`, sin `paths` como toda regla de `rules/core/`, con la que el
  primer `check` sale sin avisos. Mira los packs antes de escribir; fallaba con «Pack sin
  instalar» tras dejar el repositorio y `machine.toml` a medias.

## [0.10.6] - 2026-12-18

### Cambiado

- La skill `adding-projects` propone el alta como PR con git, desde una
  rama del repositorio de configuración. Con `devkit pull --pr`, la copia
  local quedaba con los mismos cambios y el `git pull` tras el merge se
  detenía.

## [0.10.5] - 2026-12-18

### Corregido

- `devkit pull <proyecto> --pr` lleva a la rama la tabla del proyecto en
  `devkit.toml` y su huella en `devkit.lock`. Tras `devkit add`, el PR
  subía sus archivos sin declararlo.

## [0.10.4] - 2026-12-17

### Añadido

- `devkit status` avisa si un repositorio de configuración tiene commits
  en `origin` sin traer y pide el `git pull`; sale con 1. El hook de
  inicio de Claude Code muestra el mismo aviso. Sin red o sin remoto, la
  consulta se omite.

## [0.10.3] - 2026-12-17

### Corregido

- `devkit detect` propone `python-package` solo si un workflow publica el
  paquete (`gh-action-pypi-publish` o `uv publish`). Antes bastaba
  `[build-system]` en `pyproject.toml`, que también tiene un CLI que no
  se publica.

## [0.10.2] - 2026-12-17

### Corregido

- En un proyecto compartido, `devkit apply` excluye de git
  `.claude/settings.local.json`, que lleva rutas de la máquina. Antes
  quedaba listo para entrar en un commit si el `.gitignore` del proyecto
  no lo excluía.

## [0.10.1] - 2026-12-17

### Cambiado

- `devkit init` declara la skill `adding-projects` en `rutas_personales`.
  Se queda en `~/.claude` y los proyectos compartidos no la copian.

## [0.10.0] - 2026-12-17

### Añadido

- `devkit detect [ruta]` lista las reglas de la biblioteca que corresponden
  a un proyecto y propone su entrada de `devkit.toml`, con el perfil que
  mejor las cubre. Cada regla declara sus señales con `detectar` en
  `catalog.json`.
- `devkit add [ruta]` declara un proyecto en `devkit.toml` con lo que
  propone `detect`, o con `--perfil` y `--mas`, copia la plantilla de
  `CLAUDE.md` y anota su carpeta en `machine.toml`.
- El pack trae señales `detectar` para las reglas de stack de su
  biblioteca y la skill `adding-projects`, que da de alta un proyecto con
  el usuario. `devkit init` la incluye en la base global.
- Al abrir sesión en un repositorio git que no figura en la configuración,
  el hook de inicio sugiere darlo de alta.

### Corregido

- `devkit check` busca las reglas citadas en el destino global de la
  máquina. Antes las buscaba en `~/.claude` aunque `machine.toml` llevara
  la base a otra carpeta.

## [0.9.1] - 2026-12-17

### Corregido

- Una regla en el `global/` del central o de una organización reemplaza
  solo esa regla del pack. Antes tapaba toda la carpeta, y `apply` borraba
  las demás reglas del pack.

## [0.9.0] - 2026-12-17

### Añadido

- `devkit join` suma otra organización a una máquina que ya tiene
  repositorio principal. La anota en `[organizaciones]` de `machine.toml`,
  con el nombre de su carpeta sin `-devkit-config`.
- `devkit init <ruta>` crea el repositorio de configuración de una
  organización nueva, listo para `devkit --central . check` y su CI.

### Corregido

- Una organización de `machine.toml` cuya carpeta es la del repositorio
  principal ya no se carga dos veces, y `devkit --central <organización>`
  ya no falla con «Proyecto repetido» en una máquina que la lista.

## [0.8.0] - 2026-12-17

### Eliminado

- `devkit.json`, los `devkit.lock.json` y el verbo `migrate`. Un repositorio
  que aún tenga `devkit.json` recibe un error que indica convertirlo con
  `uvx abitechdev-devkit==0.7.0 migrate`, la última versión que lo lee.
- La regla `core/06` ya no carga al tocar `devkit.json`.
- Las marcas de `sync.py`. Un `AGENTS.md` o un hook `commit-msg` que aún
  las lleve se trata como del proyecto y `apply` no lo reemplaza.
- Los alias en español de los verbos (`estado`, `planificar`, `restaurar`,
  `guardar`, `validar`, `probar` y `unir`). Se usan los verbos en inglés.

## [0.7.0] - 2026-12-16

### Añadido

- `check` sin objetivo revisa la configuración de los proyectos sin destino
  en esta máquina, y marca como error el `destino` de un proyecto o los
  `espejos` de `[global]` en un `devkit.toml` versionado. Una organización
  con `[global]` y `paquetes` se valida sola con `devkit --central . check`,
  sin leer el central.
- El adaptador `agents-md` valida en `check` que el `AGENTS.md` de cada
  proyecto quepa en los 32 KiB que lee Codex.

### Cambiado

- `devkit` sale con 2 ante un error (`devkit.toml` inválido, destino
  desconocido, central sin encontrar, fallo de `pull --pr` o de `join`) y
  deja el 1 para «hay diferencias» o «hay hallazgos». El motivo va a stderr.
- `apply` instala el hook `commit-msg` de git solo si `[global]` declara
  `verificador_de_commits`, como `"hooks/check_commit_message.py"`. El
  motor ya no supone el nombre del verificador de abitech.
- `check` y `test` corren el `validar` y el `probar` de cada agente activo,
  dos funciones opcionales del contrato de adaptadores; `test` sin un
  agente que sepa probar sale con 2.
- Para quien importa el motor: `config.cargar(central, maquina)` recibe el
  central y deja en la configuración su `Contexto` (central, organizaciones
  y packs). `fijar_raiz()` y las rutas globales de `config` ya no existen.

### Corregido

- `apply`, `pull` y `join` escriben cada archivo en un temporal y lo ponen
  en su lugar de una vez. Quien lo lee a la vez, como Claude Code con
  `settings.json`, ve el anterior o el nuevo, nunca uno a medias; si el
  disco falla, el anterior queda entero.
- El aviso de desfase al abrir sesión detecta también las diferencias de
  `AGENTS.md` (`proyecto (agents-md): N diferencias`).
- `pull --pr` de un proyecto del central propone también lo editado en una
  regla o una skill de la biblioteca, guardado en su familia dentro de la
  rama.

## [0.6.0] - 2026-12-15

### Cambiado

- El central suma las `rutas`, `rutas_personales` y `plugins_personales`
  del `[global]` de cada organización presente. Así no nombra una skill que
  solo trae una organización ni propone borrarla donde esa organización no
  está.

### Corregido

- El hook de comentarios acepta `TODO(TICKET-123): acción`, las directivas
  de herramientas (`# type: ignore`, `// eslint-disable…`, `# -*- coding`)
  y el selector `*` de CSS fuera de un `/* */`; una muletilla se busca como
  palabra entera, así «incorrectamente» no cuenta como «correctamente».
- El hook de commits acepta `feat(api)!:` y el pie `Signed-off-by`, y
  revisa `git -C <ruta> commit` y el commit en un comando de varias líneas.
- El hook `commit-msg` que instala `apply` queda ejecutable y usa `python3`
  si no hay `python`: en Linux y macOS git lo ignoraba.
- `status`, `plan`, `apply` y `pull` validan `devkit.toml` contra el esquema
  antes de escribir: un `modo` mal escrito ya no se aplica como privado y un
  perfil que no existe se informa sin traza. `check` informa una tabla
  desconocida en la raíz.
- `pull` no escribe dentro de un pack instalado desde PyPI: lo editado se
  perdía al actualizarlo. Con el pack editable guarda como siempre.

## [0.5.1] - 2026-12-15

### Corregido

- `plan` y `apply` dicen que omiten un destino que no existe, como
  `status`, en lugar de «sin cambios».

## [0.5.0] - 2026-12-15

### Añadido

- `devkit join <ruta>` anota en `machine.toml` el repositorio clonado como
  central y dice qué proyectos esperan su carpeta.
- El `global/` de cada organización es capa de la base, entre el central
  y los packs: una skill de una organización vive en su repositorio.

### Cambiado

- Un repositorio es central si su `devkit.toml` tiene `[global]`, aunque
  no tenga carpeta `global/`. Así uno de organización funciona solo, con
  la base de su pack.

## [0.4.0] - 2026-12-15

### Añadido

- `devkit pull <proyecto> --pr` guarda lo editado en una rama nueva sacada
  de la rama principal y abre su PR, sin tocar la rama en uso.

## [0.3.0] - 2026-12-14

### Añadido

- El objetivo `.` de cada verbo es el proyecto de la carpeta actual.
- Hook `check_config_drift.py` del pack: al abrir una sesión avisa si el
  proyecto difiere de su configuración guardada.
- Guía «Verificar una versión», con la atestación de PyPI, la procedencia
  de GitHub y el SBOM.

### Cambiado

- La publicación sube a PyPI al unir el PR de versión, sin aprobación
  aparte, y crea la etiqueta y el release solo si la subida terminó bien.
- `release.yml` comprueba también la versión del `plugin.json` del pack.
- El sitio de documentación tiene portada con instalación, ciclo de
  trabajo y tarjetas, pestañas de navegación y los colores de la marca.

## [0.2.0] - 2026-12-14

### Cambiado

- Las tres distribuciones se instalan desde PyPI: `uv tool install
  abitechdev-devkit`, con `--with abitechdev-devkit-pack` para el pack, y
  `uv tool install abitechdev-devkit-vscode`.

### Corregido

- Al pasar un proyecto a compartido, `apply` quita de `.git/info/exclude`
  lo que ahora se versiona: `CLAUDE.md`, `.claude/`, `AGENTS.md` y `.agents/`.
- `check` y `test` explican qué falta cuando la base no tiene la skill
  `configuring-ai-setup`; antes fallaban sin mensaje.
- `status`, `plan`, `apply` y `pull` se detienen sin escribir si `mas` o
  `menos` nombran algo que no está en la biblioteca, como `tech/python`.
- `check` muestra los errores que no son de un proyecto: reglas sin
  familia, catálogo y perfiles.

## [0.2.0a11] - 2026-12-14

### Añadido

- Cada release sube las tres distribuciones a TestPyPI y, tras aprobar el
  ambiente `pypi`, a PyPI, con *trusted publishing*.
- Cada release adjunta el SBOM en CycloneDX y una atestación de
  procedencia de sus distribuciones, que se comprueba con
  `gh attestation verify <archivo> -R abitech-dev/abitech-devkit-cli`.
- Análisis semanal de OpenSSF Scorecard, con su insignia en el README.
- Sitio de documentación en https://abitech-dev.github.io/abitech-devkit-cli/,
  con un tutorial, guías, referencia y explicación.

### Corregido

- `apply` ya no instala el hook `commit-msg` cuando ni el central ni un
  pack traen `hooks/check_commit_message.py`; antes bloqueaba todo commit.

## [0.2.0a10] - 2026-12-12

### Añadido

- `rutas_personales` en `[global]` de `devkit.toml`: rutas de la base que
  se instalan en `~/.claude` y no se copian a los proyectos compartidos.

### Cambiado

- El adaptador `codex` pasa a llamarse `agents-md`, porque `AGENTS.md` y
  `.agents/skills` los leen también Cursor, Copilot, Gemini CLI, opencode,
  Zed y Amp. En `devkit.toml`, `agentes = ["codex"]` pasa a `"agents-md"`.

## [0.2.0a9] - 2026-12-12

### Añadido

- El pack también es el plugin `abitech` de Claude Code, con sus 9 skills,
  el subagente y los hooks, en el marketplace `abitech-devkit` de este
  repositorio. Las reglas siguen llegando con devkit.

## [0.2.0a8] - 2026-12-11

### Añadido

- Distribución `abitechdev-devkit-pack` (CC BY 4.0), registrada como pack
  `abitech`, con la base, la biblioteca, los perfiles y los ajustes de Claude
  Code en español. La integración continua corre sus pruebas y su validador.

## [0.2.0a7] - 2026-12-11

### Añadido

- Packs de contenido en el grupo de *entry points* `devkit.packs`, con
  `api_version`. `paquetes` en `devkit.toml` dice cuáles se usan. Las
  carpetas del central van por encima del pack, por ruta de la base y por
  pieza de la biblioteca y de los perfiles. Una regla nueva de un proyecto
  se guarda en el central.

## [0.2.0a6] - 2026-12-11

### Cambiado

- El adaptador `codex` traduce el modelo neutro (`modelo.py`: `Regla`,
  `Skill` y `Modelo`) en lugar de leer la biblioteca y los proyectos por su
  cuenta. Genera los mismos archivos.

## [0.2.0a5] - 2026-12-11

### Añadido

- JSON Schema 2020-12 de `devkit.toml`, `devkit.lock`, perfiles y catálogo,
  dentro del paquete. `devkit check` los aplica con un validador sin
  dependencias y señala la ruta de cada dato que falla.

## [0.2.0a4] - 2026-12-11

### Añadido

- `devkit.toml` reemplaza a `devkit.json`, con `[proyectos.<nombre>]`, y un
  `devkit.lock` por repositorio reemplaza los `devkit.lock.json` de cada
  proyecto.
- `devkit migrate` (alias `migrar`) convierte el central y cada organización.
  Muestra antes qué archivos crea y borra, y pide confirmación o `--si`.

### Obsoleto

- `devkit.json` y `devkit.lock.json` se siguen leyendo, con un aviso que pide
  migrar.

### Corregido

- Los avisos de stderr salen en UTF-8 también en Windows.

## [0.2.0a3] - 2026-12-04

### Cambiado

- `devkit apply` muestra el plan antes de escribir y pide confirmación si
  hay cambios. Sin terminal, como en una sesión de IA, solo aplica con
  `--si`. Sin cambios no pregunta ni escribe.
- El bloque de `CLAUDE.local.md` nombra `devkit plan` y `devkit apply --si`;
  el primer `apply` tras actualizar lo reescribe en cada proyecto.

## [0.2.0a2] - 2026-12-04

### Añadido

- Los adaptadores se descubren por *entry points* del grupo
  `devkit.adaptadores`. El motor rechaza uno de otra `API_VERSION`, sin el
  contrato completo o con capacidades desconocidas, y dos paquetes que
  registran el mismo agente.

### Cambiado

- `devkit plan` no recorre las carpetas para quitar las vacías, algo que la
  simulación no hace; tarda lo mismo que `status`.

## [0.2.0a1] - 2026-12-04

### Añadido

- `devkit plan` muestra qué archivos crearía, cambiaría o borraría `apply`
  en cada destino, sin escribir nada.
- Contrato de adaptador con `NOMBRE`, `API_VERSION` y `CAPACIDADES`; el plan
  y `apply` avisan lo que un agente no carga, como los hooks en Codex.

## [0.1.0a2] - 2026-12-04

### Cambiado

- Un proyecto sin destino en la máquina sigue en la configuración, para que
  la validación de un repositorio central lo revise; los verbos que
  sincronizan lo omiten.

### Corregido

- `devkit-vscode --help` muestra la ayuda en lugar de instalar los perfiles,
  y un argumento desconocido termina con error sin tocar nada.

## [0.1.0a1] - 2026-12-04

### Añadido

- Comando `devkit` con `status`, `apply`, `pull`, `check`, `test` y
  `doctor`, y alias en español.
- `machine.toml` con el repositorio central, las organizaciones, los
  destinos y los espejos de la máquina.
- Distribución `abitechdev-devkit-vscode` con el comando `devkit-vscode`.

### Cambiado

- `CLAUDE.local.md` nombra el comando `devkit` en lugar de `sync.py`.
- El hook `commit-msg` y el `AGENTS.md` generados llevan la marca de
  `devkit`; los de la versión anterior se reconocen y se actualizan.

[Sin publicar]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.12.2...HEAD
[0.12.2]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.12.1...v0.12.2
[0.12.1]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.12.0...v0.12.1
[0.12.0]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.11.1...v0.12.0
[0.11.1]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.11.0...v0.11.1
[0.11.0]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.10.6...v0.11.0
[0.10.6]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.10.5...v0.10.6
[0.10.5]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.10.4...v0.10.5
[0.10.4]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.10.3...v0.10.4
[0.10.3]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.10.2...v0.10.3
[0.10.2]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.10.1...v0.10.2
[0.10.1]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.10.0...v0.10.1
[0.10.0]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.9.1...v0.10.0
[0.9.1]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.9.0...v0.9.1
[0.9.0]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.8.0...v0.9.0
[0.8.0]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.7.0...v0.8.0
[0.7.0]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.5.1...v0.6.0
[0.5.1]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.2.0a11...v0.2.0
[0.2.0a11]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.2.0a10...v0.2.0a11
[0.2.0a10]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.2.0a9...v0.2.0a10
[0.2.0a9]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.2.0a8...v0.2.0a9
[0.2.0a8]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.2.0a7...v0.2.0a8
[0.2.0a7]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.2.0a6...v0.2.0a7
[0.2.0a6]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.2.0a5...v0.2.0a6
[0.2.0a5]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.2.0a4...v0.2.0a5
[0.2.0a4]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.2.0a3...v0.2.0a4
[0.2.0a3]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.2.0a2...v0.2.0a3
[0.2.0a2]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.2.0a1...v0.2.0a2
[0.2.0a1]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.1.0a2...v0.2.0a1
[0.1.0a2]: https://github.com/abitech-dev/abitech-devkit-cli/compare/v0.1.0a1...v0.1.0a2
[0.1.0a1]: https://github.com/abitech-dev/abitech-devkit-cli/releases/tag/v0.1.0a1
