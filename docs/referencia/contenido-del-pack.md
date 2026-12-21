# Contenido del pack

Para consultar qué reglas, skills, hooks, permisos y perfiles trae el pack
`estandar` (`abitechdev-devkit-pack`). Al terminar, sabrá qué impone cada
pieza y cómo se cambia desde su repositorio de configuración, sin tocar el
pack.

1. [Carpetas](#carpetas)
2. [La base](#la-base), que llega a `~/.claude`
3. [La biblioteca](#la-biblioteca), de la que cada proyecto elige
4. [Perfiles](#perfiles), por stack
5. [Cómo se cambia una pieza](#cómo-se-cambia-una-pieza)

## Carpetas

| Carpeta | Piezas | Qué trae |
| --- | --- | --- |
| `global/rules/core` | 9 | reglas de toda sesión |
| `global/rules/tech` | 5 | reglas transversales de documentación, repositorio, integración continua y pruebas |
| `global/hooks` | 5 | hooks de Claude Code y el verificador de commits |
| `global/skills` | 7 | skills de procedimiento de la base |
| `library/tech` | 36 | reglas por tecnología, en cinco familias |
| `library/practices` | 12 | prácticas de ramas, ambientes y publicación |
| `library/skills` | 2 | skills que un proyecto elige |
| `library/mcp` | 1 | servidores MCP que un proyecto elige |
| `profiles` | 11 | perfiles por stack |

Una prueba del pack compara estos conteos con sus archivos.

## La base

Llega a `~/.claude` con `devkit apply global` y vale en todo proyecto.

| Regla | Qué fija |
| --- | --- |
| `core/00-core-philosophy` | respuestas directas, sin relleno, y verificar antes de dar algo por hecho |
| `core/01-naming-conventions` | nombres en el idioma del negocio, predicados para booleanos y repositorios en kebab-case |
| `core/02-comment-standards` | comentarios que dicen el porqué, sin historia, de hasta 80 caracteres por línea |
| `core/03-git-commits` | Conventional Commits con ámbito, en imperativo, sin coautoría de IA |
| `core/04-language-standards` | español en dominio, comentarios, mensajes, interfaz y commits |
| `core/05-security-baseline` | secretos fuera del código, entradas validadas y autorización en el servidor |
| `core/06-ai-instructions` | dónde va cada pieza de la configuración del agente |
| `core/07-design-principles` | la solución más simple, sin duplicar reglas, con prueba primero |
| `core/08-instruction-writing` | cómo se escribe una regla para que el agente la cumpla |
| `tech/continuous-integration` | las mismas comprobaciones en local y en la integración continua |
| `tech/documentation` | un documento por necesidad del lector, según Diátaxis |
| `tech/readme` | qué lleva un README y en qué orden |
| `tech/repository` | ficha, licencia, versiones y changelog |
| `tech/testing` | qué prueba exige cada capa |

| Hook | Cuándo corre | Qué hace |
| --- | --- | --- |
| `check_commit_message.py` | antes de un `git commit` del agente y en el hook `commit-msg` de git | rechaza el mensaje que incumple `core/03` |
| `check_comments.py` | tras cada edición del agente | avisa de comentarios nuevos que incumplen `core/02` |
| `format_edited_file.py` | tras cada edición del agente | da formato al archivo con la herramienta del proyecto |
| `check_config_drift.py` | al abrir sesión | avisa si la configuración difiere de la guardada o falta un `git pull` |
| `select_github_account.py` | al abrir sesión | elige la cuenta de `gh` según el remoto del repositorio |

Los permisos de `settings.json` piden confirmación antes de leer o editar
`.env`, de un `git push` y de comandos destructivos como `rm -rf`,
`git reset --hard` o `migrate:fresh`. Niegan leer claves privadas y
`~/.ssh`. El pack no habilita plugins de Claude Code.

| Skill | Para qué |
| --- | --- |
| `adding-projects` | dar de alta un proyecto conversando con el agente |
| `choosing-delivery-strategy` | elegir ramas, ambientes y forma de publicar |
| `committing-changes` | agrupar cambios en commits atómicos |
| `configuring-ai-setup` | crear o revisar reglas, skills y hooks |
| `preparing-repositories` | escribir el README, la licencia y el changelog |
| `testing-changes` | probar un cambio y correr las comprobaciones de calidad |
| `writing-documentation` | escribir y ordenar la documentación |

## La biblioteca

Cada proyecto elige sus reglas con un perfil y las ajusta con `mas` y
`menos`. Cada regla de `library/tech` carga solo al tocar un archivo de su
ruta. Por ejemplo, `mas = ["http-client"]` suma la regla del cliente HTTP.

| Familia | Reglas |
| --- | --- |
| `backend` | `aspnet-core`, `blade`, `channels`, `django`, `drf`, `http-client`, `inertia`, `laravel`, `octane`, `python` |
| `frontend` | `accessibility`, `analytics`, `angular`, `astro`, `performance`, `react`, `react-hook-form`, `seo`, `tailwind`, `tanstack-query`, `typescript`, `ux-ui`, `vue` |
| `infra` | `bruno-collections`, `web-security` |
| `packages` | `laravel-package`, `npm-package`, `python-package` |
| `testing` | `angular-testing`, `browser-testing`, `dotnet-testing`, `laravel-testing`, `python-testing`, `react-testing`, `typescript-testing`, `vue-testing` |

| Práctica | Opciones |
| --- | --- |
| `branching` | `environment-branches`, `git-flow`, `github-flow`, `production-branch`, `release-flow`, `trunk-based` |
| `environments` | `local-dev-uat-prod`, `local-prod`, `local-uat-prod` |
| `release` | `merge-to-main`, `reviewer`, `tag` |

Las skills que un proyecto elige son `creating-laravel-endpoints` y
`resolving-qa-observations`.

El servidor MCP que un proyecto elige es `laravel-boost`, que pide
`laravel/boost` instalado en el proyecto. Ningún perfil lo trae, porque
sin ese paquete el servidor no arranca; se suma con `mas`, según
[Usar servidores MCP](../guias/usar-servidores-mcp.md).

## Perfiles

Un perfil es una lista con nombre de piezas de la biblioteca para un
stack. `devkit detect` propone el que mejor cubre el proyecto, como
`extends = ["laravel-inertia-vue"]`.

| Perfil | Stack | Reglas |
| --- | --- | --- |
| `laravel-inertia-vue` | Laravel con Inertia y Vue | `laravel`, `inertia`, `vue`, `http-client`, `ux-ui`, `accessibility`, `laravel-testing`, `vue-testing` y la skill `creating-laravel-endpoints` |
| `laravel-package` | paquete de Laravel | `laravel`, `laravel-package`, `laravel-testing` |
| `django-api` | API de Django | `django`, `drf` |
| `django-package` | paquete de Django | `python`, `python-testing`, `python-package`, `django` |
| `python-cli` | CLI de Python | `python`, `python-testing` |
| `react-spa` | React | `react`, `typescript`, `tailwind`, `tanstack-query`, `react-hook-form`, `react-testing`, `ux-ui`, `accessibility` |
| `angular-spa` | Angular | `angular`, `angular-testing`, `typescript` |
| `astro-site` | sitio en Astro | `astro`, `tailwind`, `accessibility`, `seo`, `performance`, `analytics`, `web-security`, `browser-testing` |
| `aspnet-api` | API de ASP.NET Core | `aspnet-core`, `dotnet-testing` |
| `typescript-cli` | CLI de TypeScript | `typescript`, `typescript-testing`, `npm-package` |
| `typescript-package` | paquete de TypeScript | `typescript`, `typescript-testing`, `npm-package` |

## Cómo se cambia una pieza

| Para | Cómo |
| --- | --- |
| Reemplazar una regla, un hook o una skill | un archivo con la misma ruta en `global/` o `library/` del repositorio de configuración |
| Quitar una regla de la base | `rutas` de `[global]` nombra los archivos que sí se instalan, en lugar de su carpeta |
| Quitar o sumar una regla de un proyecto | `menos` y `mas` en su tabla de `devkit.toml` |
| Cambiar los hooks o los permisos | una clave `hooks` o `permissions` propia en `agents/claude/settings.json` del repositorio de configuración |
| No instalar el hook `commit-msg` de git | quitar `verificador_de_commits` de `[global]` |
| Cambiar todo el estándar | un pack propio declarado antes de `estandar` en `paquetes`, según [Crear un pack](../guias/crear-un-pack.md) |

### Reemplazar una regla

Una regla en `global/` con la misma ruta que una del pack la reemplaza.
Las demás reglas del pack siguen llegando, con sus actualizaciones.

```text title="Estructura"
acme-devkit-config/
  global/rules/core/04-language-standards.md
```

`devkit plan global` muestra el cambio antes de aplicarlo.

### Quitar una regla de la base

En lugar de la carpeta, `rutas` nombra cada archivo que sí se instala. La
regla que no figura deja de llegar a `~/.claude`.

```toml title="devkit.toml (fragmento)"
[global]
rutas = [
    "rules/core/00-core-philosophy.md",
    "rules/core/03-git-commits.md",
    "rules/tech",
    "hooks",
]
```

### Editar una regla del pack desde un proyecto

`devkit save` no guarda una regla que viene del pack, porque la próxima
versión del pack la pisaría. Copie el archivo a la misma ruta en `global/`
o `library/` del repositorio de configuración. El original está en
[packages/pack](https://github.com/abitech-dev/abitech-devkit-cli/tree/main/packages/pack/src/abitech_devkit_pack),
en sus carpetas `global/` y `library/`. Esa copia va por encima del
pack y `save` la guarda allí.

La tabla «Qué impone y cómo cambiarlo» del
[README del pack](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.md#qué-impone-y-cómo-cambiarlo)
detalla cada pieza.
