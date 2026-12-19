# Resultados medidos

Qué cifras tiene `devkit`, de quién es cada una y cómo repetirla. Para quien
decide si adoptarlo.

Cada cifra tiene un dueño. El motor reparte las reglas desde una fuente y
vigila el tope de contexto. El pack trae las reglas y los casos que las
prueban. Claude Code carga cada regla solo al tocar un archivo de su ruta.
Las mismas reglas copiadas a mano darían el mismo efecto y el mismo costo de
contexto; lo que aporta el motor es no copiarlas a mano.

## Resumen

### Motor

| Medida | Valor |
| --- | --- |
| Proyectos declarados en la máquina del autor | 24, en 3 organizaciones |
| Copias de reglas de la biblioteca que reparte una sola fuente | 172 copias de 41 reglas; la más repetida va en 11 proyectos |
| `apply global` en una máquina nueva | 32 archivos en 1,2 s |
| `apply` de un proyecto Laravel, Inertia y Vue | 11 archivos en unos 2 s |
| `status` de ese proyecto | sin diferencias, en 1 s |

Los conteos salen de `medir_motor.py` sobre la configuración del autor; los
tiempos, del proyecto de ejemplo de [Cómo reproducirlo](#cómo-reproducirlo),
en Windows.

### Pack

| Respuestas que siguen la convención de la regla | Con la regla | Sin la regla |
| --- | --- | --- |
| `claude-haiku-5-5`, 60 casos, 600 sesiones | **98 %** (293 de 300) | 5 % (16 de 300) |
| `claude-haiku-5-5`, un caso por regla | 98 % (206 de 210) | 6 % (12 de 210) |
| `claude-sonnet-5-5`, un caso por regla, 252 sesiones | **94 %** (119 de 126) | 18 % (23 de 126) |

Lo prueban 60 casos de 42 de las 48 reglas de la biblioteca. La muestra de
Sonnet toma el primer caso de cada regla; la segunda fila da Haiku sobre esos
mismos 42 casos. De las 14 reglas de la base, 4 tienen casos, que estas
cifras no cuentan.

### Claude Code

El contexto que ocupan las reglas es un presupuesto que `check` vigila.
Frente a no tener reglas, se paga más contexto.

| Medida | Tokens |
| --- | --- |
| Piso de toda sesión, con las reglas sin `paths` y el `CLAUDE.md` | unos 8k |
| Al tocar un archivo, mediana | unos 16k |
| Tope por archivo que impone `check` | 31k |

Son medianas de 22 proyectos del autor. El proyecto de ejemplo da unos 6k de
piso y unos 12k al tocar un archivo. Los tokens salen de los bytes con el
factor de [la calibración](#el-presupuesto-de-contexto).

## Cuándo se midió cada cifra

| Medida | Fecha | Motor y pack | Commit |
| --- | --- | --- | --- |
| Efecto de cada regla con Haiku | 2026-12-19 | 0.10.6 | `98cab09` |
| Efecto de cada regla con Sonnet | 2026-12-19 | 0.10.6 | `b17165d` |
| Cifras del motor | 2026-12-19 | 0.10.6 | `535c4d1` |
| Contexto en los proyectos del autor, en bytes | 2026-12-18 | 0.10.6 | `568b093` |
| Calibración y contexto del proyecto de ejemplo | 2026-12-19 | 0.10.6 | `d0dfde5` |

## El efecto de cada regla

Una regla de la biblioteca enseña una convención que el modelo no sigue por
sí solo, como `bg-linear-to-r` de Tailwind 4 o `use()` de React 19. Cada
regla trae sus casos en un `<regla>.cases.json`, con una tarea corta y los
patrones que la respuesta debe tener o no tener.

- **Método.** Cada caso corre en una carpeta nueva, 5 veces con su regla y 5
  sin ella. Un caso pasa si cumple en al menos 3 de 5 con la regla y no lo
  hace sin ella; el que cumple igual sin la regla se marca «no discrimina».
- **Aislamiento.** Ninguno de los dos brazos carga la configuración de
  usuario. Las sesiones corren con `--setting-sources project,local`,
  `--strict-mcp-config` y sin memoria automática, en carpetas fuera de la
  carpeta del usuario. Siguen cargando los plugins que la instalación de
  Claude Code administra por su cuenta.
- **Costo.** El de cada corrida es la suma del `total_cost_usd` que estima
  Claude Code en cada sesión.

### Haiku, todos los casos

Modelo `claude-haiku-5-5`, 60 casos y 5 sesiones por brazo. Fueron 600
sesiones en 19 minutos, con 4 en paralelo, y US$ 1,85.

Con la regla cumplen 293 de 300 respuestas; sin ella, 16 de 300. Distinguen
su regla 57 de los 60 casos. Los otros tres, de `tech/tanstack-query`,
`tech/python-package` y `tech/react-testing`, se cumplen a menudo también
sin la regla. Quedan como están, porque corregirlos y medir solo esos
inflaría la cifra. La salida de cada caso está en
[efecto-reglas-haiku.txt](datos/efecto-reglas-haiku.txt).

### Sonnet, un caso por regla

Modelo `claude-sonnet-5-5`, el primer caso de cada una de las 42 reglas y 3
sesiones por brazo, con `--uno-por-regla`. El primero de cada archivo de
casos se elige sin mirar ningún resultado, y la muestra cabe en el tope de
gasto que fija `--tope-usd`. Fueron 252 sesiones en 7 minutos, con 4 en
paralelo, y US$ 10,51. Con 3 sesiones, un caso pasa si cumple en 2 con la
regla y en menos de 2 sin ella.

Con la regla cumplen 119 de 126 respuestas; sin ella, 23 de 126. Distinguen
su regla 32 de los 42 casos.

- Ocho casos se cumplen también sin la regla, porque Sonnet ya sigue esas
  convenciones. Son los de `practices/release/tag`, `tech/blade`,
  `tech/channels`, `tech/seo`, `tech/tanstack-query`, `tech/web-security`,
  `tech/react-testing` y `tech/vue-testing`.
- Dos casos fallan con la regla. En `tech/react-hook-form` la respuesta no
  usa `z.email()`. En `tech/python-package` guarda el nombre del ajuste en
  una constante y el patrón espera el texto literal en `getattr`.

La salida de cada caso está en
[efecto-reglas-sonnet.txt](datos/efecto-reglas-sonnet.txt).

### Límites

- **Alcance.** Los casos se eligieron y
  se corrigieron para que distingan su regla, así que la cifra dice que cada
  regla cambia la respuesta, no cuánto cumple un agente en trabajo real. Son
  tareas de una respuesta, juzgadas por patrones.
- **Modelos.** Con Sonnet, la respuesta sin la regla cumple más a menudo
  que con Haiku, y la muestra de Sonnet cubre un caso por regla. Opus no se
  midió.
- **Convención, no funcionamiento.** Mide si la respuesta sigue la regla, no
  si el código funciona.

## El presupuesto de contexto

Claude Code carga una regla con `paths` solo al tocar un archivo que
coincide; las reglas sin `paths` y el `CLAUDE.md` cargan en toda sesión. El
motor reparte a cada proyecto solo las reglas de su stack y `check` falla si
un archivo de `muestras` carga más de 31k tokens.

- **Calibración.** `check` divide los bytes de las reglas entre 2,25. El
  factor sale del uso que informa `claude -p --output-format json` con y sin
  las reglas en un `CLAUDE.md`. Las 14 reglas de la base, 53 KB, ocupan
  23 578 tokens con `claude-haiku-5-5` y con `claude-sonnet-5-5`, y 60 KB de
  la biblioteca ocupan 26 721 con Haiku. Es una estimación; otro texto u
  otro tokenizador dan otra cifra.
- **Proyectos del autor.** En 22 proyectos con 89 muestras, el piso mediano
  es de unos 8k tokens, la mediana al tocar una muestra de unos 16k y
  ninguna muestra pasa de 31k. Se midió en bytes y se pasó a tokens con el
  factor de la calibración.
- **Proyecto de ejemplo.** Un proyecto Laravel, Inertia y Vue creado con
  `devkit init`, `add` y `apply` tiene un piso de unos 6k tokens y carga unos
  8k al tocar un controlador, unos 12k al tocar una prueba y unos 15k al
  tocar una pantalla Vue.
- **Una sesión toca varios archivos.** Las reglas de cada archivo tocado se
  suman, así que una sesión larga carga más que la mediana por archivo. La
  cifra tampoco cuenta las descripciones de las skills ni lo que inyectan
  los hooks.

## Lo que se midió y no se adoptó

Antes de sumar un mapa del código o un servidor de lenguaje al pack, se
midió si ayudan al agente a encontrar los archivos de un arreglo. Fueron
cinco arreglos reales en un repositorio privado de 1 900 archivos, con
términos del dominio en español. En cada uno se describía el síntoma y
acertaba la sesión que nombraba los archivos que cambió el arreglo. Fueron
40 sesiones con Sonnet, de solo lectura, a US$ 7,41.

| Configuración | Aciertos | Turnos | Tokens de entrada |
| --- | --- | --- | --- |
| Sin servidor | 0,78 | 9,4 | 300k |
| codebase-memory-mcp 0.13.0 | 0,80 | 11,2 | 346k (+15 %) |
| `php-lsp` y `typescript-lsp` | 0,80 | 11,0 | 333k (+11 %) |
| Serena 2.1.0 | 0,80 | 11,8 | 380k (+27 %) |

Ninguno bajó los tokens y los aciertos casi no cambiaron, así que no se
adoptó. En ese repositorio, Grep llega antes que el mapa.

## Lo que no se midió

- **Otros agentes.** Todo se midió en Claude Code. Con
  [`AGENTS.md`](../guias/usar-agents-md.md), Codex, Cursor o Copilot reciben
  las reglas como índice, sin carga por ruta ni hooks, así que estas cifras
  no se trasladan a ellos.
- **El tiempo de una persona.** Los comandos tardan segundos; cuánto tarda
  alguien en leer, instalar y sumar su primer proyecto no se ha cronometrado.

## Cómo reproducirlo

Desde una copia de este repositorio, con `uv sync`.

El efecto de cada regla abre 600 sesiones de Claude Code con Haiku y 252
con Sonnet. `--cajas` indica
una carpeta fuera de la del usuario; en Linux y macOS basta la temporal:

```bash
uv run python packages/pack/scripts/check_library_cases.py \
  --muestras 5 --modelo claude-haiku-5-5 --cajas /tmp/cajas
uv run python packages/pack/scripts/check_library_cases.py --uno-por-regla \
  --muestras 3 --modelo claude-sonnet-5-5 --cajas /tmp/cajas --tope-usd 14
```

Las cifras del motor y del contexto salen de la máquina donde se corren. El
proyecto de ejemplo se arma en una carpeta de prueba, con `HOME` y
`XDG_CONFIG_HOME` apartados como en el
[tutorial](../tutoriales/primera-organizacion.md):

```bash
mkdir -p "$HOME/.claude"
devkit init acme-devkit-config
devkit apply global --si
mkdir -p tienda/app/Http/Controllers tienda/resources/js/Pages tienda/tests/Feature
git -C tienda init -q
echo '{"require": {"laravel/framework": "^12.0", "inertiajs/inertia-laravel": "^2.0"}}' > tienda/composer.json
echo '{"dependencies": {"vue": "^3.5", "@inertiajs/vue3": "^2.0"}, "devDependencies": {"tailwindcss": "^4.0", "typescript": "^5.9"}}' > tienda/package.json
touch tienda/app/Http/Controllers/PedidoController.php tienda/resources/js/Pages/Pedidos.vue tienda/tests/Feature/PedidoTest.php
devkit add tienda
```

La entrada de `tienda` en `devkit.toml` suma sus `muestras`:

```toml
muestras = ["app/Http/Controllers/PedidoController.php", "resources/js/Pages/Pedidos.vue", "tests/Feature/PedidoTest.php"]
```

```bash
devkit apply tienda --si
devkit check tienda
uv run python packages/pack/scripts/medir_contexto.py
uv run python packages/pack/scripts/medir_motor.py
```

`medir_contexto.py` da el piso, la mediana y el máximo por muestra;
`medir_motor.py`, los proyectos y las copias de reglas, sin nombres.
