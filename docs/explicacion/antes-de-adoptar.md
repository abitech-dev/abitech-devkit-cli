# Antes de adoptarlo

Para quien decide si un equipo, o uno mismo, adopta `devkit`. Reúne lo que
conviene saber antes del primer `devkit apply`, como quién decide cada
cambio, qué escribe en cada máquina, qué trae el pack, qué cuesta y cómo se
retira.

## Quién decide qué

El repositorio de configuración es suyo. Vive en el servidor de git del
equipo o solo en su disco, y `devkit` no consulta ningún servicio propio.

- Las reglas cambian por PR, como cualquier código. Un archivo
  `CODEOWNERS` fija quién aprueba.
- La integración continua que crea `devkit init` busca secretos con
  Gitleaks y corre `devkit --central . check` en cada PR.
- `requirements.txt` fija la versión del motor y del pack. Dependabot abre
  un PR cuando sale una nueva, y nadie la recibe hasta que se fusiona.

## Qué escribe en cada máquina

La tabla usa las palabras que imprime `devkit plan`.

| Lugar | Qué hace `apply` |
| --- | --- |
| `~/.claude/rules/core`, `rules/tech`, `hooks` y las skills que nombra `rutas` | crear, cambiar y borrar hasta dejar una copia exacta de la base |
| Las claves `permissions` y `hooks` de `~/.claude/settings.json` | cambiar cada clave entera por la de la base; las demás claves no las toca |
| `~/.claude/CLAUDE.md` y todo lo que esté fuera de `rutas` | no toca |
| `CLAUDE.md`, `.claude/` y `CLAUDE.local.md` de cada proyecto | crear y cambiar; en `CLAUDE.local.md` solo escribe entre sus marcas |
| `.git/hooks/commit-msg` y `.git/info/exclude` del proyecto | crear el hook, si no hay uno propio, y excluir de git lo que el modo privado no versiona |
| `~/.config/devkit/` | `machine.toml` con las rutas de la máquina, y `respaldos/` |

Antes de borrar o cambiar un archivo, `apply` lo copia a
`~/.config/devkit/respaldos/<fecha>/` y dice dónde quedó. El plan cierra
con una línea `ATENCIÓN` cuando va a borrar algo.

!!! warning "Si ya usa Claude Code"

    Corra `devkit plan global` antes del primer `apply` y lea qué borra.
    Lo propio que esté bajo `rules/core`, `rules/tech` o `hooks` sale de
    `~/.claude`, y queda en el respaldo. La guía
    [Guardar sus preferencias personales](../guias/mis-preferencias.md)
    dice dónde ponerlo para que `apply` no lo toque.

## Qué trae el pack `estandar`

El pack es opcional y no nombra a ninguna empresa. Trae opiniones, y cada
una se cambia desde el repositorio de configuración, sin tocar el pack.

- Reglas, mensajes y commits en español.
- Commits con Conventional Commits, ámbito obligatorio y asunto de hasta
  50 caracteres. El hook `commit-msg` de git rechaza el que no cumple, lo
  escriba una persona o un agente.
- Hooks de Claude Code que corren en toda la máquina. Revisan los
  comentarios nuevos y los mensajes de commit, dan formato al archivo
  editado y avisan al abrir sesión si la configuración está desfasada.
- Permisos que piden confirmación antes de comandos destructivos y niegan
  leer claves privadas.

El detalle de cada pieza y la forma de cambiarla figuran en
[Contenido del pack](../referencia/contenido-del-pack.md).

## Cadena de suministro

- El motor no tiene dependencias (`dependencies = []`) y corre con
  Python 3.11 o superior. Motor y pack se publican con licencia
  Apache 2.0.
- Las versiones salen solo de la integración continua, con atestación de
  PyPI (PEP 740), procedencia SLSA y un SBOM CycloneDX. La guía
  [Verificar una versión](../guias/verificar-una-version.md) dice cómo
  comprobarlas.

## Cuánto cuesta

`devkit` no tiene licencia de pago ni servicio. Lo que sí cuesta es
contexto del agente.

- Con el pack, las reglas ocupan unos 8k tokens fijos en toda sesión y
  unos 16k al tocar un archivo, según
  [Resultados medidos](resultados.md#claude-code). `devkit check` falla si
  un archivo de muestra pasa de 31k.
- `devkit test` abre sesiones de Claude Code con la cuenta de quien lo
  corre, y cada sesión se cobra. `check` no abre ninguna.

## Madurez

Es una versión 0.x en alfa. Los comandos y las claves de `devkit.toml`
pueden cambiar entre versiones menores, y cada cambio figura en el
[CHANGELOG](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md).
Sus autores lo usan en 24 proyectos de 3 repositorios de configuración.
No hay todavía uso medido fuera de ese grupo.

## Cómo se retira

`devkit` no tiene un verbo para deshacer lo escrito. Se retira a mano,
borrando lo que escribió.

| Lugar | Qué borrar |
| --- | --- |
| `~/.claude` | las carpetas de `rutas` y las claves `permissions` y `hooks` de `settings.json` |
| Cada proyecto | `CLAUDE.md` y `.claude/` si es privado, `CLAUDE.local.md` y `.git/hooks/commit-msg` |
| `.git/info/exclude` de cada proyecto | las líneas que agregó, como `/CLAUDE.md` y `/.claude/` |
| Con `agents-md` | `AGENTS.md` y `.agents/` del proyecto, `~/.codex/AGENTS.md` y `~/.agents/skills/` |
| La máquina | `~/.config/devkit/`, con `machine.toml` y los respaldos |

Después, `uv tool uninstall abitechdev-devkit` quita el comando. En un
proyecto compartido, lo versionado sale con un commit del proyecto.

## Cuándo no le conviene

- Tiene un solo proyecto y usa solo Claude Code. Las reglas en
  `.claude/rules/` con `paths` cubren ese caso sin otra herramienta.
- Solo necesita repartir skills y hooks de Claude Code. Un plugin de
  Claude Code lo hace sin `devkit`. Lo que un plugin no lleva son reglas
  con `paths`.
- Su equipo usa solo Cursor o Copilot. Esos agentes reciben las reglas
  como índice en `AGENTS.md`, sin carga por ruta ni hooks, y nadie lo ha
  medido.
- Su equipo no lee español. Los mensajes del comando, las claves de
  `devkit.toml` y las reglas del pack no tienen versión en inglés.
