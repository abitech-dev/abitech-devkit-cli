# Resultados medidos

Para quien decide si adoptar devkit y quiere ver las cifras. Al terminar,
sabrá qué se midió, de quién es cada cifra y cómo repetirla.

En pocas palabras:

- Con la regla del pack, las respuestas siguen su convención en el 98 % de
  los casos. Sin ella, en el 5 %.
- Las reglas ocupan unos 8k tokens fijos en cada sesión de Claude Code.
- El motor reparte 172 copias de 41 reglas desde una sola fuente.

## ¿De quién es cada cifra?

- El pack trae las reglas y los casos que las prueban.
- Claude Code carga cada regla solo al tocar un archivo de su ruta.
- El motor reparte las reglas desde una fuente y vigila el tope de
  contexto.
- Las mismas reglas copiadas a mano darían el mismo efecto y el mismo
  costo. Lo que aporta el motor es no copiarlas a mano.

## ¿Cambian las reglas la respuesta?

| Respuestas que siguen la convención de la regla | Con la regla | Sin la regla |
| --- | --- | --- |
| `claude-haiku-5-5`, 60 casos, 600 sesiones | 98 % (293 de 300) | 5 % (16 de 300) |
| `claude-haiku-5-5`, un caso por regla | 98 % (206 de 210) | 6 % (12 de 210) |
| `claude-sonnet-5-5`, un caso por regla, 252 sesiones | 94 % (119 de 126) | 18 % (23 de 126) |

- Una regla de la biblioteca enseña una convención que el modelo no sigue
  solo, como `bg-linear-to-r` de Tailwind 4 o `use()` de React 19.
- Cada caso corre en una carpeta nueva, con su regla y sin ella. Pasa si
  cumple con la regla y no sin ella.
- La biblioteca tiene 48 reglas y 42 de ellas tienen casos, 60 en total.
  De las 14 reglas de la base, 4 tienen casos, que estas cifras no cuentan.
- Las 41 reglas de la tabla del motor son las que usan los proyectos del
  autor.

??? detalle "Método y aislamiento"

    - Cada regla trae sus casos en un `<regla>.cases.json`, con una tarea
      corta y los patrones que la respuesta debe tener o no tener.
    - Cada caso corre 5 sesiones con la regla y 5 sin ella. Pasa si cumple
      en al menos 3 con la regla y no lo hace sin ella. El que cumple igual
      sin la regla se marca «no discrimina».
    - Ninguna de las sesiones carga la configuración de usuario. Las
      sesiones corren con `--setting-sources project,local`,
      `--strict-mcp-config` y sin memoria automática, fuera de la carpeta
      del usuario.
    - Siguen cargando los plugins que la instalación de Claude Code
      administra por su cuenta.
    - El costo de cada corrida es la suma del `total_cost_usd` que estima
      Claude Code en cada sesión.

??? detalle "Haiku, todos los casos"

    Modelo `claude-haiku-5-5`, 60 casos, 5 sesiones con la regla y 5 sin
    ella. Fueron 600
    sesiones en 19 minutos, con 4 en paralelo, y US$ 1,85.

    - Con la regla cumplen 293 de 300 respuestas. Sin ella, 16 de 300.
    - Distinguen su regla 57 de los 60 casos.
    - Los otros tres, de `tech/tanstack-query`, `tech/python-package` y
      `tech/react-testing`, se cumplen a menudo también sin la regla.
      Quedan como están, porque corregirlos y medir solo esos inflaría la
      cifra.

    La salida de cada caso está en
    [efecto-reglas-haiku.txt](datos/efecto-reglas-haiku.txt).

??? detalle "Sonnet, un caso por regla"

    Modelo `claude-sonnet-5-5`, el primer caso de cada una de las 42 reglas
    con 3 sesiones con la regla y 3 sin ella, y `--uno-por-regla`. Fueron 252 sesiones en 7
    minutos, con 4 en paralelo, y US$ 10,51.

    - El primero de cada archivo de casos se elige sin mirar ningún
      resultado. La muestra cabe en el tope de gasto de `--tope-usd`.
    - Con 3 sesiones, un caso pasa si cumple en 2 con la regla y en menos de
      2 sin ella.
    - Con la regla cumplen 119 de 126 respuestas. Sin ella, 23 de 126.
      Distinguen su regla 32 de los 42 casos.
    - Ocho casos se cumplen también sin la regla, porque Sonnet ya sigue
      esas convenciones. Son los de `practices/release/tag`, `tech/blade`,
      `tech/channels`, `tech/seo`, `tech/tanstack-query`,
      `tech/web-security`, `tech/react-testing` y `tech/vue-testing`.
    - Dos casos fallan con la regla. En `tech/react-hook-form` la respuesta
      no usa `z.email()`. En `tech/python-package` guarda el nombre del
      ajuste en una constante y el patrón espera el texto literal en
      `getattr`.

    La salida de cada caso está en
    [efecto-reglas-sonnet.txt](datos/efecto-reglas-sonnet.txt).

## ¿Cuánto contexto ocupan?

| Medida | Tokens |
| --- | --- |
| Piso de toda sesión, con las reglas sin `paths` y el `CLAUDE.md` | unos 8k |
| Al tocar un archivo, mediana | unos 16k |
| Tope por archivo que impone `check` | 31k |

- Claude Code carga una regla con `paths` solo al tocar un archivo que
  coincide. Las reglas sin `paths` y el `CLAUDE.md` cargan en toda sesión.
- Son medianas de 22 proyectos del autor, con 89 muestras. Ninguna muestra
  pasa de 31k.
- El proyecto de ejemplo da unos 6k de piso y unos 12k al tocar un
  archivo.
