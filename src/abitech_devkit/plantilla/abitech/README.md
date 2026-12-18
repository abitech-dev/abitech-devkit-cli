<h1 align="center">__REPOSITORIO__</h1>

<p align="center">Reglas de los agentes de IA para los proyectos de __ORGANIZACION__</p>

<p align="center">
  <img alt="Agentes Claude Code, Codex, Cursor y Copilot" src="https://img.shields.io/badge/agentes-Claude_Code_%C2%B7_Codex_%C2%B7_Cursor_%C2%B7_Copilot-555?style=flat">
</p>

<p align="center">
  <a href="#arquitectura">Arquitectura</a> &nbsp;|&nbsp;
  <a href="#inicio-rápido">Inicio rápido</a> &nbsp;|&nbsp;
  <a href="#proyectos">Proyectos</a> &nbsp;|&nbsp;
  <a href="#uso">Uso</a>
</p>

Este repositorio guarda las reglas que siguen los agentes de IA, como Claude
Code o Codex, en cada proyecto de __ORGANIZACION__. No contiene el código de
los proyectos.

## Arquitectura

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagramas/flujo-dark.svg">
  <img alt="devkit toma las reglas de este repositorio y del pack abitech, las copia a la carpeta global y al proyecto, y el agente de IA las lee al abrir" src="docs/diagramas/flujo.svg">
</picture>

1. Las reglas de cada proyecto se guardan aquí y cambian por PR.
2. `devkit apply` las junta con las reglas comunes del
   [pack abitech](https://github.com/abitech-dev/abitech-devkit-cli) y las
   copia a la carpeta global del agente y a la del proyecto.
3. El agente de IA las lee al abrir el proyecto. Claude Code recibe
   `.claude/`, y Codex, Cursor, Copilot y otros leen `AGENTS.md`.
4. `devkit pull --pr` devuelve aquí, como PR, una regla mejorada en el
   proyecto.

## Inicio rápido

Requiere [uv](https://docs.astral.sh/uv/), git y el agente de IA instalado.

```bash
git clone <url de este repositorio> __REPOSITORIO__
uv tool install abitechdev-devkit --with-requirements __REPOSITORIO__/requirements.txt
devkit join __REPOSITORIO__
devkit apply global
```

En la carpeta de cada proyecto clonado, `devkit add` la anota en
`~/.config/devkit/machine.toml`; si la carpeta se llama distinto que el
proyecto, se indica con `--nombre`. Luego recibe sus reglas con
`devkit apply <proyecto>`.

Si un `git pull` cambia `requirements.txt`, se repite `uv tool install` con
`--force`.

## Proyectos

Cada proyecto se declara en `devkit.toml` con su stack y guarda su
`CLAUDE.md` en `projects/<proyecto>/`, a partir de `projects/_plantilla/`.

```toml
[proyectos.mi-proyecto]
modo = "privado"
extends = ["laravel-inertia-vue"]
```

Las reglas de un proyecto privado no entran en su git. Las de uno
compartido, sí.

## Reglas propias

Una regla en `global/` con la misma ruta que una del pack la reemplaza, por
ejemplo `global/rules/core/04-language-standards.md`. Un conjunto grande de
reglas propias se publica como pack y se declara antes de `abitech` en
`paquetes`.

## Uso

| Comando | Para qué |
| --- | --- |
| `devkit status .` | Ver si el proyecto de la carpeta actual difiere de este repositorio |
| `devkit apply <proyecto>` | Copiar las reglas al proyecto |
| `devkit pull <proyecto> --pr` | Proponer aquí una regla mejorada en el proyecto |
| `devkit check <proyecto>` | Revisar el formato de las reglas y cuánto pesan |

## Estructura

```text
devkit.toml        stack y reglas que elige cada proyecto
projects/          CLAUDE.md y reglas propias de cada proyecto
global/            reglas que reemplazan a las del pack
docs/diagramas/    diagrama de arquitectura
requirements.txt   versión de devkit
```

## Licencia

Quien administra el repositorio elige la licencia, la guarda en `LICENSE` y
la nombra aquí.
