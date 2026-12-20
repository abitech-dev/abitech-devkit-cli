<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-oscuro.svg">
    <img alt="DevKit CLI" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-claro.svg" height="80">
  </picture>
</p>

<h1 align="center">DevKit CLI</h1>

<p align="center">Un repositorio de git para las reglas, skills y hooks de sus agentes de IA; cada proyecto recibe solo las de su stack</p>

<p align="center">
  <a href="https://pypi.org/project/abitechdev-devkit/"><img alt="Versión publicada" src="https://img.shields.io/pypi/v/abitechdev-devkit?style=flat&color=1c6ccc&label=versi%C3%B3n"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/actions/workflows/ci.yml"><img alt="Integración continua" src="https://img.shields.io/github/actions/workflow/status/abitech-dev/abitech-devkit-cli/ci.yml?branch=main&style=flat&label=integraci%C3%B3n%20continua"></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/abitech-dev/abitech-devkit-cli"><img alt="OpenSSF Scorecard" src="https://img.shields.io/ossf-scorecard/github.com/abitech-dev/abitech-devkit-cli?style=flat&label=openssf%20scorecard"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/LICENSE"><img alt="Licencia Apache 2.0" src="https://img.shields.io/badge/licencia-Apache%202.0-2ea043?style=flat"></a>
</p>

<p align="center">
  <a href="https://abitech-dev.github.io/abitech-devkit-cli/">Sitio</a> &nbsp;|&nbsp;
  <a href="#inicio-rápido">Inicio rápido</a> &nbsp;|&nbsp;
  <a href="#uso">Uso</a> &nbsp;|&nbsp;
  <a href="#documentación">Documentación</a> &nbsp;|&nbsp;
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/README.en.md">English</a>
</p>

Deje de copiar su `CLAUDE.md` de un repositorio a otro. Un solo repositorio
de git guarda las reglas, skills y hooks de sus agentes. Cada proyecto
recibe solo las de su stack, y lo que mejora en uno llega a los demás.
Está hecho para Claude Code; Codex, Cursor, Copilot y otros agentes reciben
un `AGENTS.md`. Es una versión 0.x, en alfa, y está en español.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/diagramas/capas-dark.svg">
  <img alt="El repositorio de configuración, el pack y machine.toml entran al núcleo del motor, que reparte entre los adaptadores claude y agents-md; estos escriben en la carpeta global y en cada proyecto, y save devuelve lo editado al repositorio" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/diagramas/capas.svg">
</picture>

## Qué resuelve

<table>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/destinos-dark.svg"><img alt="Destinos" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/destinos.svg" width="28"></picture><br><strong>Cada proyecto, solo su stack</strong><br>Recibe la base común y las reglas de su stack. La carga fija ronda los 8k tokens por sesión.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/ida-y-vuelta-dark.svg"><img alt="Ida y vuelta" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/ida-y-vuelta.svg" width="28"></picture><br><strong>Las mejoras no se pierden</strong><br><code>devkit save</code> devuelve al repositorio lo editado en un proyecto y <code>devkit apply</code> lo lleva a los demás.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/privado-dark.svg"><img alt="Privado" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/privado.svg" width="28"></picture><br><strong>El repositorio, sin rastro de IA</strong><br>En modo privado, <code>CLAUDE.md</code> y <code>.claude/</code> no entran al git del proyecto.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/costo-dark.svg"><img alt="Medición" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/costo.svg" width="28"></picture><br><strong>Reglas que se prueban</strong><br>Con la regla cargada, 293 de 300 respuestas la cumplen; sin ella, 16. <a href="https://abitech-dev.github.io/abitech-devkit-cli/explicacion/resultados/">Cómo se midió</a>.
    </td>
  </tr>
</table>

## Inicio rápido

### Con Claude Code

Copie este mensaje en una sesión de Claude Code abierta en su proyecto.

```text
Instala y configura devkit en esta máquina siguiendo https://abitech-dev.github.io/abitech-devkit-cli/agentes/instalar/. Antes de tocar nada, hazme las preguntas de esa página y muéstrame el plan completo. Pide mi confirmación antes de escribir en ~/.claude o en un proyecto y antes de hacer un commit.
```

