# Usar AGENTS.md con otros agentes

Para quien quiere que Codex, Cursor, Copilot u otro agente lea las mismas
reglas que Claude Code. Al terminar, su proyecto tendrá `AGENTS.md` y
`.agents/`, generados desde su repositorio de configuración.

Codex, Cursor, Copilot, Gemini CLI, opencode, Zed y Amp leen `AGENTS.md` y
la carpeta `.agents/`. El adaptador `agents-md` los escribe.

Requiere un proyecto ya sumado, según
[Para usted, a mano](empezar-en-su-maquina.md).

## Qué recibe cada agente

| Qué recibe | Claude Code (`claude`) | `AGENTS.md` (`agents-md`) |
| --- | --- | --- |
| Reglas | por ruta de archivo, con `paths` | un índice que el agente lee a demanda |
| Skills | sí | sí, en `.agents/` |
| Hooks y subagentes | sí | no |
| Escribe en | `~/.claude/`, `CLAUDE.md` y `.claude/` | `AGENTS.md` y `.agents/`; global en `~/.codex/AGENTS.md` y `~/.agents/` |

Las cifras de [Resultados medidos](../explicacion/resultados.md) se
tomaron solo en Claude Code.

<div class="dk-etapa" markdown>

## Declarar el agente

Al terminar este paso, `devkit plan` mostrará los archivos de `AGENTS.md`
que va a crear.

Abra el `devkit.toml` de su repositorio de configuración, como
`~/dev/acme-devkit-config/devkit.toml`. En la tabla del proyecto, sume la
línea `agentes`. Cambie `mi-app` por su proyecto.

```toml title="devkit.toml (fragmento)" hl_lines="4"
[proyectos.mi-app]
modo = "privado"
extends = ["python-cli"]
agentes = ["claude", "agents-md"]
```

Las tres primeras líneas son las que escribió `devkit add`. La línea
marcada es la que hay que sumar.

```bash
devkit plan mi-app
```

Debería ver:

```text
mi-app: 5 cambios
  crear: .agents/.devkit-instalado.json
  crear: .agents/rules/tech/python-testing.md
  crear: .agents/rules/tech/python.md
  cambiar: .git/info/exclude
  crear: AGENTS.md
  aviso: agents-md no carga reglas por ruta; las recibe como índice
  aviso: agents-md no admite hooks; no recibe: hooks
```

Con `agentes` en `[global]`, lo heredan los proyectos que no declaran el
suyo.

</div>

<div class="dk-etapa" markdown>

## Aplicar

Al terminar este paso, el proyecto tendrá `AGENTS.md` con un índice de sus
reglas.

```bash
devkit apply mi-app
```

Debería ver, tras responder `s`:

```text
mi-app: 0 archivos aplicados
mi-app (agents-md): 3 archivos generados; excluido de git: /AGENTS.md, /.agents/
```

La primera línea es de Claude Code, que ya tenía sus reglas. Los 3
archivos son `AGENTS.md` y las dos reglas. El resumen no cuenta
`.agents/.devkit-instalado.json`, el registro del motor, ni
`.git/info/exclude`.

??? detalle "Cómo queda AGENTS.md"

    `AGENTS.md` lleva el `CLAUDE.md` del proyecto y un índice de las
    reglas por ruta.

    ```markdown
    <!-- Generado por devkit desde el repositorio de configuración; no se edita aquí. -->

    ## Reglas por tipo de archivo

    Estas reglas no se cargan solas. Antes de crear o editar un archivo que coincida con un patrón, lea la regla que tiene al lado.

    - `tests/**/*.py`, `**/conftest.py` → `.agents/rules/tech/python-testing.md`
    - `**/*.py`, `pyproject.toml` → `.agents/rules/tech/python.md`
    ```

</div>

<div class="dk-etapa" markdown>

## Comprobar

Al terminar este paso, sabrá que `AGENTS.md` coincide con el repositorio
de configuración.

```bash
devkit status mi-app
```

Debería ver:

```text
mi-app (privado): sin diferencias
mi-app (agents-md): sin diferencias
```

En un proyecto privado, `AGENTS.md` y `.agents/` quedan en
`.git/info/exclude`. En uno compartido se versionan.

</div>

??? detalle "Qué no se toca y el destino global"

    - Un `AGENTS.md` sin la marca de la primera línea es del equipo.
      `apply` lo omite y lo informa como «omitido por ser del proyecto».
    - `.agents/.devkit-instalado.json` registra lo que generó el motor. Al
      quitar `agents-md` de `agentes`, el siguiente `apply` borra solo eso.
    - Con `agents-md` en `[global]`, la base va a `~/.codex/AGENTS.md`, o
      a `$CODEX_HOME/AGENTS.md`, y las skills a `~/.agents/skills/`.
    - No existe una ruta global común a todos los agentes. La de Codex es
      la única que el adaptador escribe.

## Problemas frecuentes

| Síntoma | Causa y arreglo |
| --- | --- |
| `Agente sin adaptador en devkit.toml: codex` | el adaptador cambió de nombre; use `agents-md` |
| El agente no aplica una regla por ruta | lee `AGENTS.md` pero no abre la regla del índice; nómbrela en la tarea |
| `AGENTS.md` no cambia tras `apply` | el archivo es del equipo; quítelo o añada la marca para que lo gestione `devkit` |

## Siguiente paso

- [Escribir un adaptador](escribir-un-adaptador.md), para un agente que no
  lee `AGENTS.md`.
- [Contratos](../referencia/contratos.md), con lo que declara cada
  adaptador.
