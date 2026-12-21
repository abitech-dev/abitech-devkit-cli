# Contratos de packs y adaptadores

Para quien escribe un pack o un adaptador. Al terminar, sabrá qué exige el
motor a cada uno.

Los dos se registran como *entry points* de Python y declaran la versión
del contrato que cumplen. Un pack cumple la versión 1 y un adaptador, la 2.

## Pack

Un pack es un paquete de Python con reglas ya escritas. Se registra en el
grupo de *entry points* `devkit.packs`, y el nombre del *entry point* es el
del pack en `paquetes`.

```python title="src/mi_pack/__init__.py"
from pathlib import Path

NOMBRE = "mi-pack"
API_VERSION = 1
RAIZ = Path(__file__).parent
```

[Crear un pack](../guias/crear-un-pack.md) lo recorre paso a paso.

| Atributo | Tipo | Qué es |
| --- | --- | --- |
| `NOMBRE` | `str` | el mismo nombre del *entry point* |
| `API_VERSION` | `int` | `1` |
| `RAIZ` | `Path` | carpeta con `global/`, `library/`, `profiles/` y `agents/`, o las que use |
| `revisar_regla(relativa, texto) -> list[str]` | función, opcional | revisión propia del pack en cada regla que valida `check`; ver [Revisión propia](#revisión-propia) |

| Carpeta | Contenido |
| --- | --- |
| `global/` | la base: `rules/`, `skills/`, `hooks/` y `agents/` de la carpeta global |
| `library/` | `tech/`, `practices/` y `skills/` elegibles, y `catalog.json` |
| `profiles/` | perfiles JSON |
| `agents/<agente>/` | lo propio de un agente, como `agents/claude/settings.json` |

### Prioridad entre capas

Una capa es cada fuente de archivos de una organización. Ante un mismo
archivo de la base, la biblioteca o los perfiles, gana la primera de esta
lista:

1. El repositorio de configuración.
2. Los packs, en el orden de `paquetes`.

- Un proyecto solo ve las capas de su organización.
- En la base global, cada organización entra entera tras la anterior, con
  su `global/` y luego sus packs, empezando por la principal.
- Un archivo que solo está en el destino pertenece a la primera capa que
  tiene su entrada de `rutas`. `save` lo guarda allí.
- En `agents/claude/settings.json` la prioridad va por clave de primer
  nivel. Cada clave de `claves_de_ajustes` sale de la primera capa que la
  trae, y `save` la guarda allí. La que ninguna trae va al repositorio.
- Un repositorio que solo quiere sumar `enabledPlugins` lleva un
  `settings.json` con esa clave. Sigue recibiendo los permisos y hooks del
  pack.

### Revisión propia

El motor valida lo que vale para cualquier organización: los límites de
Claude Code, el frontmatter, las referencias, los nombres, los hooks, las
copias de la base y el costo de contexto. Un pack suma lo que pide su
propia norma de escritura con `revisar_regla`.

- `check` la llama con cada regla que valida el adaptador `claude`. Son
  las de la base y la biblioteca con `global`, y las de cada proyecto con
  su carpeta. No la llama con las reglas personales de `~/.claude`.
- Solo la llaman los proyectos y la base de una organización que declara
  el pack en `paquetes`, en su orden.
- `relativa` es la ruta de la regla como en la base, como
  `rules/core/00-x.md`, `rules/tech/laravel.md` para una pieza de la
  biblioteca y `rules/project/x.md` para una propia del proyecto.
- `texto` es la regla entera, con su frontmatter y fines de línea LF.
- Devuelve avisos, cada uno en una frase y sin la ruta, que el motor
  antepone. Un aviso no cambia el código de salida; los errores los fija
  el motor.

```python
def revisar_regla(relativa: str, texto: str) -> list[str]:
    if relativa.startswith("rules/project/") and "TODO" in texto:
        return ["deja un TODO; la regla dice lo vigente"]
    return []
```

### Probador de casos

El probador es el script que corre los casos de comportamiento de las
reglas. `test` es lo único del motor que depende de lo que trae un pack, y
corre `global/skills/configuring-ai-setup/scripts/check_rule_behavior.py`
de la primera capa de la organización que lo tiene.

```text
python check_rule_behavior.py <carpeta del proyecto> --casos <archivo.json> [opciones…]
```

- `--casos` lleva los casos de las piezas elegidas de la biblioteca, que
  viven junto a cada regla como `<regla>.cases.json`.
- Las opciones son las que siguen al proyecto en `devkit test`.
- El probador suma sus propios casos, como `rule-cases.json` junto a él, y
  los del proyecto en `.claude/rule-cases.json`.
- Sale con 0 si todos pasan, con 2 si no pudo correrlos, como sin sesión
  de `claude`, y con otro código si alguno falla. Con 2, `test` también
  sale con 2.

Sin probador en ninguna capa, sin casos o sin `claude` en el PATH, `test`
sale con 2 sin correrlo.

### catalog.json

El catálogo dice qué pide, con qué choca y cómo se detecta cada pieza de
la biblioteca. Cada clave es una pieza, como `tech/laravel` o
`practices/release/tag`. Una entrada del repositorio de configuración pisa
la del pack.

| Clave | Tipo | Qué es |
| --- | --- | --- |
| `requiere` | lista de piezas | piezas que deben acompañarla |
| `choca_con` | lista de piezas | piezas incompatibles |
| `sirve_para` | texto | cuándo conviene, en una frase |
| `detectar` | lista de señales | lo que la detecta en un proyecto; basta una señal |

Una señal exige todo lo que nombra:

| Clave | Qué comprueba |
| --- | --- |
| `archivo` | un archivo con ese patrón glob desde la raíz del proyecto, sin `**` |
| `dependencia` | ese paquete en el `composer.json`, `package.json` o `pyproject.toml` del patrón |
| `contiene` | ese texto dentro del archivo |

```json
"tech/laravel": {
  "detectar": [{"archivo": "composer.json", "dependencia": "laravel/framework"}]
},
"tech/aspnet-core": {
  "detectar": [{"archivo": "*/*.csproj", "contiene": "Microsoft.NET.Sdk.Web"}]
}
```

??? detalle "Errores al cargar"

    | Mensaje | Causa |
    | --- | --- |
    | `Pack sin instalar en devkit.toml: <pack>` | `paquetes` nombra un pack que no está en el entorno |
    | `El pack <pack> no declara <atributo>` | falta `NOMBRE`, `API_VERSION` o `RAIZ` |
    | `El pack <pack> se registra con NOMBRE «<otro>»` | el atributo no coincide con el *entry point* |
    | `El pack <pack> cumple la versión <n> del contrato` | `API_VERSION` distinta de la del motor |
    | `Dos paquetes registran el pack <pack>` | dos distribuciones usan el mismo nombre |

## Adaptador

Un adaptador escribe la configuración de un agente en su formato. Se
registra en el grupo de *entry points* `devkit.adaptadores`, y el nombre
del *entry point* es el del agente en `agentes`.
[Escribir un adaptador](../guias/escribir-un-adaptador.md) trae un ejemplo
completo.

| Atributo | Tipo | Qué es |
| --- | --- | --- |
| `NOMBRE` | `str` | el mismo nombre del *entry point* |
| `API_VERSION` | `int` | `2` |
| `CAPACIDADES` | `frozenset[str]` | lo que el agente sabe cargar, de la tabla siguiente |
| `ejecutar(accion, etiqueta, configuracion) -> bool` | función | `accion` es el verbo `status`, `apply` o `save`; devuelve `True` si `status` halló diferencias |
| `retirar(etiqueta, configuracion) -> None` | función, opcional | quita lo suyo cuando el destino deja de usar el agente |
| `errores(configuracion, etiqueta) -> list[str]` | función, opcional | `check` la corre en un proyecto con carpeta en la máquina antes de todo `validar`; devuelve los errores del agente, que se imprimen con los de configuración |
| `validar(configuracion, etiqueta) -> bool` | función, opcional | `check` la corre tras los errores de configuración y los de `errores` de un proyecto con carpeta en la máquina, que le pasa en `configuracion["errores_de_configuracion"]` para que su resumen los cuente; devuelve `True` si halló errores |
| `validar_base(configuracion) -> bool` | función, opcional | `check` sin objetivo o con `global` la corre una vez por organización, también en la CI; valida su base y su biblioteca desde las capas y devuelve `True` si halló errores |
| `probar(configuracion, etiqueta, opciones) -> bool` | función, opcional | `test` la corre con las opciones de la línea de comandos; devuelve `True` si falló un caso |

`etiqueta` es `global` o el nombre de un proyecto. Toda lectura y
escritura pasa por `abitech_devkit.fs.disco()`, para que `plan` simule
`apply` sin escribir.

| Capacidad | El agente carga… | Sin ella |
| --- | --- | --- |
| `reglas_por_ruta` | reglas que se activan por patrón de archivo | aviso; con `indice_de_reglas`, las recibe como índice |
| `indice_de_reglas` | un índice de reglas que lee a demanda | — |
| `skills` | carpetas de skills | aviso con las rutas que no recibe |
| `hooks` | hooks de la base | aviso con las rutas que no recibe |
| `subagentes` | subagentes de la base | aviso con las rutas que no recibe |

Adaptadores incluidos:

| Nombre | Capacidades | Escribe |
| --- | --- | --- |
| `claude` | `reglas_por_ruta`, `skills`, `hooks` y `subagentes` | `~/.claude/`, `CLAUDE.md` y `.claude/` del proyecto |
| `agents-md` | `indice_de_reglas`, `skills` | `AGENTS.md` y `.agents/`; global en `~/.codex/AGENTS.md` y `~/.agents/` |

??? detalle "Errores al cargar"

    | Mensaje | Causa |
    | --- | --- |
    | `Agente sin adaptador en devkit.toml: <agente>` | `agentes` nombra un adaptador que no está en el entorno |
    | `El adaptador <agente> no declara <atributo>` | falta `NOMBRE`, `API_VERSION`, `CAPACIDADES` o `ejecutar` |
    | `El adaptador <agente> cumple la versión <n> del contrato` | `API_VERSION` distinta de la del motor |
    | `El adaptador <agente> declara capacidades desconocidas` | `CAPACIDADES` usa un nombre fuera de la tabla |
    | `Dos paquetes registran el adaptador <agente>` | dos distribuciones usan el mismo nombre |

## Siguiente paso

- [Crear un pack](../guias/crear-un-pack.md).
- [Escribir un adaptador](../guias/escribir-un-adaptador.md).
