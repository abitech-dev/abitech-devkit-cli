# DevKit Pack

Reglas, skills y hooks base para devkit, con una biblioteca por stack (Laravel, Django, React, Vue y más)

<p>
  <a href="https://pypi.org/project/abitechdev-devkit-pack/"><img alt="Versión publicada" src="https://img.shields.io/pypi/v/abitechdev-devkit-pack?style=flat&color=1c6ccc&label=versi%C3%B3n"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/actions/workflows/ci.yml"><img alt="Integración continua" src="https://img.shields.io/github/actions/workflow/status/abitech-dev/abitech-devkit-cli/ci.yml?branch=main&style=flat&label=integraci%C3%B3n%20continua"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/LICENSE"><img alt="Licencia Apache 2.0" src="https://img.shields.io/badge/licencia-Apache%202.0-2ea043?style=flat"></a>
</p>

<p>
  <a href="#inicio-rápido">Inicio rápido</a> &nbsp;|&nbsp;
  <a href="#qué-impone-y-cómo-cambiarlo">Qué impone</a> &nbsp;|&nbsp;
  <a href="#contenido">Contenido</a> &nbsp;|&nbsp;
  <a href="#documentación">Documentación</a> &nbsp;|&nbsp;
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.en.md">English</a>
</p>

Es el contenido que `devkit` copia a cada agente. Trae una base que rige
en todo proyecto y una biblioteca de la que cada proyecto elige por perfil.
Forma parte de DevKit CLI, se instala junto al motor y se registra en el
grupo de *entry points* `devkit.packs` con el nombre `estandar`.

## Para quién es

Para equipos que escriben código, commits y documentación en español y
trabajan con Claude Code; otros agentes reciben las reglas por `AGENTS.md`.
Sus perfiles cubren Laravel con Inertia y Vue, Django, React, Angular,
Astro, ASP.NET Core, paquetes de Laravel, Django y TypeScript, y CLI de
Python y TypeScript.

No le conviene a un equipo que escribe en inglés o que ya tiene otra norma
de commits y comentarios. Ese equipo reemplaza esas piezas o empieza con
`devkit init` sin pack.

## Inicio rápido

```bash
uv tool install abitechdev-devkit --with abitechdev-devkit-pack
```

El repositorio de configuración lo declara en su `devkit.toml`:

```toml
paquetes = ["estandar"]
```

Las carpetas `global/`, `library/`, `profiles/` y `agents/` de ese
repositorio van por encima del pack, para sumar piezas propias o
reemplazar alguna.

Los hooks llaman a `python`. En una máquina que solo trae `python3`, como
macOS o muchas distribuciones de Linux, `devkit apply global` los registra
con `python3`. Un proyecto compartido conserva `python`, porque su
`settings.json` lo usa todo el equipo; `devkit doctor` avisa del caso.

## Qué impone y cómo cambiarlo

Cada pieza se reemplaza con un archivo de la misma ruta en `global/` del
repositorio de configuración, o con un pack propio declarado antes en `paquetes`. Para quitar
una regla de la base, `rutas` nombra los archivos que sí se instalan en
lugar de su carpeta.

| Pieza | Qué impone | Cómo cambiarlo |
| --- | --- | --- |
| `core/04` | español en código, mensajes, interfaz y commits | la misma ruta en `global/rules/core/`, o fuera de `rutas` |
| `core/03` y hook `check_commit_message.py` | Conventional Commits con ámbito, asunto de hasta 50 caracteres y sin coautoría de IA; el hook rechaza el commit | la misma ruta para la regla y el hook; sin `verificador_de_commits`, `apply` no instala el hook de git |
| `core/02` y hook `check_comments.py` | comentarios sin historia, de hasta 80 caracteres por línea y 2 líneas seguidas | la misma ruta; las frases propias de un proyecto van en `.claude/hooks/comment-phrases.txt` |
| `core/00`, `01`, `05`, `06`, `07` y `08` | conducta, nombres, seguridad, dónde va cada pieza, diseño con prueba primero y cómo escribir instrucciones | la misma ruta, o fuera de `rutas` |
| `rules/tech` | integración continua, documentación, README, repositorio y pruebas | la misma ruta, o fuera de `rutas` |
| Hooks `format_edited_file.py`, `check_config_drift.py` y `select_github_account.py` | formato del archivo editado, aviso de desfase y cuenta de `gh` según el remoto al abrir sesión | una clave `hooks` propia en `agents/claude/settings.json` del repositorio de configuración, que reemplaza la del pack |
| `permissions` de `settings.json` | pide permiso antes de comandos destructivos y de leer `.env`; niega leer claves privadas | una clave `permissions` propia en `agents/claude/settings.json` del repositorio de configuración |
| Biblioteca por perfil | las reglas del stack de cada proyecto | `menos` y `mas` en el proyecto, o un perfil propio en `profiles/` |
| Revisión de `check` | avisa de historial, títulos en mayúsculas y prosa de más de 80 caracteres en reglas propias | solo avisa; no cambia el código de salida |

El pack no habilita plugins de Claude Code. Quien los quiera los declara
en `enabledPlugins` de `agents/claude/settings.json` del repositorio de configuración, sin
copiar el resto del archivo.

## Contenido

| Carpeta | Qué trae |
| --- | --- |
| `global/rules/core` | 9 reglas de toda sesión: conducta, nombres, comentarios, commits, idioma, seguridad, diseño e instrucciones |
| `global/rules/tech` | 5 reglas transversales: integración continua, documentación, README, repositorio y pruebas |
| `global/hooks` | 5 hooks que revisan comentarios y mensajes de commit, dan formato al archivo editado y, al abrir sesión, avisan del desfase y eligen la cuenta de `gh` |
| `global/skills` | 7 skills de procedimiento, como probar un cambio o preparar un repositorio |
| `library/tech` | 36 reglas por tecnología (backend, frontend, infra, paquetes y pruebas) con sus casos |
| `library/practices` | 12 prácticas de ramas, ambientes y publicación |
| `library/skills` | 2 skills que un proyecto elige |
| `library/mcp` | 1 servidor MCP que un proyecto elige, `laravel-boost` |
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
siga [SECURITY.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/SECURITY.md).

## Licencia

Copyright © 2026 ABItech Perú. Licencia Apache 2.0, cuyo texto figura en
[LICENSE](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/LICENSE).
