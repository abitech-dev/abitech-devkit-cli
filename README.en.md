<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-oscuro.svg">
    <img alt="DevKit CLI" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-claro.svg" height="80">
  </picture>
</p>

<h1 align="center">DevKit CLI</h1>

<p align="center">One git repository for your AI agents' rules, skills and hooks; each project gets only the ones for its stack</p>

<p align="center">
  <a href="https://pypi.org/project/abitechdev-devkit/"><img alt="Released version" src="https://img.shields.io/pypi/v/abitechdev-devkit?style=flat&color=1c6ccc&label=version"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/actions/workflows/ci.yml"><img alt="Continuous integration" src="https://img.shields.io/github/actions/workflow/status/abitech-dev/abitech-devkit-cli/ci.yml?branch=main&style=flat&label=continuous%20integration"></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/abitech-dev/abitech-devkit-cli"><img alt="OpenSSF Scorecard" src="https://img.shields.io/ossf-scorecard/github.com/abitech-dev/abitech-devkit-cli?style=flat&label=openssf%20scorecard"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/LICENSE"><img alt="Apache 2.0 license" src="https://img.shields.io/badge/license-Apache%202.0-2ea043?style=flat"></a>
</p>

<p align="center">
  <a href="https://abitech-dev.github.io/abitech-devkit-cli/">Site (Spanish)</a> &nbsp;|&nbsp;
  <a href="#quick-start">Quick start</a> &nbsp;|&nbsp;
  <a href="#usage">Usage</a> &nbsp;|&nbsp;
  <a href="#documentation">Documentation</a> &nbsp;|&nbsp;
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/README.md">Español</a>
</p>

Stop copying your `CLAUDE.md` from one repository to another. A single git
repository holds your agents' rules, skills and hooks. Each project gets
only the ones for its stack, and what improves in one reaches the others.
It is built for Claude Code; Codex, Cursor, Copilot and other agents get an
`AGENTS.md`. It is a 0.x alpha release, and its commands, messages and pack
rules are in Spanish.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/diagramas/capas-dark.svg">
  <img alt="The configuration repository, the pack and machine.toml feed the engine core, which hands off to the claude and agents-md adapters; they write to the global folder and to each project, and save brings edits back to the repository" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/diagramas/capas.svg">
</picture>

## What it solves

<table>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/destinos-dark.svg"><img alt="Targets" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/destinos.svg" width="28"></picture><br><strong>Each project, only its stack</strong><br>It gets the common base and the rules for its stack. The fixed load is about 8k tokens per session.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/ida-y-vuelta-dark.svg"><img alt="Round trip" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/ida-y-vuelta.svg" width="28"></picture><br><strong>Improvements are not lost</strong><br><code>devkit save</code> brings back what was edited in one project and <code>devkit apply</code> carries it to the others.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/privado-dark.svg"><img alt="Private" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/privado.svg" width="28"></picture><br><strong>No trace of AI in the repository</strong><br>In private mode, <code>CLAUDE.md</code> and <code>.claude/</code> stay out of the project's git.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/costo-dark.svg"><img alt="Measurement" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/costo.svg" width="28"></picture><br><strong>Rules that are tested</strong><br>With the rule loaded, 293 of 300 answers follow it; without it, 16. <a href="https://abitech-dev.github.io/abitech-devkit-cli/explicacion/resultados/">How it was measured</a> (Spanish).
    </td>
  </tr>
</table>

## Quick start

### With Claude Code

Paste this message into a Claude Code session opened in your project.

```text
Install and set up devkit on this machine following https://abitech-dev.github.io/abitech-devkit-cli/agentes/instalar/. Before touching anything, ask me the questions on that page and show me the full plan. Ask for my confirmation before writing to ~/.claude or to a project and before making a commit.
```

