# Antes de adoptarlo

Las dudas más comunes antes de instalar devkit, con respuestas cortas.

<div class="dk-ventajas dk-ventajas--cuatro" markdown>
<div class="dk-ventaja" markdown>
:material-shield-check-outline:{ .dk-ventaja__icono }

<p class="dk-ventaja__titulo">Seguro</p>

Muestra cada cambio antes de hacerlo y guarda un respaldo.
</div>
<div class="dk-ventaja" markdown>
:material-currency-usd-off:{ .dk-ventaja__icono }

<p class="dk-ventaja__titulo">Gratis y libre</p>

Sin pago y sin servicio externo, con licencia Apache 2.0.
</div>
<div class="dk-ventaja" markdown>
:material-source-branch:{ .dk-ventaja__icono }

<p class="dk-ventaja__titulo">Sus reglas, en su git</p>

Usted decide qué cambia y cuándo llega a cada máquina.
</div>
<div class="dk-ventaja" markdown>
:material-delete-outline:{ .dk-ventaja__icono }

<p class="dk-ventaja__titulo">Se retira a mano</p>

Todo lo que escribe son archivos de texto, y esta página dice cuáles borrar.
</div>
</div>

## ¿Qué cambia en mi máquina?

- Copia las reglas comunes a `~/.claude`, la carpeta que lee Claude Code.
- En cada proyecto que usted suma, escribe `CLAUDE.md` y `.claude/`.
- Antes de escribir, muestra el plan y espera su sí.
- Guarda un respaldo de cada archivo que cambia o borra.

??? detalle "Archivo por archivo"

    La tabla usa las palabras que imprime `devkit plan`.

    | Lugar | Qué hace `apply` |
    | --- | --- |
    | `~/.claude/rules/core`, `rules/tech`, `hooks` y las skills que nombra `rutas` | crear, cambiar y borrar hasta dejar una copia exacta de la base |
    | Las claves `permissions` y `hooks` de `~/.claude/settings.json` | cambiar cada clave entera por la de la base; las demás claves no las toca |
    | `~/.claude/CLAUDE.md` y todo lo que esté fuera de `rutas` | no toca |
    | `CLAUDE.md`, `.claude/` y `CLAUDE.local.md` de cada proyecto | crear y cambiar; en `CLAUDE.local.md` solo escribe entre sus marcas |
    | `.git/hooks/commit-msg`, `.git/hooks/devkit-commit-msg.py` y `.git/info/exclude` del proyecto | crear el hook y la copia del script que corre, si no hay un hook propio, y excluir de git lo que el modo privado no versiona |
    | `~/.config/devkit/` | `machine.toml` con las rutas de la máquina, y `respaldos/` |

    Antes de borrar o cambiar un archivo, `apply` lo copia a
    `~/.config/devkit/respaldos/<fecha>/` y dice dónde quedó. El plan
    cierra con una línea `ATENCIÓN` cuando va a borrar algo.

## ¿Pierdo lo que ya tengo en `~/.claude`?

Lo suyo fuera de las carpetas de devkit no se toca. Lo que haya dentro de
ellas se reemplaza por la base, y el original queda en el respaldo.

- `devkit plan global` nombra antes cada archivo que cambiaría o borraría.
- Su `~/.claude/CLAUDE.md` y las reglas fuera de las carpetas de devkit no
  se tocan.
- Sus reglas propias van en una carpeta como `~/.claude/rules/mias/`, que
  devkit no toca. Lo explica
  [Guardar sus preferencias personales](../guias/mis-preferencias.md).

## ¿Quién decide qué reglas se usan?

Usted o su equipo, en su propio repositorio de git.

- Las reglas cambian por PR, como cualquier código.
- Cada máquina usa la versión de devkit que fija el repositorio.
- Una versión nueva llega solo cuando alguien fusiona su PR.

??? detalle "Detalle"

    - El repositorio de configuración vive en el servidor de git del equipo
      o solo en su disco. devkit no depende de ningún servicio externo.
    - Un archivo `CODEOWNERS` fija quién aprueba los cambios de reglas.
    - La integración continua que crea `devkit init` busca secretos con
      Gitleaks y corre `devkit --central . check` en cada PR.
    - `requirements.txt` fija la versión del motor y del pack. Dependabot
      abre un PR cuando sale una nueva.
    - `save --pr` usa `gh` solo si quien lo pide lo tiene instalado.

