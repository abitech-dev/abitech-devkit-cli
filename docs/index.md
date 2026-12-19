---
title: Inicio
hide:
  - navigation
  - toc
---

<div class="dk-hero" markdown>

![DevKit CLI](imagenes/logo-claro.svg#only-light)
![DevKit CLI](imagenes/logo-oscuro.svg#only-dark)

# Las instrucciones de sus agentes de IA, <span>en un solo lugar</span>

<p class="dk-hero__lema">Reglas, skills y hooks en un repositorio de configuración.
<code>devkit</code> lleva a cada agente y a cada proyecto solo lo suyo, y
trae de vuelta lo que se edita allí.</p>

[Empezar en 15 minutos :material-arrow-right:](tutoriales/primera-organizacion.md){ .md-button .md-button--primary }
[Ver en GitHub :fontawesome-brands-github:](https://github.com/abitech-dev/abitech-devkit-cli){ .md-button }

</div>

## Instalación

=== "Solo el motor"

    ```bash
    uv tool install abitechdev-devkit
    devkit doctor
    ```

    Con el motor solo, `init`, `apply`, `status`, `save` y `check`
    funcionan con las reglas de su organización. `test` necesita un pack
    que traiga su probador de casos.

=== "Con el pack estandar"

    ```bash
    uv tool install abitechdev-devkit --with abitechdev-devkit-pack
    devkit doctor
    ```

    El pack `estandar` trae una base, una biblioteca y perfiles en
    español.

## El ciclo de trabajo

<div class="dk-ciclo" markdown>
<div markdown>`status`

Qué difiere en cada destino.
</div>
<div markdown>`plan`

Qué escribiría `apply`.
</div>
<div markdown>`apply`

Copia la versión guardada.
</div>
<div markdown>`save`

Guarda lo editado en el repositorio.
</div>
</div>

![devkit copia del repositorio de configuración a la carpeta global de cada agente y a cada proyecto, y trae de vuelta lo editado allí](diagramas/flujo.svg#only-light)
![devkit copia del repositorio de configuración a la carpeta global de cada agente y a cada proyecto, y trae de vuelta lo editado allí](diagramas/flujo-dark.svg#only-dark)

## Qué resuelve

<div class="grid cards" markdown>

-   :material-source-branch:{ .lg } __Una fuente, varios destinos__

    La carpeta global de cada agente y cada proyecto reciben solo lo suyo.

-   :material-swap-horizontal:{ .lg } __Ida y vuelta__

    `status` muestra la diferencia y `save` guarda lo editado en un
    proyecto.

-   :material-domain:{ .lg } __Una configuración por organización__

    Cada organización guarda la suya en un repositorio propio.

-   :material-lock-outline:{ .lg } __Privado o compartido__

    Un proyecto privado queda fuera de su git; uno compartido se versiona.

-   :material-gauge:{ .lg } __Costo de contexto__

    `check` valida las reglas y mide los tokens que carga cada archivo.

-   :material-robot-outline:{ .lg } __Claude Code y AGENTS.md__

    Codex, Cursor, Copilot y otros leen el `AGENTS.md` y las skills de
    `.agents/`.

</div>

## Por dónde seguir

<div class="grid cards dk-dos" markdown>

-   :material-school-outline:{ .lg } __Aprender__

    ---

    - [:octicons-arrow-right-24: Crear un repositorio de configuración](tutoriales/primera-organizacion.md)
    - [:octicons-arrow-right-24: Repositorio de configuración a mano](tutoriales/repositorio-a-mano.md)

-   :material-hammer-wrench:{ .lg } __Lograr una tarea__

    ---

    - [:octicons-arrow-right-24: Adoptar devkit en una organización](guias/adoptar-devkit.md)
    - [:octicons-arrow-right-24: Guardar mis preferencias personales](guias/mis-preferencias.md)
    - [:octicons-arrow-right-24: Usar AGENTS.md con otros agentes](guias/usar-agents-md.md)
    - [:octicons-arrow-right-24: Crear un pack de contenido](guias/crear-un-pack.md)
    - [:octicons-arrow-right-24: Escribir un adaptador](guias/escribir-un-adaptador.md)
    - [:octicons-arrow-right-24: Verificar una versión](guias/verificar-una-version.md)

-   :material-book-search-outline:{ .lg } __Consultar__

    ---

    - [:octicons-arrow-right-24: Comandos](referencia/comandos.md)
    - [:octicons-arrow-right-24: devkit.toml](referencia/devkit-toml.md)
    - [:octicons-arrow-right-24: machine.toml](referencia/machine-toml.md)
    - [:octicons-arrow-right-24: Contratos de packs y adaptadores](referencia/contratos.md)

-   :material-lightbulb-on-outline:{ .lg } __Entender__

    ---

    - [:octicons-arrow-right-24: Arquitectura](explicacion/arquitectura.md)
    - [:octicons-arrow-right-24: Modos privado y compartido](explicacion/modos.md)
    - [:octicons-arrow-right-24: Resultados medidos](explicacion/resultados.md)

</div>
