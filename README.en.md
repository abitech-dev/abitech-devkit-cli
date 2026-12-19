<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-oscuro.svg">
    <img alt="DevKit CLI" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-claro.svg" height="80">
  </picture>
</p>

<h1 align="center">DevKit CLI</h1>

<p align="center">Keeps AI agent rules, skills and hooks the same across every project of a person or a team</p>

<p align="center">
  <a href="https://pypi.org/project/abitechdev-devkit/"><img alt="Released version" src="https://img.shields.io/pypi/v/abitechdev-devkit?style=flat&color=1c6ccc&label=version"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/actions/workflows/ci.yml"><img alt="Continuous integration" src="https://img.shields.io/github/actions/workflow/status/abitech-dev/abitech-devkit-cli/ci.yml?branch=main&style=flat&label=continuous%20integration"></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/abitech-dev/abitech-devkit-cli"><img alt="OpenSSF Scorecard" src="https://img.shields.io/ossf-scorecard/github.com/abitech-dev/abitech-devkit-cli?style=flat&label=openssf%20scorecard"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/LICENSE"><img alt="Apache 2.0 license" src="https://img.shields.io/badge/license-Apache%202.0-2ea043?style=flat"></a>
</p>

<p align="center">
  <a href="https://abitech-dev.github.io/abitech-devkit-cli/">Site (Spanish)</a> &nbsp;|&nbsp;
  <a href="#what-to-install">What to install</a> &nbsp;|&nbsp;
  <a href="#usage">Usage</a> &nbsp;|&nbsp;
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/README.md">Español</a>
</p>

The `devkit` command keeps your AI agents' rules, skills and hooks in a git
repository. Each project gets the ones for its stack with `devkit apply`,
`devkit status` shows which copy changed, and `devkit save` stores in the
repository what was edited inside a project. It serves people who work
alone on several projects, teams, and people who work with more than one
organization. It is built for Claude Code; Codex, Cursor, Copilot and other
agents get an `AGENTS.md` with the rule index and the skills.

With ten projects and four people, every hand-copied rule drifts on its own
and nobody knows which one is current. devkit keeps a single source, flags
every copy that differs and brings an improvement made in one project back
to the repository. It is a 0.x alpha release. Its commands, messages and
pack rules are in Spanish.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/diagramas/capas-dark.svg">
  <img alt="The configuration repository, the pack and machine.toml feed the engine core, which hands off to the claude and agents-md adapters; they write to the global folder and to each project, and save brings edits back to the repository" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/diagramas/capas.svg">
</picture>

## Measured results

| Owner | Figure | What it measures |
| --- | --- | --- |
| Engine | 172 copies of 41 rules across 24 projects | what a single source distributes in the maintainers' own projects |
| Pack | 293 of 300 answers with the rule; 16 of 300 without it | 60 cases from 42 rules with `claude-haiku-5-5`; with `claude-sonnet-5-5`, 119 of 126 and 23 of 126 |
| Claude Code and the pack | about 8k tokens always loaded and about 16k when touching a file | the context the rules take; `devkit check` fails above 31k |

Measured on 2026-12-19, in Claude Code only. Method, limits and how to
reproduce it are in [Measured results](https://abitech-dev.github.io/abitech-devkit-cli/explicacion/resultados/)
(Spanish).

## What to install

The engine is the `devkit` command and ships no rules. The `estandar` pack
ships 14 base rules, 36 technology rules, 12 practices and 11 stack
profiles, in Spanish.

| Option | For whom | Command |
| --- | --- | --- |
| Engine and the `estandar` pack, recommended to start | people and teams who work in Spanish and want to start from written rules | `uv tool install abitechdev-devkit --with abitechdev-devkit-pack` |
| Engine and your own pack | teams with their own standard or working in another language | `uv tool install abitechdev-devkit --with <your-pack>` |
| Engine only | people who already have their rules and want to write the repository by hand | `uv tool install abitechdev-devkit` |

Requires [uv](https://docs.astral.sh/uv/), git, `python` 3.11 or later on
the PATH, and having opened Claude Code at least once. Each option is
explained on the [site's home page](https://abitech-dev.github.io/abitech-devkit-cli/#qué-instalar), and each piece of
the pack in [Pack contents](https://abitech-dev.github.io/abitech-devkit-cli/referencia/contenido-del-pack/) (Spanish).

## Quick start

```bash
uv tool install abitechdev-devkit --with abitechdev-devkit-pack
devkit doctor
```

`devkit doctor` shows the paths it will use on this machine and writes
nothing. The [first steps](https://abitech-dev.github.io/abitech-devkit-cli/tutoriales/primeros-pasos/) tutorial walks
the whole cycle in a test folder without touching your `~/.claude`. To
join a team that already uses it, follow
[joining a team](https://abitech-dev.github.io/abitech-devkit-cli/guias/sumarse-a-un-equipo/); to roll it out to your
team, [bringing devkit to a team](https://abitech-dev.github.io/abitech-devkit-cli/guias/adoptar-devkit/) (Spanish).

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
| Decide whether to adopt it | [Antes de adoptarlo](https://abitech-dev.github.io/abitech-devkit-cli/explicacion/antes-de-adoptar/) |
| Learn what each term means | [Conceptos](https://abitech-dev.github.io/abitech-devkit-cli/explicacion/conceptos/) |
| Understand where each rule comes from and how a change travels | [Arquitectura y orquestación](https://abitech-dev.github.io/abitech-devkit-cli/explicacion/arquitectura/) |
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