- Una sesión que toca varios archivos suma las reglas de cada uno. La cifra
  no cuenta las descripciones de las skills ni lo que inyectan los hooks.

??? detalle "Calibración y proyecto de ejemplo"

    - `check` divide los bytes de las reglas entre 2,25. El factor sale del
      uso que informa `claude -p --output-format json` con y sin las reglas
      en un `CLAUDE.md`.
    - Las 14 reglas de la base, 53 KB, ocupan 23 578 tokens con
      `claude-haiku-5-5` y con `claude-sonnet-5-5`. 60 KB de la biblioteca
      ocupan 26 721 con Haiku.
    - Esos 23 578 tokens juntan las 14 reglas para calibrar. En una sesión
      cargan solo las 7 sin `paths`, y por eso el piso ronda los 8k.
    - Es una estimación. Otro texto u otro tokenizador dan otra cifra.
    - Los proyectos del autor se midieron en bytes y se pasaron a tokens con
      ese factor.
    - Un proyecto Laravel, Inertia y Vue creado con `devkit init`, `add` y
      `apply` tiene un piso de unos 6k tokens. Carga unos 8k al tocar un
      controlador, unos 12k al tocar una prueba y unos 15k al tocar una
      pantalla Vue.

## ¿Qué hace el motor?

| Medida | Valor |
| --- | --- |
| Proyectos declarados en la máquina del autor | 24, en 3 organizaciones |
| Copias de reglas de la biblioteca que reparte una sola fuente | 172 copias de 41 reglas; la más repetida va en 11 proyectos |
| `apply global` en una máquina nueva | 32 archivos en 1,2 s |
| `apply` de un proyecto Laravel, Inertia y Vue | 11 archivos en unos 2 s |
| `status` de ese proyecto | sin diferencias, en 1 s |

Los conteos salen de `medir_motor.py` sobre la configuración del autor.
Los tiempos salen del proyecto de ejemplo, en Windows. En una máquina
nueva, `apply global` escribe 32 archivos. Las guías muestran 33 porque su
ejemplo borra además una regla vieja.

## ¿Qué límites tienen las cifras?

- La cifra mide si la respuesta sigue la convención. No mide si el código
  funciona ni cuánto cumple un agente en trabajo real.
- Los casos se eligieron y se corrigieron para que distingan su regla. Son
  tareas de una respuesta, juzgadas por patrones.
- Con Sonnet, la respuesta sin la regla cumple más a menudo que con Haiku.
  Opus no se midió.
- Todo se midió en Claude Code. Con [`AGENTS.md`](../guias/usar-agents-md.md)
  las reglas llegan como índice, y estas cifras no se trasladan.
- No se cronometró cuánto tarda una persona en leer, instalar y sumar su
  primer proyecto.

??? detalle "Cuándo se midió cada cifra"

    | Medida | Fecha | Motor y pack | Commit |
    | --- | --- | --- | --- |
    | Efecto de cada regla con Haiku | 2026-12-19 | 0.10.6 | `98cab09` |
    | Efecto de cada regla con Sonnet | 2026-12-19 | 0.10.6 | `b17165d` |
    | Cifras del motor | 2026-12-19 | 0.10.6 | `535c4d1` |
    | Contexto en los proyectos del autor, en bytes | 2026-12-18 | 0.10.6 | `568b093` |
    | Calibración y contexto del proyecto de ejemplo | 2026-12-19 | 0.10.6 | `d0dfde5` |

??? detalle "Lo que se midió y no se adoptó"

    Antes de sumar un mapa del código o un servidor de lenguaje al pack, se
    midió si ayudan al agente a encontrar los archivos de un arreglo. Fueron
    cinco arreglos reales en un repositorio privado de 1 900 archivos, con
    términos del dominio en español. Fueron 40 sesiones con Sonnet, de solo
    lectura, a US$ 7,41.

    | Configuración | Aciertos | Turnos | Tokens de entrada |
    | --- | --- | --- | --- |
    | Sin servidor | 0,78 | 9,4 | 300k |
    | codebase-memory-mcp 0.13.0 | 0,80 | 11,2 | 346k (+15 %) |
    | `php-lsp` y `typescript-lsp` | 0,80 | 11,0 | 333k (+11 %) |
    | Serena 2.1.0 | 0,80 | 11,8 | 380k (+27 %) |

    Ninguno bajó los tokens y los aciertos casi no cambiaron, así que no se
    adoptó. En ese repositorio, Grep llega antes que el mapa.

## ¿Cómo se reproduce?

??? detalle "Comandos para repetir las cifras"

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

    Las cifras del motor y del contexto salen de la máquina donde se corren.
    El proyecto de ejemplo se arma en una carpeta de prueba. La primera
    línea aparta `HOME` y `XDG_CONFIG_HOME`, así nada se escribe en su
    `~/.claude` real:

    ```bash
    export HOME=~/prueba-contexto XDG_CONFIG_HOME=~/prueba-contexto/.config
    mkdir -p "$HOME/.claude" && cd "$HOME"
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

    Después, en la misma terminal y desde la copia de este repositorio:

    ```bash
    devkit apply tienda --si
    devkit check tienda
    uv run python packages/pack/scripts/medir_contexto.py
    uv run python packages/pack/scripts/medir_motor.py
    ```

    `medir_contexto.py` da el piso, la mediana y el máximo por muestra;
    `medir_motor.py`, los proyectos y las copias de reglas, sin nombres.

## Siguiente paso

- [Antes de adoptarlo](antes-de-adoptar.md), con las demás dudas.
- [Contenido del pack](../referencia/contenido-del-pack.md), con cada regla
  medida.
