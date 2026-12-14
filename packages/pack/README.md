# DevKit Pack

Reglas, skills, hooks, perfiles y prácticas en español para agentes de IA, listos para devkit

<p>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/releases"><img alt="Versión publicada" src="https://img.shields.io/github/v/tag/abitech-dev/abitech-devkit-cli?include_prereleases&sort=semver&style=flat&color=1c6ccc&label=versi%C3%B3n"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/actions/workflows/ci.yml"><img alt="Integración continua" src="https://img.shields.io/github/actions/workflow/status/abitech-dev/abitech-devkit-cli/ci.yml?branch=main&style=flat&label=integraci%C3%B3n%20continua"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/LICENSE"><img alt="Licencia CC BY 4.0" src="https://img.shields.io/badge/licencia-CC%20BY%204.0-2ea043?style=flat"></a>
</p>

<p>
  <a href="#inicio-rápido">Inicio rápido</a> &nbsp;|&nbsp;
  <a href="#contenido">Contenido</a> &nbsp;|&nbsp;
  <a href="#documentación">Documentación</a> &nbsp;|&nbsp;
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.en.md">English</a>
</p>

Es el contenido que `devkit` copia a cada agente. Trae una base que rige
en todo proyecto y una biblioteca de la que cada proyecto elige por perfil.
Forma parte de DevKit CLI, se instala junto al motor y se registra en el
grupo de *entry points* `devkit.packs` con el nombre `abitech`.

## Inicio rápido

```bash
uv tool install "git+https://github.com/abitech-dev/abitech-devkit-cli@v0.2.0a11" \
  --with "abitechdev-devkit-pack @ git+https://github.com/abitech-dev/abitech-devkit-cli@v0.2.0a11#subdirectory=packages/pack"
```

El repositorio de configuración lo declara en su `devkit.toml`:

```toml
paquetes = ["abitech"]
```

Las carpetas `global/`, `library/`, `profiles/` y `agents/` de ese
repositorio van por encima del pack, para sumar piezas propias o
reemplazar alguna.

### Como plugin de Claude Code

Sin devkit, las skills, el subagente y los hooks llegan como plugin, desde
una sesión de Claude Code:

```text
/plugin marketplace add abitech-dev/abitech-devkit-cli
/plugin install abitech@abitech-devkit
```

Las reglas no viajan en el plugin, porque Claude Code no admite reglas con
`paths` en un plugin; para ellas se usa devkit. Con devkit ya instalado no
hace falta, y los dos juntos corren cada hook dos veces.

## Contenido

| Carpeta | Qué trae |
| --- | --- |
| `global/rules/core` | 9 reglas de toda sesión: conducta, nombres, comentarios, commits, idioma, seguridad, diseño e instrucciones |
| `global/rules/tech` | 5 reglas transversales: integración continua, documentación, README, repositorio y pruebas |
| `global/hooks` | revisión de comentarios y de mensajes de commit, y formato del archivo editado |
| `global/skills` | 7 skills de procedimiento, como probar un cambio o preparar un repositorio |
| `library/tech` | 36 reglas por tecnología (backend, frontend, infra, paquetes y pruebas) con sus casos |
| `library/practices` | 12 prácticas de ramas, ambientes y publicación |
| `library/skills` | 2 skills que un proyecto elige |
| `profiles` | 11 perfiles por stack, de `laravel-inertia-vue` a `typescript-package` |
| `agents/claude` | ajustes y subagente propios de Claude Code |

## Documentación

| Quiero… | Documento |
| --- | --- |
| Sincronizar la configuración de los agentes | [DevKit CLI](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/README.md) |
| Ver qué choca o qué requiere cada pieza | [catalog.json](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/src/abitech_devkit_pack/library/catalog.json) |
| Ver los cambios por versión | [CHANGELOG.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md) |

## Contribuir

Los pasos y lo que revisa la integración continua figuran en
[CONTRIBUTING.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CONTRIBUTING.md). Para reportar una vulnerabilidad,
sigue [SECURITY.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/SECURITY.md).

## Licencia

Copyright © 2026 ABItech Perú. Licencia Creative Commons Atribución 4.0
Internacional, cuyo texto figura en
[LICENSE](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/LICENSE).
