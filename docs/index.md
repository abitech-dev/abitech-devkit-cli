---
title: Un mismo estándar para sus agentes de IA, en todos sus proyectos
description: Mantiene iguales las reglas, skills y hooks de los agentes de IA en todos los proyectos de una persona o de un equipo.
hide:
  - navigation
  - toc
  - footer
---

<div class="dk-hero" markdown>
<div class="dk-hero__texto" markdown>

# Un mismo estándar para sus agentes de IA, en todos sus proyectos

El comando `devkit` guarda en un repositorio de git las reglas, skills y
hooks de sus agentes. Cada proyecto recibe las de su stack con
`devkit apply`, `devkit status` muestra qué copia cambió y `devkit save`
guarda en el repositorio lo que usted editó en un proyecto.

<p class="dk-hero__para">Para quien trabaja solo en varios proyectos, para un
equipo y para quien trabaja con más de una organización. Hecho para Claude
Code; Codex, Cursor, Copilot y otros agentes reciben un <code>AGENTS.md</code>
con el índice de reglas y las skills.</p>

[Probarlo en una carpeta de prueba](tutoriales/primeros-pasos.md){ .md-button .md-button--primary }
[Antes de adoptarlo](explicacion/antes-de-adoptar.md){ .md-button }

<p class="dk-hero__nota">Versión 0.x, en alfa. Documentación, comandos y
reglas del pack en español.
<a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/README.en.md" hreflang="en" lang="en">English</a></p>

</div>
<figure class="dk-terminal">
<pre><code><span class="dk-terminal__indicador">$</span> devkit status mi-app
mi-app (privado): 3 diferencias
  solo en el repositorio: CLAUDE.md
  solo en la biblioteca: rules/tech/python-testing.md
  solo en la biblioteca: rules/tech/python.md</code></pre>
<figcaption><code>status</code> compara el repositorio de configuración con
la carpeta del proyecto. Aquí faltan tres archivos por copiar.</figcaption>
</figure>
</div>

## Qué cambia al usarlo

Un agente de IA lee sus instrucciones en la carpeta de cada proyecto y en
una carpeta global de la máquina. Con un proyecto se escriben una vez. Con
diez proyectos y cuatro personas, cada regla se copia a mano, cada copia
cambia por su lado y nadie sabe cuál es la vigente.

| Tarea | A mano | Con devkit |
| --- | --- | --- |
| Llevar una regla a los proyectos que usan esa tecnología | copiar el archivo a cada `.claude/rules/` | `devkit apply` la copia a los proyectos cuyo perfil la incluye |
| Saber qué copia cambió | abrir y comparar carpetas | `devkit status` lista cada archivo distinto, por proyecto |
| Devolver una mejora hecha en un proyecto | acordarse de copiarla a los demás | `devkit save` la guarda en el repositorio y `save --pr` la sube en una rama para revisarla en un PR |
| Preparar la máquina de quien se suma | explicarle qué copiar y dónde | clona el repositorio, instala la versión fijada y corre `join` y `apply` |
| Usar las reglas en un proyecto ajeno | cuidar de no versionarlas | el modo privado las excluye con `.git/info/exclude` |
| Hacer cumplir la norma de commits | confiar en que el agente la recuerde | con el pack, un hook `commit-msg` de git revisa cada mensaje |

Que una regla cargue solo al tocar un archivo que coincide es una función
de Claude Code (`paths`), y devkit no la aporta. Reparte las reglas que la
usan y avisa cuando una nunca carga.

## Lo que se ha medido

<div class="dk-cifras" markdown>
<div markdown>
<span class="dk-dueno">Motor</span>
<strong class="dk-cifra">172 copias de 41 reglas</strong>

llegan a 24 proyectos de 3 repositorios de configuración desde una sola
fuente, y `devkit status` dice cuál difiere. Son los proyectos de quienes
mantienen devkit, no una muestra de terceros.
</div>
<div markdown>
<span class="dk-dueno">Pack</span>
<strong class="dk-cifra">293 de 300</strong>

respuestas siguen la convención con la regla cargada; sin ella, 16 de 300.
Son 60 casos de 42 reglas con Claude Haiku, escritos para convenciones que
el modelo no sigue por sí solo.
</div>
<div markdown>
<span class="dk-dueno">Claude Code y el pack</span>
<strong class="dk-cifra">Unos 16 000 tokens</strong>

ocupan las reglas de un proyecto al tocar un archivo, y unos 8 000 son
fijos en toda sesión. `devkit check` falla si un archivo pasa de 31 000.
</div>
</div>

[Método, límites y datos](explicacion/resultados.md). Todavía no hay
medición del tiempo de incorporación con personas ajenas al equipo ni
mediciones con agentes distintos de Claude Code.

## Elija su punto de partida

<div class="dk-puertas" markdown>
<div markdown>
### Trabajo solo

No necesita una organización ni un servidor de git. Su repositorio de
configuración puede ser una carpeta con git en su máquina. El tutorial lo
arma en una carpeta de prueba, sin tocar su `~/.claude`.

[Primeros pasos](tutoriales/primeros-pasos.md)
</div>
<div markdown>
### Llevo un equipo

El estándar del equipo vive en un repositorio. Los cambios entran por PR y
la integración continua corre `devkit check`.

[Antes de adoptarlo](explicacion/antes-de-adoptar.md) ·
[Llevar devkit a un equipo](guias/adoptar-devkit.md)
</div>
<div markdown>
### Me sumo a un equipo

Clone el repositorio de su equipo, instale la versión que fija y ejecute
`devkit join` y `devkit apply global`. Después anote la carpeta de cada
proyecto.

