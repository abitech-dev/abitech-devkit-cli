<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-oscuro.svg">
    <img alt="DevKit CLI" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-claro.svg" height="80">
  </picture>
</p>

<h1 align="center">DevKit CLI</h1>

<p align="center">Sincroniza reglas, skills y hooks de agentes de IA entre una configuración central y cada proyecto</p>

<p align="center">
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/releases"><img alt="Versión publicada" src="https://img.shields.io/github/v/tag/abitech-dev/abitech-devkit-cli?include_prereleases&sort=semver&style=flat&color=1c6ccc&label=versi%C3%B3n"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/actions/workflows/ci.yml"><img alt="Integración continua" src="https://img.shields.io/github/actions/workflow/status/abitech-dev/abitech-devkit-cli/ci.yml?branch=main&style=flat&label=integraci%C3%B3n%20continua"></a>
  <img alt="Python 3.11 a 3.14" src="https://img.shields.io/badge/python-3.11%20a%203.14-3776ab?style=flat&logo=python&logoColor=white">
  <a href="https://scorecard.dev/viewer/?uri=github.com/abitech-dev/abitech-devkit-cli"><img alt="OpenSSF Scorecard" src="https://img.shields.io/ossf-scorecard/github.com/abitech-dev/abitech-devkit-cli?style=flat&label=openssf%20scorecard"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/LICENSE"><img alt="Licencia Apache 2.0" src="https://img.shields.io/badge/licencia-Apache%202.0-2ea043?style=flat"></a>
</p>

<p align="center">
  <a href="#inicio-rápido">Inicio rápido</a> &nbsp;|&nbsp;
  <a href="#uso">Uso</a> &nbsp;|&nbsp;
  <a href="#documentación">Documentación</a> &nbsp;|&nbsp;
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/README.en.md">English</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/diagramas/flujo-dark.svg">
  <img alt="devkit copia del repositorio central a la carpeta global de cada agente y a cada proyecto, y trae de vuelta lo editado allí" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/diagramas/flujo.svg">
</picture>

Un agente de IA solo carga lo que está en su carpeta, así que una regla
enlazada desde fuera nunca llega. `devkit` copia a cada destino, la carpeta
global del agente y cada proyecto, lo que le corresponde, y trae de vuelta lo
que se editó allí.

## Qué resuelve

<table>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/destinos-dark.svg"><img alt="Destinos" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/destinos.svg" width="28"></picture><br><strong>Una fuente, varios destinos</strong><br>La carpeta global de cada agente y cada proyecto reciben solo lo suyo.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/ida-y-vuelta-dark.svg"><img alt="Ida y vuelta" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/ida-y-vuelta.svg" width="28"></picture><br><strong>Ida y vuelta</strong><br><code>pull</code> trae lo editado en un proyecto y <code>status</code> muestra la diferencia antes.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/organizaciones-dark.svg"><img alt="Organizaciones" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/organizaciones.svg" width="28"></picture><br><strong>Una configuración por organización</strong><br>Cada organización guarda la suya en un repositorio propio.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/privado-dark.svg"><img alt="Privado o compartido" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/privado.svg" width="28"></picture><br><strong>Privado o compartido</strong><br>Un proyecto privado queda fuera de su git; uno compartido se versiona.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/costo-dark.svg"><img alt="Costo de contexto" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/costo.svg" width="28"></picture><br><strong>Costo de contexto</strong><br><code>check</code> valida las reglas y mide los tokens que carga cada archivo.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/agentes-dark.svg"><img alt="Agentes" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/agentes.svg" width="28"></picture><br><strong>Claude Code y AGENTS.md</strong><br>Un adaptador por formato; Codex, Cursor, Copilot y otros leen el <code>AGENTS.md</code> y las skills de <code>.agents/</code>.
    </td>
  </tr>
</table>

## Inicio rápido

```bash
uv tool install git+https://github.com/abitech-dev/abitech-devkit-cli@v0.2.0a10
devkit doctor
```

Con el repositorio central indicado, `status` lista lo que difiere en cada
destino:

```bash
devkit --central ~/dev/devkit-config status
```

## Uso

