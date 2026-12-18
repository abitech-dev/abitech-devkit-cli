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

1. Las reglas comunes se guardan en `global/` y las de cada proyecto en
   `projects/<proyecto>/`. Cambian por PR.
2. `devkit apply` las copia a la carpeta global del agente y a la del
   proyecto. `paquetes` en `devkit.toml` suma, si los nombra, los packs de
   reglas instalados.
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

## Reglas comunes

Cada archivo o carpeta de `global/` que nombra `rutas` en `[global]` llega a
`~/.claude/` con `devkit apply global`. `global/rules/core/00-ejemplo.md`
muestra el formato y se reemplaza por las reglas propias.

## Proyectos

Cada proyecto se declara en `devkit.toml` y guarda su `CLAUDE.md` en
`projects/<proyecto>/`, a partir de `projects/_plantilla/`.

```toml
[proyectos.mi-proyecto]
modo = "privado"
```

Las reglas de un proyecto privado no entran en su git. Las de uno
compartido, sí.

## Uso

| Comando | Para qué |
| --- | --- |
| `devkit status .` | Ver si el proyecto de la carpeta actual difiere de este repositorio |
| `devkit apply <proyecto>` | Copiar las reglas al proyecto |
| `devkit pull <proyecto> --pr` | Proponer aquí una regla mejorada en el proyecto |
| `devkit check <proyecto>` | Revisar el formato de las reglas y cuánto pesan |

## Estructura

```text
devkit.toml        reglas comunes y proyectos
global/            reglas comunes de la organización
projects/          CLAUDE.md y reglas propias de cada proyecto
requirements.txt   versión de devkit
```

## Licencia

Quien administra el repositorio elige la licencia, la guarda en `LICENSE` y
la nombra aquí.