[Sumarse a un equipo](guias/sumarse-a-un-equipo.md)
</div>
</div>

¿Trabaja para su empleador y además en proyectos propios? Cada organización
mantiene su repositorio y un solo `devkit status` cubre los proyectos de
todas. [Varias organizaciones](guias/sumarse-a-un-equipo.md#varias-organizaciones)
dice qué se comparte entre ellas y qué no.

## Qué instalar

devkit tiene dos piezas. El motor es el comando `devkit` y no trae ninguna
regla. Un pack es contenido; el pack `estandar` trae 14 reglas de base, 36
por tecnología, 12 prácticas y 11 perfiles de stack, en español.

| Opción | Para quién | Comando |
| --- | --- | --- |
| Motor y pack `estandar`, recomendada para empezar | personas y equipos que trabajan en español y quieren partir de reglas ya escritas, para ajustarlas después | `uv tool install abitechdev-devkit --with abitechdev-devkit-pack` |
| Motor y pack propio | equipos con su propio estándar o que trabajan en otro idioma | `uv tool install abitechdev-devkit --with <su-pack>` |
| Solo el motor | quien ya tiene sus reglas y quiere escribir el repositorio a mano | `uv tool install abitechdev-devkit` |

El pack `estandar` se usa tal cual, se ajusta reemplazando una regla con un
archivo de la misma ruta en su repositorio, o se sustituye por un pack
propio. [Contenido del pack](referencia/contenido-del-pack.md) lista cada
pieza y cómo cambiarla; [Empezar sin el pack](guias/empezar-sin-el-pack.md)
y [Crear un pack](guias/crear-un-pack.md) cubren las otras dos filas.

Requiere [uv](https://docs.astral.sh/uv/), git, `python` 3.11 o superior en
el PATH y haber abierto Claude Code al menos una vez, para que exista
`~/.claude`.

```bash
uvx --from abitechdev-devkit devkit --version
uv tool install abitechdev-devkit --with abitechdev-devkit-pack
devkit doctor
```

La primera línea prueba el comando sin instalarlo. `devkit doctor` muestra
las rutas que usará en esta máquina y no escribe nada. El siguiente paso es
[Primeros pasos](tutoriales/primeros-pasos.md), que trabaja en una carpeta
de prueba.

## Cómo funciona

<div class="dk-diagrama" markdown>
[![El repositorio de configuración, el pack y machine.toml entran al núcleo del motor, que reparte entre los adaptadores claude y agents-md; estos escriben en la carpeta global y en cada proyecto, y save devuelve lo editado al repositorio](diagramas/capas.svg#only-light)![El repositorio de configuración, el pack y machine.toml entran al núcleo del motor, que reparte entre los adaptadores claude y agents-md; estos escriben en la carpeta global y en cada proyecto, y save devuelve lo editado al repositorio](diagramas/capas-dark.svg#only-dark)](diagramas/capas.svg)
</div>

1. Usted guarda las reglas en un repositorio de configuración. Las comunes
   pueden venir de un pack.
2. `devkit apply` muestra qué va a escribir y, tras su confirmación, copia
   a `~/.claude` lo que vale en todo proyecto y a cada proyecto las reglas
   de su stack.
3. El agente las lee al abrir el proyecto. Lo que usted edita allí vuelve
   al repositorio con `devkit save`.

<p class="dk-verbos"><code>status</code> dice qué difiere ·
<code>plan</code> dice qué se escribiría · <code>apply</code> copia al
proyecto · <code>save</code> guarda en el repositorio</p>

| Qué recibe | Claude Code | Agentes que leen `AGENTS.md` |
| --- | --- | --- |
| Reglas | cargan al tocar un archivo que coincide | un índice que el agente consulta cuando lo decide |
| Skills | sí | sí, en `.agents/` |
| Hooks y subagentes | sí | no |
| Medido | sí | no |

[Arquitectura, orquestación y tecnologías](explicacion/arquitectura.md)

## Antes de adoptarlo

- Es una versión 0.x. Los comandos y las claves pueden cambiar entre
  versiones menores, y cada cambio figura en el
  [CHANGELOG](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md).
- Está en español. Los mensajes del comando, las claves de `devkit.toml` y
  las reglas del pack no tienen versión en inglés.
- `devkit apply global` deja como copia del repositorio varias carpetas de
  `~/.claude` y reemplaza algunas claves de `settings.json`. Si ya usa
  Claude Code, revise
  [qué escribe en cada máquina](explicacion/antes-de-adoptar.md#qué-escribe-en-cada-máquina)
  antes del primer `apply`.
- El pack `estandar` trae opiniones, entre ellas commits con ámbito
  obligatorio, código en español y hooks que rigen en toda la máquina.
  [Contenido del pack](referencia/contenido-del-pack.md) las lista con la
  forma de cambiar cada una.

### Cuándo no le conviene

- Tiene un solo proyecto y usa solo Claude Code. Las reglas en
  `.claude/rules/` con `paths` cubren ese caso sin otra herramienta.
- Solo necesita repartir skills y hooks de Claude Code. Un plugin lo hace
  sin devkit; lo que un plugin no lleva son reglas con `paths`.
- Su equipo no lee español, o usa solo Cursor o Copilot.

[Empezar con el tutorial](tutoriales/primeros-pasos.md){ .md-button .md-button--primary }

<p class="dk-enlaces"><a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md">CHANGELOG</a> ·
<a href="https://github.com/abitech-dev/abitech-devkit-cli/issues">Incidencias</a> ·
<a href="https://pypi.org/project/abitechdev-devkit/">PyPI</a> ·
<a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/LICENSE">Licencia Apache 2.0</a></p>
