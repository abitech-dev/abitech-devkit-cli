<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-oscuro.svg">
    <img alt="DevKit CLI" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-claro.svg" height="80">
  </picture>
</p>

<h1 align="center">DevKit CLI</h1>

<p align="center">Mantiene iguales las reglas, skills y hooks de los agentes de IA en todos los proyectos de una persona o de un equipo</p>

<p align="center">
  <a href="https://pypi.org/project/abitechdev-devkit/"><img alt="Versión publicada" src="https://img.shields.io/pypi/v/abitechdev-devkit?style=flat&color=1c6ccc&label=versi%C3%B3n"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/actions/workflows/ci.yml"><img alt="Integración continua" src="https://img.shields.io/github/actions/workflow/status/abitech-dev/abitech-devkit-cli/ci.yml?branch=main&style=flat&label=integraci%C3%B3n%20continua"></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/abitech-dev/abitech-devkit-cli"><img alt="OpenSSF Scorecard" src="https://img.shields.io/ossf-scorecard/github.com/abitech-dev/abitech-devkit-cli?style=flat&label=openssf%20scorecard"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/LICENSE"><img alt="Licencia Apache 2.0" src="https://img.shields.io/badge/licencia-Apache%202.0-2ea043?style=flat"></a>
</p>

<p align="center">
  <a href="https://abitech-dev.github.io/abitech-devkit-cli/">Sitio</a> &nbsp;|&nbsp;
  <a href="#qué-instalar">Qué instalar</a> &nbsp;|&nbsp;
  <a href="#uso">Uso</a> &nbsp;|&nbsp;
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/README.en.md">English</a>
</p>

El comando `devkit` guarda en un repositorio de git las reglas, skills y
hooks de sus agentes de IA. Cada proyecto recibe las de su stack con
`devkit apply`, `devkit status` muestra qué copia cambió y `devkit save`
guarda en el repositorio lo que se editó en un proyecto. Sirve a quien
trabaja solo en varios proyectos, a un equipo y a quien trabaja con más de
una organización. Está hecho para Claude Code; Codex, Cursor, Copilot y
otros agentes reciben un `AGENTS.md` con el índice de reglas y las skills.

Con diez proyectos y cuatro personas, cada regla copiada a mano cambia por
su lado y nadie sabe cuál es la vigente. devkit deja una sola fuente, avisa
de cada copia distinta y devuelve al repositorio la mejora hecha en un
proyecto. Es una versión 0.x, en alfa, y está en español.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/diagramas/capas-dark.svg">
  <img alt="El repositorio de configuración, el pack y machine.toml entran al núcleo del motor, que reparte entre los adaptadores claude y agents-md; estos escriben en la carpeta global y en cada proyecto, y save devuelve lo editado al repositorio" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/diagramas/capas.svg">
</picture>

## Resultados medidos

| Dueño | Cifra | Qué mide |
| --- | --- | --- |
| Motor | 172 copias de 41 reglas en 24 proyectos | lo que reparte una sola fuente en los proyectos de quienes mantienen devkit |
| Pack | 293 de 300 respuestas con la regla; 16 de 300 sin ella | 60 casos de 42 reglas con `claude-haiku-5-5`; con `claude-sonnet-5-5`, 119 de 126 y 23 de 126 |
| Claude Code y el pack | unos 8k tokens fijos y unos 16k al tocar un archivo | el contexto que ocupan las reglas; `devkit check` falla por encima de 31k |

