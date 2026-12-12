# DevKit Pack

Spanish-language rules, skills, hooks, profiles and practices for AI agents, ready for devkit

<p>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/releases"><img alt="Published version" src="https://img.shields.io/github/v/tag/abitech-dev/abitech-devkit-cli?include_prereleases&sort=semver&style=flat&color=1c6ccc&label=version"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/actions/workflows/ci.yml"><img alt="Continuous integration" src="https://img.shields.io/github/actions/workflow/status/abitech-dev/abitech-devkit-cli/ci.yml?branch=main&style=flat&label=ci"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/LICENSE"><img alt="CC BY 4.0 license" src="https://img.shields.io/badge/license-CC%20BY%204.0-2ea043?style=flat"></a>
</p>

<p>
  <a href="#quick-start">Quick start</a> &nbsp;|&nbsp;
  <a href="#contents">Contents</a> &nbsp;|&nbsp;
  <a href="#documentation">Documentation</a> &nbsp;|&nbsp;
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.md">Español</a>
</p>

It is the content `devkit` copies to each agent. It brings a base that
applies in every project and a library each project picks from by profile. It is part
of DevKit CLI, installs next to the engine and registers in the
`devkit.packs` entry point group under the name `abitech`. The content is
written in Spanish.

## Quick start

```bash
uv tool install "git+https://github.com/abitech-dev/abitech-devkit-cli@v0.2.0a10" \
  --with "abitechdev-devkit-pack @ git+https://github.com/abitech-dev/abitech-devkit-cli@v0.2.0a10#subdirectory=packages/pack"
```

The configuration repository declares it in its `devkit.toml`:

```toml
paquetes = ["abitech"]
```

That repository's `global/`, `library/`, `profiles/` and `agents/` folders
take precedence over the pack, to add its own pieces or replace one.

### As a Claude Code plugin

Without devkit, the skills, the subagent and the hooks come as a plugin,
from a Claude Code session:

```text
/plugin marketplace add abitech-dev/abitech-devkit-cli
/plugin install abitech@abitech-devkit
```

The rules do not travel in the plugin, because Claude Code does not accept
rules with `paths` in a plugin; devkit brings them. With devkit installed it
is not needed, and both together run each hook twice.

## Contents

| Folder | What it brings |
| --- | --- |
| `global/rules/core` | 9 rules for every session: conduct, naming, comments, commits, language, security, design and instructions |
| `global/rules/tech` | 5 cross-cutting rules: continuous integration, documentation, README, repository and testing |
| `global/hooks` | comment and commit message checks, and formatting of the edited file |
| `global/skills` | 7 procedure skills, such as testing a change or preparing a repository |
| `library/tech` | 36 rules per technology (backend, frontend, infra, packages and testing) with their cases |
| `library/practices` | 12 branching, environment and release practices |
| `library/skills` | 2 skills a project picks |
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

Copyright © 2026 ABItech Perú. Creative Commons Attribution 4.0
International license, whose text is in
[LICENSE](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/LICENSE).