Claude Code le hace unas preguntas y le muestra el plan. Con su visto bueno,
instala devkit, prepara su repositorio de configuración y suma sus
proyectos. [Qué hará y qué le preguntará](https://abitech-dev.github.io/abitech-devkit-cli/tutoriales/con-claude-code/).

### A mano

```bash
uv tool install abitechdev-devkit --with abitechdev-devkit-pack
devkit doctor
```

`devkit doctor` muestra las rutas que usará en esta máquina y no escribe
nada. El siguiente paso figura en [Empezar en su máquina](https://abitech-dev.github.io/abitech-devkit-cli/guias/empezar-en-su-maquina/).

Requiere [uv](https://docs.astral.sh/uv/), git, Python 3.11 o superior en el
PATH y haber abierto Claude Code al menos una vez.

<details>
<summary>Otras formas de instalar</summary>

| Opción | Para quién | Comando |
| --- | --- | --- |
| Motor y pack `estandar` | quien trabaja en español y parte de reglas ya escritas | `uv tool install abitechdev-devkit --with abitechdev-devkit-pack` |
| Motor y pack propio | equipos con su propio estándar o en otro idioma | `uv tool install abitechdev-devkit --with <su-pack>` |
| Solo el motor | quien escribe sus reglas a mano | `uv tool install abitechdev-devkit` |

El pack `estandar` trae 14 reglas de base, 36 por tecnología, 12 prácticas y
11 perfiles de stack. Cada pieza figura en [Contenido del pack](https://abitech-dev.github.io/abitech-devkit-cli/referencia/contenido-del-pack/).

</details>

## Uso

```bash
devkit status          # qué difiere en cada destino
devkit plan mi-app     # qué escribiría apply
devkit apply mi-app    # copia la versión guardada
devkit save mi-app     # guarda lo editado en el repositorio
```

Sin proyecto, cada verbo actúa sobre todos. `global` es la carpeta
`~/.claude` de la máquina.

<details>
<summary>Los once verbos</summary>

| Verbo | Para qué |
| --- | --- |
| `status` | diferencias entre el repositorio de configuración y cada destino |
| `plan` | lo que `apply` crearía, cambiaría o borraría |
| `apply` | aplica el plan, tras confirmar o con `--si` |
| `save` | guarda en el repositorio lo editado en el destino; con `--pr` lo propone como PR |
| `check` | valida las reglas y mide su costo de contexto |
| `test` | corre los casos de comportamiento de las reglas |
| `doctor` | revisa versiones y rutas de la máquina |
| `init` | crea el repositorio de configuración de una organización |
| `join` | anota en la máquina el repositorio de una organización |
| `detect` | propone las reglas de un proyecto según su stack |
| `add` | declara un proyecto y anota su carpeta en la máquina |

El detalle de cada uno figura en la [referencia de comandos](https://abitech-dev.github.io/abitech-devkit-cli/referencia/comandos/).

</details>

<details>
<summary>Archivos de configuración</summary>

| Archivo | Dónde vive | Qué guarda |
| --- | --- | --- |
| [`devkit.toml`](https://abitech-dev.github.io/abitech-devkit-cli/referencia/devkit-toml/) | cada repositorio de configuración | qué lleva cada destino |
| `devkit.lock` | junto a `devkit.toml` | la huella de cada pieza adoptada |
| [`machine.toml`](https://abitech-dev.github.io/abitech-devkit-cli/referencia/machine-toml/) | `~/.config/devkit/` | las rutas de esta máquina, fuera de git |

```toml
central = "~/dev/acme-devkit-config"

[organizaciones]
cliente = "~/dev/cliente-devkit-config"

[destinos]
mi-proyecto = "~/dev/mi-proyecto"
```

</details>

## Compatibilidad

| Python | Sistemas | Agentes |
| --- | --- | --- |
| 3.11 a 3.14 | Linux, Windows y macOS | Claude Code y los agentes que leen `AGENTS.md` |

## Documentación

| Quiero… | Documento |
| --- | --- |
| Decidir si adoptarlo | [Antes de adoptarlo](https://abitech-dev.github.io/abitech-devkit-cli/explicacion/antes-de-adoptar/) |
| Probarlo sin tocar mi `~/.claude` | [Probar en una carpeta aparte](https://abitech-dev.github.io/abitech-devkit-cli/tutoriales/primeros-pasos/) |
| Sumarme a un equipo que ya lo usa | [Sumarse a un equipo](https://abitech-dev.github.io/abitech-devkit-cli/guias/sumarse-a-un-equipo/) |
| Llevarlo a mi equipo | [Para su equipo](https://abitech-dev.github.io/abitech-devkit-cli/guias/adoptar-devkit/) |
| Separar las reglas de cada cliente | [Varias organizaciones](https://abitech-dev.github.io/abitech-devkit-cli/guias/varias-organizaciones/) |
| Entender de dónde sale cada regla | [Cómo funciona](https://abitech-dev.github.io/abitech-devkit-cli/explicacion/arquitectura/) |
| Crear un pack o sumar otro agente | [Crear un pack](https://abitech-dev.github.io/abitech-devkit-cli/guias/crear-un-pack/) y [Escribir un adaptador](https://abitech-dev.github.io/abitech-devkit-cli/guias/escribir-un-adaptador/) |
| Ver los cambios por versión | [CHANGELOG.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md) |

## Contribuir

Los pasos y lo que revisa la integración continua figuran en
[CONTRIBUTING.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CONTRIBUTING.md). Para reportar una vulnerabilidad, siga
[SECURITY.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/SECURITY.md). Quien participa acepta el
[código de conducta](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CODE_OF_CONDUCT.md).

## Licencia

Copyright © 2026 ABItech Perú. Licencia Apache 2.0, cuyo texto figura en
[LICENSE](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/LICENSE).
