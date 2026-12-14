<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-oscuro.svg">
    <img alt="DevKit CLI" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-claro.svg" height="80">
  </picture>
</p>

<h1 align="center">DevKit CLI</h1>

<p align="center">Syncs AI agent rules, skills and hooks between a central configuration and each project</p>

<p align="center">
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/releases"><img alt="Released version" src="https://img.shields.io/github/v/tag/abitech-dev/abitech-devkit-cli?include_prereleases&sort=semver&style=flat&color=1c6ccc&label=version"></a>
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
  <img alt="devkit copies from the central repository to each agent's global folder and to each project, and brings back what was edited there" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/diagramas/flujo.svg">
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
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/ida-y-vuelta-dark.svg"><img alt="Round trip" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/ida-y-vuelta.svg" width="28"></picture><br><strong>Round trip</strong><br><code>pull</code> brings back what was edited in a project and <code>status</code> shows the diff first.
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

## Quick start

```bash
uv tool install git+https://github.com/abitech-dev/abitech-devkit-cli@v0.2.0a10
devkit doctor
```

With the central repository given, `status` lists what differs in each
target:

```bash
devkit --central ~/dev/devkit-config status
```

## Usage

| Command | Purpose |
| --- | --- |
| `devkit status [target]` | differences between the central repository and each target |
| `devkit plan [target]` | what `apply` would create, change or delete, without writing |
| `devkit apply [target]` | shows the plan and, once confirmed or with `--si`, copies the saved version |
| `devkit pull [target]` | brings what was edited in the target back to the repository |
| `devkit check [project]` | validator and context cost of each project |
| `devkit test <project>` | behavior cases for the rules |
| `devkit migrate` | turns `devkit.json` and the `devkit.lock.json` files into `devkit.toml` and `devkit.lock` |
| `devkit doctor` | versions and paths the engine needs |

The target is `global`, a project or `todo` (all), the default. Each verb also
accepts its Spanish alias: `estado`, `planificar`, `restaurar`, `guardar`,
`validar`, `probar` and `migrar`.

Each configuration repository, the central one and each organization,
declares its projects in `devkit.toml` and keeps in `devkit.lock` the hash of
each piece they adopted. `devkit check` validates both, the profiles and the
catalog with the JSON Schemas in
[`src/abitech_devkit/esquemas/`](src/abitech_devkit/esquemas/).

The base, the library and the profiles can come from a pack, which is a
package registered in the `devkit.packs` entry point group. Only the packs named in
`paquetes = ["<pack>"]` in `devkit.toml` are used, because their hooks run
on the machine. The `global/`, `library/`, `profiles/` and `agents/` folders
of the central repository take precedence over the pack. This lets an
organization add private pieces or replace the pack's. The abitech pack,
with rules, skills and profiles in Spanish, is in
[packages/pack](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.en.md).
Its skills, subagent and hooks also install without devkit, as a Claude
Code plugin, with `/plugin install abitech --marketplace abitech-dev/abitech-devkit-cli`.

What changes from one machine to another goes in
`~/.config/devkit/machine.toml`, or under `$XDG_CONFIG_HOME`, and never in the
configuration repository:

```toml
central = "~/dev/devkit-config"
espejos = ["//wsl.localhost/Ubuntu/home/persona/.claude"]

[organizaciones]
acme = "~/dev/acme-devkit-config"

[destinos]
mi-proyecto = "~/dev/mi-proyecto"
```

The central repository is found in this order: `--central`, the
`DEVKIT_CENTRAL` variable, the `central` key and the current folder upwards. A
project without a target on the machine is skipped.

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
| Use the Spanish base and library | [packages/pack](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.en.md) |
| Install the VS Code profiles | [packages/vscode](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/vscode/README.md) |
| Know why it is released this way | [ADR 0001](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/docs/decisiones/0001-ramas-y-publicacion.md) |
| See changes by version | [CHANGELOG.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md) |

## Contributing

The steps and what continuous integration checks are in
[CONTRIBUTING.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CONTRIBUTING.md). To report a vulnerability, follow
[SECURITY.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/SECURITY.md). Participants agree to the
[code of conduct](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CODE_OF_CONDUCT.md), in Spanish.

## License

Copyright © 2026 ABItech Perú. Apache 2.0 license, see [LICENSE](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/LICENSE).
