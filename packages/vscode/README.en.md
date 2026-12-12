<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/imagenes/logo-oscuro.svg">
    <img alt="DevKit VS Code" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/imagenes/logo-claro.svg" height="80">
  </picture>
</p>

<h1 align="center">DevKit VS Code</h1>

<p align="center">Installs VS Code profiles per stack with their extensions, settings and keybindings</p>

<p align="center">
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/releases"><img alt="Released version" src="https://img.shields.io/github/v/tag/abitech-dev/abitech-devkit-cli?include_prereleases&sort=semver&style=flat&color=1c6ccc&label=version"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/actions/workflows/ci.yml"><img alt="Continuous integration" src="https://img.shields.io/github/actions/workflow/status/abitech-dev/abitech-devkit-cli/ci.yml?branch=main&style=flat&label=continuous%20integration"></a>
  <img alt="Python 3.11 to 3.14" src="https://img.shields.io/badge/python-3.11%20to%203.14-3776ab?style=flat&logo=python&logoColor=white">
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/vscode/LICENSE"><img alt="Apache 2.0 license" src="https://img.shields.io/badge/license-Apache%202.0-2ea043?style=flat"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> &nbsp;|&nbsp;
  <a href="#usage">Usage</a> &nbsp;|&nbsp;
  <a href="#documentation">Documentation</a> &nbsp;|&nbsp;
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/vscode/README.md">Español</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/diagramas/flujo-dark.svg">
  <img alt="devkit-vscode reads perfiles.json and, with the code CLI, creates each VS Code profile with its extensions and settings" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/diagramas/flujo.svg">
</picture>

Each stack needs its own extensions and settings, and repeating them by hand on
every machine lets them drift. `perfiles.json` is the source and
`devkit-vscode` applies it on the machine. It is part of DevKit CLI and is
installed separately.

## What it does

<table>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/perfiles-dark.svg"><img alt="Profiles" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/perfiles.svg" width="28"></picture><br><strong>One profile per stack</strong><br>Laravel, Python, .NET and Frontend, plus Default for loose folders.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/extensiones-dark.svg"><img alt="Extensions" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/extensiones.svg" width="28"></picture><br><strong>Extensions per profile</strong><br>Each profile installs the base and its stack's; WSL gets the same.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/ajustes-dark.svg"><img alt="Settings" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/ajustes.svg" width="28"></picture><br><strong>Settings and keybindings</strong><br><code>settings.json</code> and <code>keybindings.json</code> are written from <code>perfiles.json</code>.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/agente-dark.svg"><img alt="Agent" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/agente.svg" width="28"></picture><br><strong>Claude Code as the agent</strong><br>VS Code's AI is turned off with <code>chat.disableAIFeatures</code>.
    </td>
  </tr>
</table>

## Quick start

With the `code` CLI on the PATH:

```bash
uv tool install "git+https://github.com/abitech-dev/abitech-devkit-cli@v0.2.0a10#subdirectory=packages/vscode"
devkit-vscode
```

It creates the missing profiles, with an empty window for each, installs their
extensions and writes the settings and keybindings. It exits with code 1 if an
extension failed to install.

## Usage

| Profile | Stacks |
| --- | --- |
| Default | none, for loose folders and documents |
| Laravel | laravel-inertia-vue, laravel-package |
| Python | django-api, django-package, python-cli |
| .NET | aspnet-api |
| Frontend | react-spa, angular-spa, astro-site, typescript-cli, typescript-package |

All of them carry the base, which is Claude Code, WSL, EditorConfig, Error
Lens, the database client, Bruno, draw.io, PDF and Excel. A product with
backend and frontend uses its backend's profile, which brings ESLint, Prettier
and Tailwind.

Each workspace remembers its profile, and is associated once:

```bash
code --profile Laravel ruta/al/proyecto.code-workspace
```

To change something, edit `perfiles.json` and run `devkit-vscode` again. A
setting changed from the UI is lost on the next install.

## Compatibility

| Python | Systems | Editor |
| --- | --- | --- |
| 3.11 to 3.14 | Linux, Windows and macOS | VS Code with the `code` CLI |

## Documentation

| I want to… | Document (Spanish) |
| --- | --- |
| See or change the profiles | [perfiles.json](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/vscode/src/abitech_devkit_vscode/perfiles.json) |
| Sync the agents' configuration | [DevKit CLI](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/README.en.md) |
| See changes by version | [CHANGELOG.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md) |

## Contributing

The steps and what continuous integration checks are in
[CONTRIBUTING.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CONTRIBUTING.md). To report a vulnerability, follow
[SECURITY.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/SECURITY.md).

## License

Copyright © 2026 ABItech Perú. Apache 2.0 license, see [LICENSE](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/vscode/LICENSE).
