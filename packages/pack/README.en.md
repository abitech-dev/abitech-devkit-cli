# DevKit Pack

Spanish-language rules, skills, hooks, profiles and practices for AI agents, ready for devkit

<p>
  <a href="https://pypi.org/project/abitechdev-devkit-pack/"><img alt="Published version" src="https://img.shields.io/pypi/v/abitechdev-devkit-pack?style=flat&color=1c6ccc&label=version"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/actions/workflows/ci.yml"><img alt="Continuous integration" src="https://img.shields.io/github/actions/workflow/status/abitech-dev/abitech-devkit-cli/ci.yml?branch=main&style=flat&label=ci"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/LICENSE"><img alt="Apache 2.0 license" src="https://img.shields.io/badge/license-Apache%202.0-2ea043?style=flat"></a>
</p>

<p>
  <a href="#quick-start">Quick start</a> &nbsp;|&nbsp;
  <a href="#what-it-enforces-and-how-to-change-it">What it enforces</a> &nbsp;|&nbsp;
  <a href="#contents">Contents</a> &nbsp;|&nbsp;
  <a href="#documentation">Documentation</a> &nbsp;|&nbsp;
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.md">Español</a>
</p>

It is the content `devkit` copies to each agent. It brings a base that
applies in every project and a library each project picks from by profile. It is part
of DevKit CLI, installs next to the engine and registers in the
`devkit.packs` entry point group under the name `estandar`. The content is
written in Spanish.

## Who it is for

Teams that write code, commits and documentation in Spanish and work with
Claude Code; other agents get the rules through `AGENTS.md`. Its profiles
cover Laravel with Inertia and Vue, Django, React, Angular, Astro,
ASP.NET Core, Laravel, Django and TypeScript packages, and Python and
TypeScript CLIs.

It does not suit a team that writes in English or already follows another
commit and comment standard. That team replaces those pieces or starts
with `devkit init` without a pack.

## Quick start

```bash
uv tool install abitechdev-devkit --with abitechdev-devkit-pack
```

The configuration repository declares it in its `devkit.toml`:

```toml
paquetes = ["estandar"]
```

That repository's `global/`, `library/`, `profiles/` and `agents/` folders
take precedence over the pack, to add its own pieces or replace one.

The hooks call `python`. On a machine that only ships `python3`, such as
macOS or many Linux distributions, `devkit apply global` registers them with
`python3`. A shared project keeps `python`, because the whole team uses its
`settings.json`; `devkit doctor` warns about that case.

## What it enforces and how to change it

Each piece is replaced by a file with the same path in the configuration
repository's `global/`, or by an own pack declared earlier in `paquetes`.
To drop a base rule, `rutas` names the files to install instead of their
folder.

| Piece | What it enforces | How to change it |
| --- | --- | --- |
| `core/04` | Spanish in code, messages, UI and commits | the same path in `global/rules/core/`, or out of `rutas` |
| `core/03` and the `check_commit_message.py` hook | Conventional Commits with a scope, a subject of up to 50 characters and no AI co-authorship; the hook rejects the commit | the same path for the rule and the hook; without `verificador_de_commits`, `apply` does not install the git hook |
| `core/02` and the `check_comments.py` hook | comments without history, up to 80 characters per line and 2 consecutive lines | the same path; a project's own phrases go in `.claude/hooks/comment-phrases.txt` |
| `core/00`, `01`, `05`, `06`, `07` and `08` | conduct, naming, security, where each piece goes, test-first design and how to write instructions | the same path, or out of `rutas` |
| `rules/tech` | continuous integration, documentation, README, repository and testing | the same path, or out of `rutas` |
| `format_edited_file.py`, `check_config_drift.py` and `select_github_account.py` hooks | formatting of the edited file, plus a drift notice and the `gh` account picked from the remote when a session starts | an own `hooks` key in the configuration repository's `agents/claude/settings.json`, which replaces the pack's |
| `permissions` in `settings.json` | asks before destructive commands and before reading `.env`; denies reading private keys | an own `permissions` key in the configuration repository's `agents/claude/settings.json` |
| Library by profile | the rules for each project's stack | `menos` and `mas` in the project, or an own profile in `profiles/` |
| `check` review | warns about history, upper-case titles and prose over 80 characters in own rules | warnings only; the exit code does not change |

The pack enables no Claude Code plugins. Whoever wants them declares them
in `enabledPlugins` of the configuration repository's `agents/claude/settings.json`, without
copying the rest of the file.

## Contents

| Folder | What it brings |
| --- | --- |
| `global/rules/core` | 9 rules for every session: conduct, naming, comments, commits, language, security, design and instructions |
| `global/rules/tech` | 5 cross-cutting rules: continuous integration, documentation, README, repository and testing |
| `global/hooks` | 5 hooks that check comments and commit messages, format the edited file and, when a session starts, report drift and pick the `gh` account |
| `global/skills` | 7 procedure skills, such as testing a change or preparing a repository |
| `library/tech` | 36 rules per technology (backend, frontend, infra, packages and testing) with their cases |
| `library/practices` | 12 branching, environment and release practices |
| `library/skills` | 2 skills a project picks |
| `library/mcp` | 1 MCP server a project picks, `laravel-boost` |
| `profiles` | 11 profiles per stack, from `laravel-inertia-vue` to `typescript-package` |
| `agents/claude` | Claude Code's own settings and subagent |

## Documentation

| I want to… | Document |
| --- | --- |
| Sync the agents' configuration | [DevKit CLI](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/README.en.md) |
| See what each piece clashes with or requires | [catalog.json](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/src/abitech_devkit_pack/library/catalog.json) |
| See the changes per version | [CHANGELOG.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md) |

## Contributing

The steps and what continuous integration checks are in
[CONTRIBUTING.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CONTRIBUTING.md). To report a vulnerability,
follow [SECURITY.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/SECURITY.md).

## License

Copyright © 2026 ABItech Perú. Apache 2.0 license, see
[LICENSE](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/LICENSE).
