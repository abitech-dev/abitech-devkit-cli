# devkit.toml

Las claves de `devkit.toml`, el archivo que declara qué lleva cada
destino. Cada repositorio de configuración, el central y cada
organización, tiene el suyo. `devkit check` valida el de cada
organización tal como está escrito, sin claves fuera del esquema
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
mas = ["redis"]
menos = ["laravel-testing"]
muestras = ["src/PaymentManager.php"]
agentes = ["claude", "agents-md"]
```

## Raíz

| Clave | Tipo | Qué es |
| --- | --- | --- |
| `paquetes` | lista de nombres | packs que se usan, de mayor a menor prioridad; cada organización usa los suyos |
| `global` | tabla | obligatoria; la base de la organización, que la hace también central |
| `proyectos` | tabla nombre → tabla | cada proyecto, por su nombre |

## `[global]`

| Clave | Tipo | Obligatoria | Qué es |
| --- | --- | --- | --- |
| `destino` | ruta | sí | carpeta global del agente, como `~/.claude` |
| `rutas` | lista | sí | rutas de `global/` que se instalan, archivo o carpeta |
| `rutas_personales` | lista | no | rutas de `rutas` que se quedan en el destino global y no se copian a los proyectos compartidos |
| `claves_de_ajustes` | lista | no | claves de `settings.json` que se guardan en `agents/claude/settings.json` y se restauran; cada una sale de la primera capa que la trae |
| `verificador_de_commits` | ruta | no | script de `global/` que el hook `commit-msg` de git corre con `--archivo <mensaje>`, como `hooks/check_commit_message.py`; sin ella, `apply` no instala el hook |
| `plugins_personales` | lista `plugin@mercado` | no | plugins habilitados en el destino global que no se copian a los proyectos compartidos |
| `agentes` | lista | no | adaptadores de toda la máquina; por defecto, `["claude"]` |

Cada proyecto se resuelve con su organización: su `global/`, su
`library/`, sus `profiles/`, sus `paquetes` y su `[global]`, igual que lo
ve su CI con `devkit --central . check`. Un proyecto compartido copia solo
esa base, nunca la de otra organización de la máquina. Toda organización
lleva su `[global]`: sin él, `check` da `falta «global»` y los verbos se
detienen en sus proyectos, no en los de otra.

La carpeta global, como `~/.claude`, es una sola por máquina y reúne las
bases de todas las organizaciones presentes. Suma sus `rutas`,
`rutas_personales` y `plugins_personales` y sus packs. Ante un mismo
archivo manda el orden por organización entera: el `global/` de la
principal, sus packs, el `global/` de la segunda, sus packs. Una skill que solo trae una organización se
declara en su repositorio, no en el central.

## `[proyectos.<nombre>]`

| Clave | Tipo | Obligatoria | Qué es |
| --- | --- | --- | --- |
| `modo` | `privado` o `compartido` | sí | ver [Modos](../explicacion/modos.md) |
| `extends` | lista | no | perfiles de `profiles/` que hereda |
| `practicas` | lista | no | prácticas de `library/practices/`, como `branching/trunk-based` |
| `mas` | lista | no | reglas o skills de la biblioteca que se suman, por nombre: `python`, no `tech/python` |
| `menos` | lista | no | reglas o skills de los perfiles que se quitan |
| `muestras` | lista de rutas | no | archivos del proyecto con los que `check` mide el costo de contexto |
| `agentes` | lista | no | adaptadores del proyecto; sin declarar, los de `[global]` |

El nombre del proyecto lleva solo letras, números, guion y guion bajo, sin
empezar por guion. `global`, `todo` y `.` están reservados, porque son
objetivos de los verbos; un proyecto con uno de esos nombres es un error
que detiene a todos los verbos.

Lo que lleva un proyecto es la unión de sus perfiles, más `mas`, menos
`menos`. Un nombre de `mas` que es a la vez regla y skill cuenta como
regla. Un error en la configuración del objetivo detiene `status`, `plan`,
`apply` y `pull` antes de escribir; ver [Comandos](comandos.md).

## Rutas

- `~` se expande a la carpeta del usuario.
- Una ruta relativa de `destino` se resuelve desde la carpeta donde se
  corre `devkit`; conviene una absoluta o con `~`.
- Lo que cambia de una máquina a otra va en [machine.toml](machine-toml.md):
  la carpeta de cada proyecto, los `espejos` de la carpeta global y dónde
  está cada organización. Esas claves aquí son un error que dice dónde
  van, y detienen los verbos como cualquier error de `devkit.toml`.

## Perfiles

Un perfil es un JSON de `profiles/`, validado con
[`perfil.schema.json`](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/src/abitech_devkit/esquemas/perfil.schema.json):

```json
{
  "extends": ["laravel-base"],
  "reglas": ["laravel", "laravel-package"],
  "skills": ["testing-changes"],
  "practicas": ["branching/github-flow"]
}
```

## devkit.lock

Lo escribe `apply`, uno por repositorio de configuración, con la huella
de cada pieza de la biblioteca que cada proyecto adoptó. No se edita.

```toml
version = 1

[proyectos.mi-app.biblioteca]
"tech/python.md" = "951c585d…"
```