Claude Code asks you a few questions and shows you the plan. Once you
approve, it installs devkit, prepares your configuration repository and
adds your projects. [What it will do and ask](https://abitech-dev.github.io/abitech-devkit-cli/tutoriales/con-claude-code/) (Spanish).

### By hand

```bash
uv tool install abitechdev-devkit --with abitechdev-devkit-pack
devkit doctor
```

`devkit doctor` shows the paths it will use on this machine and writes
nothing. The next step is in [Getting started on your machine](https://abitech-dev.github.io/abitech-devkit-cli/guias/empezar-en-su-maquina/) (Spanish).

Requires [uv](https://docs.astral.sh/uv/), git, Python 3.11 or later on the
PATH, and having opened Claude Code at least once.

<details>
<summary>Other ways to install</summary>

| Option | For whom | Command |
| --- | --- | --- |
| Engine and the `estandar` pack | people who work in Spanish and start from written rules | `uv tool install abitechdev-devkit --with abitechdev-devkit-pack` |
| Engine and your own pack | teams with their own standard or in another language | `uv tool install abitechdev-devkit --with <your-pack>` |
| Engine only | people who write their rules by hand | `uv tool install abitechdev-devkit` |

The `estandar` pack ships 14 base rules, 36 technology rules, 12 practices
and 11 stack profiles. Each piece is listed in [Pack contents](https://abitech-dev.github.io/abitech-devkit-cli/referencia/contenido-del-pack/) (Spanish).

</details>

## Usage

```bash
devkit status          # what differs in each target
devkit plan my-app     # what apply would write
devkit apply my-app    # copies the saved version
devkit save my-app     # stores edits in the repository
```

Without a project, each verb acts on all of them. `global` is the
machine's `~/.claude` folder.

<details>
<summary>The eleven verbs</summary>

| Verb | Purpose |
| --- | --- |
| `status` | differences between the configuration repository and each target |
| `plan` | what `apply` would create, change or delete |
| `apply` | applies the plan, after confirming or with `--si` |
| `save` | stores what was edited in the target in the repository; with `--pr` it proposes it as a PR |
| `check` | validates the rules and measures their context cost |
| `test` | runs the rules' behavior cases |
| `doctor` | checks the machine's versions and paths |
| `init` | creates an organization's configuration repository |
| `join` | registers an organization's repository on this machine |
| `detect` | proposes a project's rules from its stack |
| `add` | declares a project and registers its folder on this machine |

Details are in the [command reference](https://abitech-dev.github.io/abitech-devkit-cli/referencia/comandos/) (Spanish).

</details>

<details>
<summary>Configuration files</summary>

| File | Where it lives | What it holds |
| --- | --- | --- |
| [`devkit.toml`](https://abitech-dev.github.io/abitech-devkit-cli/referencia/devkit-toml/) | each configuration repository | what each target gets |
| `devkit.lock` | next to `devkit.toml` | the hash of each adopted piece |
| [`machine.toml`](https://abitech-dev.github.io/abitech-devkit-cli/referencia/machine-toml/) | `~/.config/devkit/` | this machine's paths, outside git |

```toml
central = "~/dev/acme-devkit-config"

[organizaciones]
cliente = "~/dev/cliente-devkit-config"

[destinos]
mi-proyecto = "~/dev/mi-proyecto"
```

</details>

## Compatibility

| Python | Systems | Agents |
| --- | --- | --- |
| 3.11 to 3.14 | Linux, Windows and macOS | Claude Code and the agents that read `AGENTS.md` |

## Documentation

| I want to… | Document (Spanish) |
| --- | --- |
| Decide whether to adopt it | [Antes de adoptarlo](https://abitech-dev.github.io/abitech-devkit-cli/explicacion/antes-de-adoptar/) |
| Try it without touching my `~/.claude` | [Probar en una carpeta aparte](https://abitech-dev.github.io/abitech-devkit-cli/tutoriales/primeros-pasos/) |
| Join a team that already uses it | [Sumarse a un equipo](https://abitech-dev.github.io/abitech-devkit-cli/guias/sumarse-a-un-equipo/) |
| Bring it to my team | [Para su equipo](https://abitech-dev.github.io/abitech-devkit-cli/guias/adoptar-devkit/) |
| Keep each client's rules apart | [Varias organizaciones](https://abitech-dev.github.io/abitech-devkit-cli/guias/varias-organizaciones/) |
| Understand where each rule comes from | [Cómo funciona](https://abitech-dev.github.io/abitech-devkit-cli/explicacion/arquitectura/) |
| Create a pack or add another agent | [Crear un pack](https://abitech-dev.github.io/abitech-devkit-cli/guias/crear-un-pack/) and [Escribir un adaptador](https://abitech-dev.github.io/abitech-devkit-cli/guias/escribir-un-adaptador/) |
| See changes by version | [CHANGELOG.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md) |

## Contributing

The steps and what continuous integration checks are in
[CONTRIBUTING.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CONTRIBUTING.md). To report a vulnerability, follow
[SECURITY.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/SECURITY.md). Participants agree to the
[code of conduct](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CODE_OF_CONDUCT.md), in Spanish.

## License

Copyright © 2026 ABItech Perú. Apache 2.0 license, see [LICENSE](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/LICENSE).
