# devkit.toml

Para consultar las claves de `devkit.toml`, el archivo que declara qué
recibe cada destino. Al terminar, sabrá qué admite cada tabla y qué
significa cada clave.

Cada repositorio de configuración tiene uno, y `devkit check` lo valida
contra el esquema
[`devkit.schema.json`](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/src/abitech_devkit/esquemas/devkit.schema.json).

## Ejemplo

```toml
paquetes = ["estandar"]

[global]
destino = "~/.claude"
rutas = ["rules/core", "hooks", "skills/testing-changes"]
rutas_personales = ["skills/mis-notas"]
claves_de_ajustes = ["permissions", "hooks", "enabledPlugins"]
plugins_personales = ["diagram-design@diagram-design"]
agentes = ["claude"]

[proyectos.mi-app]
modo = "compartido"
extends = ["laravel-package"]
practicas = ["branching/github-flow", "release/merge-to-main", "environments/local-prod"]
mas = ["http-client"]
menos = ["laravel-testing"]
muestras = ["src/PaymentManager.php"]
agentes = ["claude", "agents-md"]
```

## Raíz

Las claves de primer nivel eligen los packs y abren las dos tablas.

| Clave | Tipo | Qué es |
| --- | --- | --- |
| `paquetes` | lista de nombres | packs que se usan, de mayor a menor prioridad; cada organización usa los suyos |
| `global` | tabla | obligatoria; la base de la organización |
| `proyectos` | tabla nombre → tabla | cada proyecto, por su nombre |

## `[global]`

La base de la organización y la carpeta global donde llega.

| Clave | Tipo | Obligatoria | Qué es |
| --- | --- | --- | --- |
| `destino` | ruta | sí | carpeta global del agente, como `~/.claude` |
| `rutas` | lista | sí | rutas de `global/` que se instalan, archivo o carpeta |
| `rutas_personales` | lista | no | rutas de `rutas` que se quedan en el destino global y no se copian a los proyectos compartidos |
| `claves_de_ajustes` | lista | no | claves de `settings.json` que se guardan en `agents/claude/settings.json` y se restauran; cada una sale de la primera capa que la trae |
| `verificador_de_commits` | ruta | no | script de `global/` que el hook `commit-msg` de git corre con `--archivo <mensaje>`, como `hooks/check_commit_message.py`; sin ella, `apply` no instala el hook |
| `plugins_personales` | lista `plugin@mercado` | no | plugins habilitados en el destino global que no se copian a los proyectos compartidos |
| `agentes` | lista | no | adaptadores de toda la máquina; por defecto, `["claude"]` |

`rutas_personales` y `plugins_personales` se explican en
[Guardar sus preferencias](../guias/mis-preferencias.md).
`claves_de_ajustes` se explica en
[Prioridad entre capas](contratos.md#prioridad-entre-capas).

Con varias organizaciones, cada una lleva su `[global]`, y `~/.claude`
reúne la base de todas. El orden y lo que se comparte están en
[Varias organizaciones](../guias/varias-organizaciones.md).

## `[proyectos.<nombre>]`

Lo que recibe cada proyecto, por su nombre.

| Clave | Tipo | Obligatoria | Qué es |
| --- | --- | --- | --- |
| `modo` | `privado` o `compartido` | sí | si las reglas entran al git del proyecto, según [Privado o compartido](../explicacion/modos.md) |
| `extends` | lista | no | perfiles de `profiles/` que hereda |
| `practicas` | lista | no | prácticas de `library/practices/`, como `branching/trunk-based` |
| `mas` | lista | no | reglas, skills o servidores MCP de la biblioteca que se suman, por nombre, como `python` y no `tech/python` |
| `menos` | lista | no | reglas, skills o servidores MCP de los perfiles que se quitan |
| `muestras` | lista de rutas | no | archivos del proyecto con los que `check` mide el costo de contexto |
| `agentes` | lista | no | adaptadores del proyecto; sin declarar, los de `[global]` |

El nombre del proyecto lleva solo letras, números, guion y guion bajo, sin
empezar por guion. `global`, `todo` y `.` están reservados, porque son
objetivos de los verbos; un proyecto con uno de esos nombres es un error
que detiene a todos los verbos.

Lo que lleva un proyecto es la unión de sus perfiles, más `mas`, menos
`menos`. Un nombre de `mas` que es a la vez regla y skill cuenta como
regla, y uno que es skill y servidor MCP cuenta como skill. Un error en la configuración del objetivo detiene `status`, `plan`,
`apply` y `save` antes de escribir, según [Comandos](comandos.md).

## Rutas

- `~` se expande a la carpeta del usuario.
- Una ruta relativa de `destino` se resuelve desde la carpeta donde se
  corre `devkit`; conviene una absoluta o con `~`.
- Lo que cambia de una máquina a otra va en [machine.toml](machine-toml.md).
  Son la carpeta de cada proyecto, los `espejos` de la carpeta global y
  dónde está cada organización.
- Esas claves en `devkit.toml` son un error que dice dónde van, y detienen
  los verbos como cualquier error de `devkit.toml`.

## Perfiles

Un perfil es un JSON de `profiles/`, validado con
[`perfil.schema.json`](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/src/abitech_devkit/esquemas/perfil.schema.json):

```json
{
  "extends": ["laravel-base"],
  "reglas": ["laravel", "laravel-package"],
  "skills": ["testing-changes"],
  "practicas": ["branching/github-flow"],
  "mcp": ["laravel-boost"]
}
```

`mcp` nombra servidores de `library/mcp/`, que `apply` escribe en
`.mcp.json` del proyecto según [Usar servidores MCP](../guias/usar-servidores-mcp.md).
Un servidor es un JSON validado con
[`mcp.schema.json`](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/src/abitech_devkit/esquemas/mcp.schema.json).

## devkit.lock

Lo escribe `apply`, uno por repositorio de configuración, con la huella
de cada pieza de la biblioteca que cada proyecto adoptó. No se edita.
`check` falla si no corresponde a los packs instalados; vea
[check](comandos.md#check).

```toml
version = 1

[proyectos.mi-app.biblioteca]
"tech/python.md" = "951c585d…"
```
