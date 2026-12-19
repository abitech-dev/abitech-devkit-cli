<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-oscuro.svg">
    <img alt="DevKit CLI" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-claro.svg" height="80">
  </picture>
</p>

<h1 align="center">DevKit CLI</h1>

<p align="center">Syncs AI agent rules, skills and hooks between a configuration repository and each project</p>

<p align="center">
  <a href="https://pypi.org/project/abitechdev-devkit/"><img alt="Released version" src="https://img.shields.io/pypi/v/abitechdev-devkit?style=flat&color=1c6ccc&label=version"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/actions/workflows/ci.yml"><img alt="Continuous integration" src="https://img.shields.io/github/actions/workflow/status/abitech-dev/abitech-devkit-cli/ci.yml?branch=main&style=flat&label=continuous%20integration"></a>
  <img alt="Python 3.11 to 3.14" src="https://img.shields.io/badge/python-3.11%20to%203.14-3776ab?style=flat&logo=python&logoColor=white">
  <a href="https://scorecard.dev/viewer/?uri=github.com/abitech-dev/abitech-devkit-cli"><img alt="OpenSSF Scorecard" src="https://img.shields.io/ossf-scorecard/github.com/abitech-dev/abitech-devkit-cli?style=flat&label=openssf%20scorecard"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/LICENSE"><img alt="Apache 2.0 license" src="https://img.shields.io/badge/license-Apache%202.0-2ea043?style=flat"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> &nbsp;|&nbsp;
  <a href="#usage">Usage</a> &nbsp;|&nbsp;
  <a href="#documentation">Documentation</a> &nbsp;|&nbsp;
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/README.md">Español</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/diagramas/flujo-dark.svg">
  <img alt="devkit copies from the configuration repository to each agent's global folder and to each project, and brings back what was edited there" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/diagramas/flujo.svg">
</picture>

An AI agent only loads what is inside its folder, so a rule linked from
outside never arrives. `devkit` copies to each target, the agent's global folder and
each project, what belongs there, and brings back what was edited there.

## What it does

<table>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/destinos-dark.svg"><img alt="Targets" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/destinos.svg" width="28"></picture><br><strong>One source, many targets</strong><br>Each agent's global folder and each project get only what is theirs.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/ida-y-vuelta-dark.svg"><img alt="Round trip" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/ida-y-vuelta.svg" width="28"></picture><br><strong>Round trip</strong><br><code>save</code> stores what was edited in a project and <code>status</code> shows the diff first.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/organizaciones-dark.svg"><img alt="Organizations" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/organizaciones.svg" width="28"></picture><br><strong>One configuration per organization</strong><br>Each organization keeps its own in a separate repository.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/privado-dark.svg"><img alt="Private or shared" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/privado.svg" width="28"></picture><br><strong>Private or shared</strong><br>A private project stays out of its git; a shared one is versioned.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/costo-dark.svg"><img alt="Context cost" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/costo.svg" width="28"></picture><br><strong>Context cost</strong><br><code>check</code> validates the rules and measures the tokens each file loads.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/agentes-dark.svg"><img alt="Agents" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/agentes.svg" width="28"></picture><br><strong>Claude Code and AGENTS.md</strong><br>One adapter per format; Codex, Cursor, Copilot and others read the <code>AGENTS.md</code> and the skills in <code>.agents/</code>.
    </td>
  </tr>
</table>

## Measured results

Each figure has an owner. The engine hands out, from a single source, 172
copies of 41 library rules across 24 projects, and `apply` sets up a project
in about 2 s. The pack brings rules with cases that change the agent's
answer:

| Answers that follow the rule's convention | With the rule | Without the rule |
| --- | --- | --- |
| `claude-haiku-5-5`, 60 cases, 600 sessions | **98%** | 5% |
| `claude-sonnet-5-5`, one case per rule, 252 sessions | **94%** | 18% |

Claude Code loads the rules by path, and `check` watches that context
budget. It is about 8k fixed tokens and about 16k when a file is touched,
with a 31k cap.

