<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/imagenes/logo-oscuro.svg">
    <img alt="DevKit VS Code" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/imagenes/logo-claro.svg" height="80">
  </picture>
</p>

<h1 align="center">DevKit VS Code</h1>

<p align="center">Instala perfiles de VS Code por stack con sus extensiones, ajustes y atajos</p>

<p align="center">
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/releases"><img alt="Versión publicada" src="https://img.shields.io/github/v/tag/abitech-dev/abitech-devkit-cli?include_prereleases&sort=semver&style=flat&color=1c6ccc&label=versi%C3%B3n"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/actions/workflows/ci.yml"><img alt="Integración continua" src="https://img.shields.io/github/actions/workflow/status/abitech-dev/abitech-devkit-cli/ci.yml?branch=main&style=flat&label=integraci%C3%B3n%20continua"></a>
  <img alt="Python 3.11 a 3.14" src="https://img.shields.io/badge/python-3.11%20a%203.14-3776ab?style=flat&logo=python&logoColor=white">
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/vscode/LICENSE"><img alt="Licencia Apache 2.0" src="https://img.shields.io/badge/licencia-Apache%202.0-2ea043?style=flat"></a>
</p>

<p align="center">
  <a href="#inicio-rápido">Inicio rápido</a> &nbsp;|&nbsp;
  <a href="#uso">Uso</a> &nbsp;|&nbsp;
  <a href="#documentación">Documentación</a> &nbsp;|&nbsp;
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/vscode/README.en.md">English</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/diagramas/flujo-dark.svg">
  <img alt="devkit-vscode lee perfiles.json y, con la CLI code, crea cada perfil de VS Code con sus extensiones y ajustes" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/diagramas/flujo.svg">
</picture>

Cada stack necesita sus extensiones y ajustes, y repetirlos a mano en cada
equipo los desordena. `perfiles.json` es la fuente y `devkit-vscode` la aplica
en la máquina. Forma parte de DevKit CLI y se instala aparte.

## Qué resuelve

<table>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/perfiles-dark.svg"><img alt="Perfiles" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/perfiles.svg" width="28"></picture><br><strong>Un perfil por stack</strong><br>Laravel, Python, .NET y Frontend, más Default para carpetas sueltas.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/extensiones-dark.svg"><img alt="Extensiones" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/extensiones.svg" width="28"></picture><br><strong>Extensiones de cada perfil</strong><br>Cada perfil instala la base y las de su stack; WSL recibe las mismas.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/ajustes-dark.svg"><img alt="Ajustes" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/ajustes.svg" width="28"></picture><br><strong>Ajustes y atajos</strong><br><code>settings.json</code> y <code>keybindings.json</code> se escriben desde <code>perfiles.json</code>.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/agente-dark.svg"><img alt="Agente" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/packages/vscode/docs/iconos/agente.svg" width="28"></picture><br><strong>Claude Code como agente</strong><br>La IA de VS Code se apaga con <code>chat.disableAIFeatures</code>.
    </td>
  </tr>
</table>

## Inicio rápido

Con la CLI `code` en el PATH:

```bash
uv tool install "git+https://github.com/abitech-dev/abitech-devkit-cli@v0.2.0a11#subdirectory=packages/vscode"
devkit-vscode
```

Crea los perfiles que falten, con una ventana vacía por cada uno, instala sus
extensiones y escribe los ajustes y atajos. Termina con código 1 si alguna
extensión no se instaló.

## Uso

| Perfil | Stacks |
| --- | --- |
| Default | ninguno, para carpetas sueltas y documentos |
| Laravel | laravel-inertia-vue, laravel-package |
| Python | django-api, django-package, python-cli |
| .NET | aspnet-api |
| Frontend | react-spa, angular-spa, astro-site, typescript-cli, typescript-package |

Todos llevan la base, que es Claude Code, WSL, EditorConfig, Error Lens, el
cliente de base de datos, Bruno, draw.io, PDF y Excel. Un producto con backend
y frontend usa el perfil de su backend, que trae ESLint, Prettier y Tailwind.

Cada workspace recuerda su perfil, y se asocia una vez:

```bash
code --profile Laravel ruta/al/proyecto.code-workspace
```

Para cambiar algo se edita `perfiles.json` y se vuelve a correr
`devkit-vscode`. Un ajuste cambiado desde la interfaz se pierde en la
siguiente instalación.

## Compatibilidad

| Python | Sistemas | Editor |
| --- | --- | --- |
| 3.11 a 3.14 | Linux, Windows y macOS | VS Code con la CLI `code` |

## Documentación

| Quiero… | Documento |
| --- | --- |
| Ver o cambiar los perfiles | [perfiles.json](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/vscode/src/abitech_devkit_vscode/perfiles.json) |
| Sincronizar la configuración de los agentes | [DevKit CLI](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/README.md) |
| Ver los cambios por versión | [CHANGELOG.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md) |

## Contribuir

Los pasos y lo que revisa la integración continua figuran en
[CONTRIBUTING.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CONTRIBUTING.md). Para reportar una vulnerabilidad,
sigue [SECURITY.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/SECURITY.md).

## Licencia

Copyright © 2026 ABItech Perú. Licencia Apache 2.0, cuyo texto figura en
[LICENSE](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/vscode/LICENSE).
