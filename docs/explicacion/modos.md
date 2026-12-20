# Privado o compartido

Para quien decide si las reglas de un proyecto entran en su git. Al
terminar, sabrá qué modo elegir y cómo cambiarlo.

Cada proyecto elige su `modo` en `devkit.toml`. `devkit add` declara
`privado` por defecto.

## ¿Cuándo conviene cada uno?

- Privado, para un proyecto ajeno o de un cliente que no adopta su
  configuración. Las reglas quedan fuera del git del proyecto y las guarda
  su repositorio de configuración.
- Compartido, para un proyecto del equipo que versiona sus instrucciones.
  Quien lo clona sin devkit ve las mismas reglas.
- En los dos, el proyecto recibe las reglas que eligió de la biblioteca y
  un `CLAUDE.local.md` que dice dónde se guarda su configuración.

## ¿Qué cambia en el proyecto?

| | Privado | Compartido |
| --- | --- | --- |
| `CLAUDE.md` y `.claude/` | fuera de git, en `.git/info/exclude` | versionados con el proyecto |
| Base global | la carga el agente desde `~/.claude` | copiada en `.claude/rules/` |
| `settings.local.json` | no | excluye las reglas globales repetidas (`claudeMdExcludes`); fuera de git |
| Hooks y ajustes de la base | en `~/.claude` | copiados en `.claude/` con rutas del proyecto |

## ¿Por qué el compartido copia la base?

- Quien clona el proyecto sin devkit, o la integración continua, debe ver
  las mismas reglas que el equipo.
- Si la base viviera solo en `~/.claude`, el proyecto dependería de una
  máquina.
- Copiarla haría que el agente la cargue dos veces. `settings.local.json`
  excluye la copia global, y cada regla carga una vez.

## ¿Qué no viaja al compartido?

- Las `rutas_personales` de `[global]`, que son skills o reglas de una
  persona y se quedan en su `~/.claude`.
- Los `plugins_personales`, que una persona habilita y el equipo no
  necesita.

## ¿Cómo se cambia de modo?

1. Cambie `modo` en la tabla del proyecto, dentro de `devkit.toml`.
2. Revise con `devkit plan <proyecto>` qué archivos entran o salen.
3. Aplique con `devkit apply <proyecto>`.
4. Al pasar a compartido, confirme los archivos en un commit del proyecto.

??? detalle "Qué hace apply al cambiar de modo"

    - Al pasar a compartido, `apply` quita de `.git/info/exclude` lo que
      ahora se versiona. Son `/CLAUDE.md`, `/.claude/` y, con `agents-md`,
      `/AGENTS.md` y `/.agents/`. Lo informa como «vuelve a git».
    - `/CLAUDE.local.md` sigue excluido en los dos modos.
    - `/.claude/settings.local.json` lleva rutas de la máquina y sigue
      excluido también en el compartido.

## Siguiente paso

- [Para su equipo](../guias/adoptar-devkit.md#declarar-los-proyectos-del-equipo),
  para declarar el modo de cada proyecto.
- [Cómo funciona](arquitectura.md), con el recorrido de una regla.
