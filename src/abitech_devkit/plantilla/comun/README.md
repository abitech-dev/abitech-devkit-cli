<h1 align="center">__REPOSITORIO__</h1>

<p align="center">Reglas de los agentes de IA para los proyectos de __ORGANIZACION__</p>

Este repositorio guarda las reglas que siguen Claude Code y otros agentes de
IA en los proyectos de __ORGANIZACION__; no contiene su código. Se configura
una vez por máquina y después se mantiene al día con dos comandos.

## Inicio rápido

Requiere [uv](https://docs.astral.sh/uv/), git, Claude Code y acceso a este
repositorio. Los comandos se escriben en una terminal abierta en la carpeta de
sus proyectos.

1. Abra Claude Code una vez y ciérrelo, para que cree la carpeta `~/.claude`.

2. Clone este repositorio e instale devkit:

   ```bash
   git clone <url de este repositorio> __REPOSITORIO__
   uv tool install abitechdev-devkit --with-requirements __REPOSITORIO__/requirements.txt
   ```

3. Conecte devkit con este repositorio y copie las reglas comunes:

   ```bash
   devkit join __REPOSITORIO__
   devkit apply global
   ```

   `apply` muestra el plan y pide confirmar.

4. Clone su proyecto junto a este repositorio y anote su carpeta desde ella:

   ```bash
   cd mi-proyecto
   devkit add
   ```

   Si la carpeta se llama distinto que el proyecto, agregue
   `--nombre <proyecto>`.

5. Copie las reglas al proyecto:

   ```bash
   devkit apply mi-proyecto
   ```

   `devkit check mi-proyecto` debe terminar sin errores. Desde ese momento,
   el agente sigue las reglas al abrir el proyecto.

## Mantener las reglas al día

`devkit status .` avisa cuando este repositorio tiene reglas nuevas sin
traer. Se traen desde la carpeta del proyecto:

```bash
git -C ../__REPOSITORIO__ pull
devkit apply .
```

Si el `git pull` cambió `requirements.txt`, repita el `uv tool install` del
paso 2 con `--force`.

## Dar de alta un proyecto

Desde la carpeta del proyecto nuevo, `devkit add` propone las reglas de su
stack y lo declara en `devkit.toml`. Luego se copian y se proponen como PR:

```bash
devkit add --modo compartido
devkit apply mi-proyecto
devkit save mi-proyecto --pr
```

La rama lleva la declaración, su huella en `devkit.lock` y
`projects/mi-proyecto/`. Tras fusionar el PR, `git pull` la trae aquí.

Cada proyecto se declara así en `devkit.toml`, con su `CLAUDE.md` en
`projects/<proyecto>/`, a partir de `projects/_plantilla/`:

```toml
__EJEMPLO__
```

Un proyecto compartido versiona sus reglas en su git; uno privado, no.

__REGLAS__

## Uso

| Comando | Para qué |
| --- | --- |
| `devkit status .` | Ver si el proyecto de la carpeta actual difiere de aquí |
| `devkit plan <proyecto>` | Ver qué cambiaría `apply`, sin escribir |
| `devkit apply <proyecto>` | Copiar las reglas al proyecto |
| `devkit save <proyecto> --pr` | Proponer como PR una regla mejorada en el proyecto |
| `devkit check <proyecto>` | Revisar el formato de las reglas y cuánto pesan |

## Cómo funciona

__ARQUITECTURA__
3. El agente de IA las lee al abrir el proyecto. Claude Code recibe
   `.claude/`, y Codex, Cursor, Copilot y otros leen `AGENTS.md`.
4. `devkit save --pr` devuelve aquí, como PR, una regla mejorada en el
   proyecto.

## Documentación

| Quiero… | Documento |
| --- | --- |
| Ver todos los comandos | [Referencia de comandos](https://abitech-dev.github.io/abitech-devkit-cli/referencia/comandos/) |
| Cambiar las reglas que recibe un proyecto | [Referencia de devkit.toml](https://abitech-dev.github.io/abitech-devkit-cli/referencia/devkit-toml/) |
| Entender cómo está organizado | [Cómo funciona](https://abitech-dev.github.io/abitech-devkit-cli/explicacion/arquitectura/) |

## Estructura

```text
__ESTRUCTURA__
```

## Contribuir

Todo cambio entra por PR, con la CI en verde. `.github/CODEOWNERS` dice quién
lo aprueba.

## Licencia

Copyright © __ANIO__ __ORGANIZACION__. Todos los derechos reservados.
