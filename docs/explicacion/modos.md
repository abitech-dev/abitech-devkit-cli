# Modos privado y compartido

Para quien decide el `modo` de un proyecto. El modo responde a una
pregunta: ¿la configuración de los agentes forma parte del repositorio
del proyecto, o es solo de quien lo trabaja?

!!! abstract "En pocas palabras"

    Un proyecto **privado** deja la configuración fuera de su git, porque es
    de quien lo trabaja. Uno **compartido** la versiona, base incluida, y
    quien lo clona ve las mismas reglas que el equipo.

## Las dos respuestas

| | Privado | Compartido |
| --- | --- | --- |
| Para qué | un proyecto ajeno o de un cliente que no adopta la configuración | un proyecto del equipo que versiona sus instrucciones |
| `CLAUDE.md` y `.claude/` | fuera de git, en `.git/info/exclude` | versionados con el proyecto |
| Base global | la carga el agente desde `~/.claude` | copiada en `.claude/rules/` |
| `settings.local.json` | no | excluye las reglas globales repetidas (`claudeMdExcludes`) |
| Hooks y ajustes de la base | en `~/.claude` | copiados en `.claude/` con rutas del proyecto |

En los dos, el proyecto recibe las reglas que eligió de la biblioteca y
un `CLAUDE.local.md` que dice dónde se guarda su configuración.

## Por qué el compartido copia la base

Quien clona un proyecto compartido sin `devkit`, o lo revisa en la
integración continua, debe ver las mismas reglas que el equipo. Si la
base viviera solo en `~/.claude`, el proyecto dependería de una máquina.

Copiarla crea un problema: el agente cargaría la base dos veces, desde
`~/.claude` y desde el proyecto. `settings.local.json` excluye la copia
global, de modo que cada regla carga una vez.

## Lo que no viaja al compartido

- Las `rutas_personales` de `[global]`: skills o reglas de una persona,
  que se quedan en su `~/.claude`.
- Los `plugins_personales`: plugins que una persona habilita y el equipo
  no necesita.

## Cambiar de modo

El cambio se hace en `devkit.toml` y se aplica con `devkit apply
<proyecto>`. `plan` muestra antes qué archivos entran o salen. Al pasar a
compartido, `apply` quita de `.git/info/exclude` lo que ahora se versiona
(`/CLAUDE.md`, `/.claude/` y, con `agents-md`, `/AGENTS.md` y `/.agents/`)
y lo informa como «vuelve a git». Los archivos se confirman luego en un
commit del proyecto; `/CLAUDE.local.md` sigue excluido en los dos modos.