Medido el 2026-12-19, solo en Claude Code. El método, los límites y cómo
reproducirlo figuran en [Resultados medidos](https://abitech-dev.github.io/abitech-devkit-cli/explicacion/resultados/).

## Qué instalar

El motor es el comando `devkit` y no trae ninguna regla. El pack
`estandar` trae 14 reglas de base, 36 por tecnología, 12 prácticas y 11
perfiles de stack, en español.

| Opción | Para quién | Comando |
| --- | --- | --- |
| Motor y pack `estandar`, recomendada para empezar | personas y equipos que trabajan en español y quieren partir de reglas ya escritas | `uv tool install abitechdev-devkit --with abitechdev-devkit-pack` |
| Motor y pack propio | equipos con su propio estándar o que trabajan en otro idioma | `uv tool install abitechdev-devkit --with <su-pack>` |
| Solo el motor | quien ya tiene sus reglas y quiere escribir el repositorio a mano | `uv tool install abitechdev-devkit` |

Requiere [uv](https://docs.astral.sh/uv/), git, `python` 3.11 o superior en
el PATH y haber abierto Claude Code al menos una vez. Cada fila se explica
en la [portada del sitio](https://abitech-dev.github.io/abitech-devkit-cli/#qué-instalar), y cada pieza del pack, en
[Contenido del pack](https://abitech-dev.github.io/abitech-devkit-cli/referencia/contenido-del-pack/).

## Inicio rápido

```bash
uv tool install abitechdev-devkit --with abitechdev-devkit-pack
devkit doctor
```

`devkit doctor` muestra las rutas que usará en esta máquina y no escribe
nada. El tutorial [Primeros pasos](https://abitech-dev.github.io/abitech-devkit-cli/tutoriales/primeros-pasos/) recorre
el ciclo completo en una carpeta de prueba, sin tocar su `~/.claude`.
Quien se suma a un equipo que ya lo usa sigue
[Sumarse a un equipo](https://abitech-dev.github.io/abitech-devkit-cli/guias/sumarse-a-un-equipo/), y quien lo lleva a
su equipo, [Llevar devkit a un equipo](https://abitech-dev.github.io/abitech-devkit-cli/guias/adoptar-devkit/).

## Uso

El ciclo de trabajo, sobre un proyecto o sobre todos:

```bash
devkit status          # qué difiere en cada destino
devkit plan mi-app     # qué escribiría apply
devkit apply mi-app    # copia la versión guardada
devkit save mi-app     # guarda lo editado en el repositorio
```

| Verbo | Para qué |
| --- | --- |
| `status` | diferencias entre el repositorio de configuración y cada destino |
| `plan` | lo que `apply` crearía, cambiaría o borraría |
| `apply` | aplica el plan, tras confirmar o con `--si` |
| `save` | guarda en el repositorio lo editado en el destino, tras confirmar o con `--si` |
| `check` | valida las reglas y mide su costo de contexto |
| `test` | corre los casos de comportamiento de las reglas |
| `doctor` | revisa versiones y rutas de la máquina |
| `init` | crea el repositorio de configuración de una organización |
| `join` | anota en la máquina el repositorio de una organización |
| `detect` | propone las reglas de un proyecto según su stack |
| `add` | declara un proyecto y anota su carpeta en la máquina |

Los cinco primeros actúan sobre `global`, un proyecto o `todo`, que es el valor por
defecto; `test` pide un proyecto y `doctor` no lleva objetivo. El detalle figura en la [referencia de comandos](https://abitech-dev.github.io/abitech-devkit-cli/referencia/comandos/).

### Configuración

| Archivo | Dónde vive | Qué guarda |
| --- | --- | --- |
| [`devkit.toml`](https://abitech-dev.github.io/abitech-devkit-cli/referencia/devkit-toml/) | cada repositorio de configuración | qué lleva cada destino |
| `devkit.lock` | junto a `devkit.toml` | la huella de cada pieza adoptada |
| [`machine.toml`](https://abitech-dev.github.io/abitech-devkit-cli/referencia/machine-toml/) | `~/.config/devkit/` | las rutas de esta máquina, fuera de git |

<details>
<summary>Ejemplo de <code>machine.toml</code></summary>

```toml
central = "~/dev/devkit-config"
espejos = ["//wsl.localhost/Ubuntu/home/persona/.claude"]

[organizaciones]
acme = "~/dev/acme-devkit-config"

[destinos]
mi-proyecto = "~/dev/mi-proyecto"
```

</details>

### Packs

Un pack trae la base, la biblioteca y los perfiles como paquete de
Python, y el repositorio de configuración lo activa con `paquetes = ["<pack>"]`.
El pack `estandar`, en español, figura en
[packages/pack](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.md);
cómo crear uno, en la [guía](https://abitech-dev.github.io/abitech-devkit-cli/guias/crear-un-pack/).

## Compatibilidad

| Python | Sistemas | Agentes |
| --- | --- | --- |
| 3.11 a 3.14 | Linux, Windows y macOS | Claude Code y los agentes que leen `AGENTS.md` |

Otro agente se suma con un paquete que registre su adaptador en el grupo de
*entry points* `devkit.adaptadores`. El motor rechaza un adaptador de otra
versión del contrato con un mensaje que nombra el paquete.

## Documentación

| Quiero… | Documento |
| --- | --- |
| Decidir si adoptarlo | [Antes de adoptarlo](https://abitech-dev.github.io/abitech-devkit-cli/explicacion/antes-de-adoptar/) |
| Conocer el significado de cada término | [Conceptos](https://abitech-dev.github.io/abitech-devkit-cli/explicacion/conceptos/) |
| Entender de dónde sale cada regla y cómo viaja un cambio | [Arquitectura y orquestación](https://abitech-dev.github.io/abitech-devkit-cli/explicacion/arquitectura/) |
| Usar la base y la biblioteca en español | [packages/pack](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.md) |
| Saber por qué se publica así | [ADR 0002](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/docs/decisiones/0002-publicar-en-pypi.md) |
| Ver los cambios por versión | [CHANGELOG.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md) |

## Contribuir

Los pasos y lo que revisa la integración continua figuran en
[CONTRIBUTING.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CONTRIBUTING.md). Para reportar una vulnerabilidad, siga
[SECURITY.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/SECURITY.md). Quien participa acepta el
[código de conducta](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CODE_OF_CONDUCT.md).

## Licencia

Copyright © 2026 ABItech Perú. Licencia Apache 2.0, cuyo texto figura en
[LICENSE](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/LICENSE).