| Comando | Para qué |
| --- | --- |
| `devkit status [destino]` | diferencias entre el repositorio central y cada destino |
| `devkit plan [destino]` | lo que `apply` crearía, cambiaría o borraría, sin escribir |
| `devkit apply [destino]` | muestra el plan y, confirmado o con `--si`, copia la versión guardada |
| `devkit pull [destino]` | trae al repositorio lo editado en el destino |
| `devkit check [proyecto]` | validador y costo de contexto de cada proyecto |
| `devkit test <proyecto>` | casos de comportamiento de las reglas |
| `devkit migrate` | pasa `devkit.json` y los `devkit.lock.json` a `devkit.toml` y `devkit.lock` |
| `devkit doctor` | versiones y rutas que necesita el motor |

El destino es `global`, un proyecto o `todo`, el valor por defecto. Cada verbo
admite su alias en español: `estado`, `planificar`, `restaurar`, `guardar`,
`validar`, `probar` y `migrar`.

Cada repositorio de configuración, el central y cada organización, declara
sus proyectos en `devkit.toml` y guarda en `devkit.lock` la huella de cada
pieza que adoptaron. `devkit check` valida los dos, los perfiles y el
catálogo con los JSON Schema de
[`src/abitech_devkit/esquemas/`](src/abitech_devkit/esquemas/).

La base, la biblioteca y los perfiles pueden venir de un pack, que es un
paquete registrado en el grupo de *entry points* `devkit.packs`. Solo se usan
los que nombra `paquetes = ["<pack>"]` en `devkit.toml`, porque sus hooks
corren en la máquina. Las carpetas `global/`, `library/`, `profiles/` y
`agents/` del repositorio central van por encima del pack. Así una
organización suma piezas privadas o reemplaza las del pack. El pack de
abitech, con reglas, skills y perfiles en español, está en
[packages/pack](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.md).
Sus skills, subagente y hooks también se instalan sin devkit, como plugin
de Claude Code, con `/plugin install abitech --marketplace abitech-dev/abitech-devkit-cli`.

Lo que cambia de una máquina a otra va en `~/.config/devkit/machine.toml`,
o bajo `$XDG_CONFIG_HOME`, y nunca en el repositorio de configuración:

```toml
central = "~/dev/devkit-config"
espejos = ["//wsl.localhost/Ubuntu/home/persona/.claude"]

[organizaciones]
acme = "~/dev/acme-devkit-config"

[destinos]
mi-proyecto = "~/dev/mi-proyecto"
```

El repositorio central se busca en este orden: `--central`, la variable
`DEVKIT_CENTRAL`, la clave `central` y la carpeta actual hacia arriba. Un
proyecto sin destino en la máquina se omite.

## Compatibilidad

| Python | Sistemas | Agentes |
| --- | --- | --- |
| 3.11 a 3.14 | Linux, Windows y macOS | Claude Code y los agentes que leen `AGENTS.md` |

Otro agente se suma con un paquete que registre su adaptador en el grupo de
*entry points* `devkit.adaptadores`. El motor rechaza un adaptador de otra
versión del contrato con un mensaje que nombra el paquete.

## Documentación

| Quiero… | Documento |
| --- | --- |
| Aprender a usarlo, con tutorial, guías y referencia | [Sitio de documentación](https://abitech-dev.github.io/abitech-devkit-cli/) |
| Usar la base y la biblioteca en español | [packages/pack](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.md) |
| Instalar los perfiles de VS Code | [packages/vscode](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/vscode/README.md) |
| Saber por qué se publica así | [ADR 0001](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/docs/decisiones/0001-ramas-y-publicacion.md) |
| Ver los cambios por versión | [CHANGELOG.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md) |

## Contribuir

Los pasos y lo que revisa la integración continua figuran en
[CONTRIBUTING.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CONTRIBUTING.md). Para reportar una vulnerabilidad, sigue
[SECURITY.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/SECURITY.md). Quien participa acepta el
[código de conducta](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CODE_OF_CONDUCT.md).

## Licencia

Copyright © 2026 ABItech Perú. Licencia Apache 2.0, cuyo texto figura en
[LICENSE](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/LICENSE).
