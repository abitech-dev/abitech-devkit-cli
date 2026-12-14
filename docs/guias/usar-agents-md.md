# Usar AGENTS.md con otros agentes

Para quien trabaja con Codex, Cursor, Copilot, Gemini CLI, opencode, Zed o
Amp además de Claude Code. El adaptador `agents-md` escribe, desde la
misma fuente, un `AGENTS.md` y la carpeta `.agents/` que esos agentes leen.

!!! note "Requisitos"

    - Un repositorio central que ya restaura proyectos
      ([tutorial](../tutoriales/primer-repositorio-central.md)).
    - `devkit` 0.2.0a10 o posterior; antes el adaptador se llamaba `codex`.

## 1. Declarar el agente en el proyecto

En `devkit.toml`, dentro del proyecto:

```toml
[proyectos.otra-app]
modo = "compartido"
mas = ["python"]
agentes = ["claude", "agents-md"]
```

Con `agentes` en `[global]`, lo heredan todos los proyectos que no
declaran el suyo.

## 2. Ver el plan

```bash
devkit plan otra-app
```

```text title="Salida"
otra-app: 3 cambios
  crear: .agents/.devkit-instalado.json
  crear: .agents/rules/tech/python.md
  crear: AGENTS.md
  aviso: agents-md no carga reglas por ruta; las recibe como índice
```

## 3. Aplicar

```bash
devkit apply otra-app --si
```

```text title="Salida"
otra-app (agents-md): 2 archivos generados
```

`AGENTS.md` lleva el `CLAUDE.md` del proyecto y un índice de las reglas
por ruta:

```markdown
<!-- Generado por devkit desde la configuración central; no se edita aquí. -->

## Reglas por tipo de archivo

Estas reglas no se cargan solas. Antes de crear o editar un archivo que coincida con un patrón, lea la regla que tiene al lado.

- `**/*.py` → `.agents/rules/tech/python.md`
```

## Comprobar

- `devkit status otra-app` muestra `otra-app (agents-md): sin diferencias`.
- En un proyecto privado, `AGENTS.md` y `.agents/` figuran en
  `.git/info/exclude`.

## Qué no se toca

- Un `AGENTS.md` sin la marca de la primera línea es del equipo: `apply`
  lo omite y lo informa como «omitido por ser del proyecto».
- `.agents/.devkit-instalado.json` registra lo que generó el motor. Al
  quitar `agents-md` de `agentes`, el siguiente `apply` borra solo eso.

## El destino global

Con `agents-md` en `[global]`, la base va a `~/.codex/AGENTS.md`, o a
`$CODEX_HOME/AGENTS.md`, y las skills a `~/.agents/skills/`. No existe una
ruta global común a todos los agentes; la de Codex es la única que el
adaptador escribe.

## Problemas frecuentes

| Síntoma | Causa y arreglo |
| --- | --- |
| `Agente sin adaptador en devkit.toml: codex` | el adaptador cambió de nombre; use `agents-md` |
| El agente no aplica una regla por ruta | lee `AGENTS.md` pero no abre la regla del índice; nómbrela en la tarea |
| `AGENTS.md` no cambia tras `apply` | el archivo es del equipo; quítelo o añada la marca para que lo gestione `devkit` |