## ¿Qué reglas trae?

El pack `estandar` es opcional y no nombra a ninguna empresa.

- Reglas, mensajes y commits en español.
- Mensajes de commit con un formato fijo. Un hook rechaza el que no lo
  cumple, sea de una persona o de un agente.
- Revisión automática de comentarios y formato del archivo editado.
- Confirmación antes de comandos destructivos y bloqueo de claves
  privadas.

Cada regla se cambia desde su repositorio de configuración, sin tocar el
pack. El detalle está en
[Contenido del pack](../referencia/contenido-del-pack.md).

## ¿Cuánto cuesta?

Nada. No hay licencia de pago ni servicio.

- Las reglas ocupan unos 8k tokens fijos del contexto del agente, según
  [Resultados medidos](resultados.md#cuánto-contexto-ocupan).
- `devkit check` falla si un archivo de
  [`muestras`](../referencia/devkit-toml.md#proyectos) pasa de 31k
  tokens.
- `devkit test` abre sesiones de Claude Code con su cuenta, y esas se
  cobran. `check` no abre ninguna.

## ¿Es confiable?

- El código es abierto, en GitHub, con licencia Apache 2.0.
- El motor no tiene dependencias y corre con Python 3.11 o superior.
- Cada versión sale de la integración continua y se puede verificar.

??? detalle "Detalle"

    - El `pyproject.toml` del motor declara `dependencies = []`.
    - Las versiones se publican en PyPI con atestación (PEP 740),
      procedencia SLSA y un SBOM CycloneDX.
    - La guía [Verificar una versión](../guias/verificar-una-version.md)
      dice cómo comprobarlas.

## ¿Está maduro?

- Es una versión 0.x. Los comandos y las claves de `devkit.toml` pueden
  cambiar entre versiones menores.
- Cada cambio figura en el
  [CHANGELOG](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md).
- Sus autores lo usan en 24 proyectos de 3 repositorios de configuración.
  Aún no hay uso medido fuera de ese grupo.

## ¿Y si quiero dejarlo?

devkit no tiene un comando para deshacer lo escrito. Se retira a mano, en
tres pasos.

1. Quite el comando con `uv tool uninstall abitechdev-devkit`.
2. Borre `~/.config/devkit/`, con `machine.toml` y los respaldos.
3. Borre lo que escribió en `~/.claude` y en cada proyecto.

??? detalle "Qué borrar en cada lugar"

    | Lugar | Qué borrar |
    | --- | --- |
    | `~/.claude` | las carpetas de `rutas` y las claves `permissions` y `hooks` de `settings.json` |
    | Cada proyecto | `CLAUDE.md` y `.claude/` si es privado, `CLAUDE.local.md`, `.git/hooks/commit-msg` y `.git/hooks/devkit-commit-msg.py` |
    | `.git/info/exclude` de cada proyecto | las líneas que agregó, como `/CLAUDE.md` y `/.claude/` |
    | Con `agents-md` | `AGENTS.md` y `.agents/` del proyecto, `~/.codex/AGENTS.md` y `~/.agents/skills/` |

    En un proyecto compartido, lo versionado sale con un commit del
    proyecto.

## ¿Cuándo no le conviene?

- Tiene un solo proyecto y usa solo Claude Code. Le bastan las reglas en
  `.claude/rules/`.
- Solo necesita repartir skills y hooks. Un plugin de Claude Code lo hace
  sin devkit.
- Su equipo usa solo Cursor o Copilot. Reciben las reglas como índice en
  `AGENTS.md`, sin carga por ruta, y nadie lo ha medido.
- Su equipo no lee español. Los mensajes, las claves y las reglas no
  tienen versión en inglés.

## Siguiente paso

[Pídaselo a Claude Code](../tutoriales/index.md#pídaselo-a-claude-code){ .md-button .md-button--primary }
[Probar en una carpeta aparte](../tutoriales/primeros-pasos.md){ .md-button }