Measured on Claude Code on 2026-12-19, with cases from 42 of the 48 library
rules. The commit, method, limits and how to reproduce it (in Spanish) are in
[Resultados medidos](https://abitech-dev.github.io/abitech-devkit-cli/explicacion/resultados/).

## Quick start

A new organization creates its configuration repository, with the common
rules of the `estandar` pack:

```bash
uv tool install abitechdev-devkit --with abitechdev-devkit-pack
devkit init ~/dev/acme-devkit-config
devkit apply global
```

Someone joining an organization that already has one clones its
repository:

```bash
git clone <repository url> acme-devkit-config
uv tool install abitechdev-devkit --with-requirements acme-devkit-config/requirements.txt
devkit join acme-devkit-config
devkit apply global
```

The full walkthrough is in the [tutorial](https://abitech-dev.github.io/abitech-devkit-cli/tutoriales/primera-organizacion/)
and how to roll it out to a team, in the [adoption guide](https://abitech-dev.github.io/abitech-devkit-cli/guias/adoptar-devkit/) (Spanish).

## Usage

The working cycle, on one project or on all of them:

```bash
devkit status          # what differs in each target
devkit plan my-app     # what apply would write
devkit apply my-app    # copies the saved version
devkit save my-app     # stores edits in the repository
```

| Verb | Purpose |
| --- | --- |
| `status` | differences between the configuration repository and each target |
| `plan` | what `apply` would create, change or delete |
| `apply` | applies the plan, after confirming or with `--si` |
| `save` | stores what was edited in the target in the repository, after confirming or with `--si` |
| `check` | validates the rules and measures their context cost |
| `test` | runs the rules' behavior cases |
| `doctor` | checks the machine's versions and paths |
| `init` | creates an organization's configuration repository |
| `join` | registers an organization's repository on this machine |
| `detect` | proposes a project's rules from its stack |
| `add` | declares a project and registers its folder on this machine |

The first five act on `global`, a project or `todo` (all), which is the
default; `test` needs a project and `doctor` takes no target. Details are in the [command reference](https://abitech-dev.github.io/abitech-devkit-cli/referencia/comandos/) (Spanish).

### Configuration

| File | Where it lives | What it holds |
| --- | --- | --- |
| [`devkit.toml`](https://abitech-dev.github.io/abitech-devkit-cli/referencia/devkit-toml/) | each configuration repository | what each target gets |
| `devkit.lock` | next to `devkit.toml` | the hash of each adopted piece |
| [`machine.toml`](https://abitech-dev.github.io/abitech-devkit-cli/referencia/machine-toml/) | `~/.config/devkit/` | this machine's paths, outside git |

<details>
<summary><code>machine.toml</code> example</summary>

```toml
central = "~/dev/devkit-config"
espejos = ["//wsl.localhost/Ubuntu/home/persona/.claude"]

[organizaciones]
acme = "~/dev/acme-devkit-config"

[destinos]
mi-proyecto = "~/dev/mi-proyecto"
```

</details>

### Packs

A pack ships the base, the library and the profiles as a Python package,
and the configuration repository enables it with `paquetes = ["<pack>"]`. The
`estandar` pack, in Spanish, is in
[packages/pack](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.en.md);
how to create one, in the [guide](https://abitech-dev.github.io/abitech-devkit-cli/guias/crear-un-pack/) (Spanish).

## Compatibility

| Python | Systems | Agents |
| --- | --- | --- |
| 3.11 to 3.14 | Linux, Windows and macOS | Claude Code and the agents that read `AGENTS.md` |

Another agent is added with a package that registers its adapter in the
`devkit.adaptadores` entry point group. The engine rejects an adapter for
another contract version with a message that names the package.

## Documentation

| I want to… | Document (Spanish) |
| --- | --- |
| Learn to use it, with tutorial, guides and reference | [Documentation site](https://abitech-dev.github.io/abitech-devkit-cli/) |
| Roll it out to my team or organization | [Adopting devkit](https://abitech-dev.github.io/abitech-devkit-cli/guias/adoptar-devkit/) (Spanish) |
| Use the Spanish base and library | [packages/pack](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.en.md) |
| Know why it is released this way | [ADR 0002](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/docs/decisiones/0002-publicar-en-pypi.md) |
| See changes by version | [CHANGELOG.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md) |

## Contributing

The steps and what continuous integration checks are in
[CONTRIBUTING.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CONTRIBUTING.md). To report a vulnerability, follow
[SECURITY.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/SECURITY.md). Participants agree to the
[code of conduct](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CODE_OF_CONDUCT.md), in Spanish.

## License

Copyright © 2026 ABItech Perú. Apache 2.0 license, see [LICENSE](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/LICENSE).
