---
title: Deje de copiar su CLAUDE.md de un repositorio a otro
description: Un repositorio de git para las reglas, skills y hooks de sus agentes de IA; cada proyecto recibe solo las de su stack.
hide:
  - navigation
  - toc
  - footer
---

<div class="dk-hero" markdown>
<div class="dk-hero__texto" markdown>

# Deje de copiar su CLAUDE.md de un repositorio a otro

<p class="dk-hero__lema">Un solo repositorio de git guarda las reglas, skills y hooks de sus agentes. Cada proyecto recibe solo las de su stack, y lo que mejora en uno llega a los demás.</p>

[Pídaselo a Claude Code](tutoriales/index.md#pídaselo-a-claude-code){ .md-button .md-button--primary }
[Antes de adoptarlo](explicacion/antes-de-adoptar.md){ .md-button }

<p class="dk-nota dk-instalar__titulo"><a href="guias/empezar-en-su-maquina/">O instálelo a mano</a></p>

<div class="dk-instalar" markdown>

```bash
--8<-- "instalar.txt"
```

</div>

<p class="dk-nota dk-requisitos" markdown="span">
--8<-- "requisitos.md"
</p>

<div class="dk-confianza" markdown>

<span>:material-scale-balance: Libre, Apache-2.0</span>
<span>:material-git: Sus archivos, en su git</span>
<span>:material-cloud-off-outline: Sin servicio externo</span>
<span>:material-chart-box-outline: [98 % frente a 5 %, medido](explicacion/resultados.md)</span>

</div>

</div>
<figure class="dk-flujo"><svg class="f-svg f-ancho" viewBox="0 0 560 372" role="img" aria-labelledby="f-t1 f-d1"><title id="f-t1">Ciclo de devkit apply y devkit save</title><desc id="f-d1">El repositorio de configuración guarda las reglas base, laravel, react y django. devkit apply copia a cada proyecto la base y la regla de su stack. La base se edita en la tienda, devkit save la devuelve al repositorio y apply la lleva al panel y a la api.</desc><line class="f-linea" x1="168" y1="186" x2="370" y2="54"/><line class="f-linea" x1="168" y1="186" x2="370" y2="174"/><line class="f-linea" x1="168" y1="186" x2="370" y2="294"/><rect class="f-caja" x="4" y="92" width="164" height="188" rx="12"/><path class="f-icono" transform="translate(20 106) scale(0.75)" d="M7 18m-2 0a2 2 0 1 0 4 0a2 2 0 1 0 -4 0M7 6m-2 0a2 2 0 1 0 4 0a2 2 0 1 0 -4 0M17 6m-2 0a2 2 0 1 0 4 0a2 2 0 1 0 -4 0M7 8v8M9 18h6a2 2 0 0 0 2 -2v-5M14 14l3 -3l3 3"/><text class="f-titulo" x="46" y="120">Repositorio</text><text class="f-sub" x="46" y="135">de configuración</text><g class="f-chip"><rect x="22" y="148" width="128" height="24" rx="12"/><text x="86" y="164.5" text-anchor="middle">base</text></g><g class="f-chip"><rect x="22" y="179" width="128" height="24" rx="12"/><text x="86" y="195.5" text-anchor="middle">laravel</text></g><g class="f-chip"><rect x="22" y="210" width="128" height="24" rx="12"/><text x="86" y="226.5" text-anchor="middle">react</text></g><g class="f-chip"><rect x="22" y="241" width="128" height="24" rx="12"/><text x="86" y="257.5" text-anchor="middle">django</text></g><circle class="f-insignia" cx="146" cy="151" r="5"/><rect class="f-caja" x="370" y="4" width="186" height="100" rx="12"/><path class="f-icono" transform="translate(382 16) scale(0.7)" d="M5 4h4l3 3h7a2 2 0 0 1 2 2v8a2 2 0 0 1 -2 2h-14a2 2 0 0 1 -2 -2v-11a2 2 0 0 1 2 -2"/><text class="f-titulo" x="406" y="30">tienda <tspan class="f-sub">· Laravel</tspan></text><rect class="f-hueco" x="382" y="60" width="70" height="24" rx="12"/><rect class="f-hueco" x="460" y="60" width="84" height="24" rx="12"/><g class="f-chip f-llega"><rect x="382" y="60" width="70" height="24" rx="12"/><text x="417" y="76.5" text-anchor="middle">base</text></g><g class="f-chip f-llega"><rect x="460" y="60" width="84" height="24" rx="12"/><text x="502" y="76.5" text-anchor="middle">laravel</text></g><rect class="f-editado" x="380" y="58" width="74" height="28" rx="14"/><path class="f-lapiz" transform="translate(444 48) scale(0.7)" d="M4 20h4l10.5 -10.5a2.828 2.828 0 1 0 -4 -4l-10.5 10.5v4M13.5 6.5l4 4"/><rect class="f-caja" x="370" y="124" width="186" height="100" rx="12"/><path class="f-icono" transform="translate(382 136) scale(0.7)" d="M5 4h4l3 3h7a2 2 0 0 1 2 2v8a2 2 0 0 1 -2 2h-14a2 2 0 0 1 -2 -2v-11a2 2 0 0 1 2 -2"/><text class="f-titulo" x="406" y="150">panel <tspan class="f-sub">· React</tspan></text><rect class="f-hueco" x="382" y="180" width="70" height="24" rx="12"/><rect class="f-hueco" x="460" y="180" width="84" height="24" rx="12"/><g class="f-chip f-llega"><rect x="382" y="180" width="70" height="24" rx="12"/><text x="417" y="196.5" text-anchor="middle">base</text></g><g class="f-chip f-llega"><rect x="460" y="180" width="84" height="24" rx="12"/><text x="502" y="196.5" text-anchor="middle">react</text></g><rect class="f-propaga" x="380" y="178" width="74" height="28" rx="14"/><rect class="f-caja" x="370" y="244" width="186" height="100" rx="12"/><path class="f-icono" transform="translate(382 256) scale(0.7)" d="M5 4h4l3 3h7a2 2 0 0 1 2 2v8a2 2 0 0 1 -2 2h-14a2 2 0 0 1 -2 -2v-11a2 2 0 0 1 2 -2"/><text class="f-titulo" x="406" y="270">api <tspan class="f-sub">· Django</tspan></text><rect class="f-hueco" x="382" y="300" width="70" height="24" rx="12"/><rect class="f-hueco" x="460" y="300" width="84" height="24" rx="12"/><g class="f-chip f-llega"><rect x="382" y="300" width="70" height="24" rx="12"/><text x="417" y="316.5" text-anchor="middle">base</text></g><g class="f-chip f-llega"><rect x="460" y="300" width="84" height="24" rx="12"/><text x="502" y="316.5" text-anchor="middle">django</text></g><rect class="f-propaga" x="380" y="298" width="74" height="28" rx="14"/><circle class="f-punto f-ida" cx="168" cy="186.0" r="5" style="--x:202px;--y:-132.0px"/><circle class="f-punto f-ida" cx="168" cy="186.0" r="5" style="--x:202px;--y:-12.0px"/><circle class="f-punto f-ida" cx="168" cy="186.0" r="5" style="--x:202px;--y:108.0px"/><circle class="f-punto f-vuelta" cx="370" cy="54.0" r="5" style="--x:-202px;--y:132.0px"/><circle class="f-punto f-reparte" cx="168" cy="186.0" r="5" style="--x:202px;--y:-12.0px"/><circle class="f-punto f-reparte" cx="168" cy="186.0" r="5" style="--x:202px;--y:108.0px"/><circle class="f-dot-apply" cx="9" cy="362" r="4"/><text class="f-sub" x="18" y="366">devkit apply</text><circle class="f-dot-save" cx="109" cy="362" r="4"/><text class="f-sub" x="118" y="366">devkit save</text></svg><svg class="f-svg f-angosto" viewBox="0 0 340 470" role="img" aria-labelledby="f-t0 f-d0"><title id="f-t0">Ciclo de devkit apply y devkit save</title><desc id="f-d0">El repositorio de configuración guarda las reglas base, laravel, react y django. devkit apply copia a cada proyecto la base y la regla de su stack. La base se edita en la tienda, devkit save la devuelve al repositorio y apply la lleva al panel y a la api.</desc><line class="f-linea" x1="170" y1="158" x2="60" y2="290"/><line class="f-linea" x1="170" y1="158" x2="170" y2="290"/><line class="f-linea" x1="170" y1="158" x2="280" y2="290"/><rect class="f-caja" x="70" y="8" width="200" height="150" rx="12"/><path class="f-icono" transform="translate(84 20) scale(0.75)" d="M7 18m-2 0a2 2 0 1 0 4 0a2 2 0 1 0 -4 0M7 6m-2 0a2 2 0 1 0 4 0a2 2 0 1 0 -4 0M17 6m-2 0a2 2 0 1 0 4 0a2 2 0 1 0 -4 0M7 8v8M9 18h6a2 2 0 0 0 2 -2v-5M14 14l3 -3l3 3"/><text class="f-titulo" x="110" y="34">Repositorio</text><text class="f-sub" x="110" y="49">de configuración</text><g class="f-chip"><rect x="84" y="64" width="80" height="24" rx="12"/><text x="124" y="80.5" text-anchor="middle">base</text></g><g class="f-chip"><rect x="176" y="64" width="80" height="24" rx="12"/><text x="216" y="80.5" text-anchor="middle">laravel</text></g><g class="f-chip"><rect x="84" y="98" width="80" height="24" rx="12"/><text x="124" y="114.5" text-anchor="middle">react</text></g><g class="f-chip"><rect x="176" y="98" width="80" height="24" rx="12"/><text x="216" y="114.5" text-anchor="middle">django</text></g><circle class="f-insignia" cx="160" cy="67" r="5"/><rect class="f-caja" x="8" y="290" width="104" height="126" rx="12"/><path class="f-icono" transform="translate(20 302) scale(0.7)" d="M5 4h4l3 3h7a2 2 0 0 1 2 2v8a2 2 0 0 1 -2 2h-14a2 2 0 0 1 -2 -2v-11a2 2 0 0 1 2 -2"/><text class="f-titulo" x="42" y="315">tienda</text><text class="f-sub" x="20" y="336">Laravel</text><rect class="f-hueco" x="18" y="350" width="84" height="24" rx="12"/><rect class="f-hueco" x="18" y="382" width="84" height="24" rx="12"/><g class="f-chip f-llega"><rect x="18" y="350" width="84" height="24" rx="12"/><text x="60" y="366.5" text-anchor="middle">base</text></g><g class="f-chip f-llega"><rect x="18" y="382" width="84" height="24" rx="12"/><text x="60" y="398.5" text-anchor="middle">laravel</text></g><rect class="f-editado" x="16" y="348" width="88" height="28" rx="14"/><path class="f-lapiz" transform="translate(94 338) scale(0.7)" d="M4 20h4l10.5 -10.5a2.828 2.828 0 1 0 -4 -4l-10.5 10.5v4M13.5 6.5l4 4"/><rect class="f-caja" x="118" y="290" width="104" height="126" rx="12"/><path class="f-icono" transform="translate(130 302) scale(0.7)" d="M5 4h4l3 3h7a2 2 0 0 1 2 2v8a2 2 0 0 1 -2 2h-14a2 2 0 0 1 -2 -2v-11a2 2 0 0 1 2 -2"/><text class="f-titulo" x="152" y="315">panel</text><text class="f-sub" x="130" y="336">React</text><rect class="f-hueco" x="128" y="350" width="84" height="24" rx="12"/><rect class="f-hueco" x="128" y="382" width="84" height="24" rx="12"/><g class="f-chip f-llega"><rect x="128" y="350" width="84" height="24" rx="12"/><text x="170" y="366.5" text-anchor="middle">base</text></g><g class="f-chip f-llega"><rect x="128" y="382" width="84" height="24" rx="12"/><text x="170" y="398.5" text-anchor="middle">react</text></g><rect class="f-propaga" x="126" y="348" width="88" height="28" rx="14"/><rect class="f-caja" x="228" y="290" width="104" height="126" rx="12"/><path class="f-icono" transform="translate(240 302) scale(0.7)" d="M5 4h4l3 3h7a2 2 0 0 1 2 2v8a2 2 0 0 1 -2 2h-14a2 2 0 0 1 -2 -2v-11a2 2 0 0 1 2 -2"/><text class="f-titulo" x="262" y="315">api</text><text class="f-sub" x="240" y="336">Django</text><rect class="f-hueco" x="238" y="350" width="84" height="24" rx="12"/><rect class="f-hueco" x="238" y="382" width="84" height="24" rx="12"/><g class="f-chip f-llega"><rect x="238" y="350" width="84" height="24" rx="12"/><text x="280" y="366.5" text-anchor="middle">base</text></g><g class="f-chip f-llega"><rect x="238" y="382" width="84" height="24" rx="12"/><text x="280" y="398.5" text-anchor="middle">django</text></g><rect class="f-propaga" x="236" y="348" width="88" height="28" rx="14"/><circle class="f-punto f-ida" cx="170.0" cy="158" r="5" style="--x:-110.0px;--y:132px"/><circle class="f-punto f-ida" cx="170.0" cy="158" r="5" style="--x:0.0px;--y:132px"/><circle class="f-punto f-ida" cx="170.0" cy="158" r="5" style="--x:110.0px;--y:132px"/><circle class="f-punto f-vuelta" cx="60.0" cy="290" r="5" style="--x:110.0px;--y:-132px"/><circle class="f-punto f-reparte" cx="170.0" cy="158" r="5" style="--x:0.0px;--y:132px"/><circle class="f-punto f-reparte" cx="170.0" cy="158" r="5" style="--x:110.0px;--y:132px"/><circle class="f-dot-apply" cx="13" cy="450" r="4"/><text class="f-sub" x="22" y="454">devkit apply</text><circle class="f-dot-save" cx="113" cy="450" r="4"/><text class="f-sub" x="122" y="454">devkit save</text></svg></figure>
</div>

## Por qué usarlo

<p class="dk-grupo">Para usted</p>

<div class="dk-ventajas" markdown>
<div class="dk-ventaja" markdown>
:material-source-repository-multiple:{ .dk-ventaja__icono }

### Una fuente, cada proyecto lo suyo

Cada proyecto recibe las reglas comunes y las de su stack, nada más. La carga fija en cada sesión ronda los 8k tokens.
</div>
<div class="dk-ventaja" markdown>
:material-sync:{ .dk-ventaja__icono }

### Las mejoras no se pierden

Lo que mejora en un proyecto vuelve al repositorio con `save` y llega a los demás.
</div>
<div class="dk-ventaja" markdown>
:material-bell-alert-outline:{ .dk-ventaja__icono }

### Claude avisa si algo se desfasó

Al abrir sesión, un hook avisa si el proyecto difiere de su configuración.
</div>
</div>

<p class="dk-grupo">Para su equipo</p>

<div class="dk-ventajas" markdown>
<div class="dk-ventaja" markdown>
:material-account-group:{ .dk-ventaja__icono }

### El equipo, con las mismas reglas del proyecto

Quien se suma clona el repositorio de configuración y recibe lo mismo con `join` y `apply`.
</div>
<div class="dk-ventaja" markdown>
:material-source-commit:{ .dk-ventaja__icono }

### Commits que cumplen la norma

El hook `commit-msg` que instala `apply` rechaza el mensaje fuera de norma, sea humano o agente.
</div>
<div class="dk-ventaja" markdown>
:material-check-decagram-outline:{ .dk-ventaja__icono }

### Reglas que se prueban

`check` valida reglas, skills y hooks y mide su costo; `test` comprueba con el modelo que se cumplen.
</div>
</div>

<p class="dk-grupo">Para sus clientes y su código</p>

<div class="dk-ventajas" markdown>
<div class="dk-ventaja dk-ventaja--destacada" markdown>
:material-incognito:{ .dk-ventaja__icono }

### El repositorio, sin rastro de IA

En modo privado, `CLAUDE.md` y `.claude/` no entran al git del proyecto; devkit los trae a cada integrante.
</div>
<div class="dk-ventaja" markdown>
:material-source-branch:{ .dk-ventaja__icono }

### Privado o compartido, por proyecto

En modo compartido las reglas se versionan con el proyecto y quien lo clona las tiene.
</div>
<div class="dk-ventaja" markdown>
:material-domain:{ .dk-ventaja__icono }

### Cada cliente, aislado

Cada organización tiene su repositorio, y cada proyecto recibe en su carpeta solo lo de la suya.
</div>
</div>

<p class="dk-nota">Y además, Codex, Cursor y Copilot reciben las reglas en <code>AGENTS.md</code>, y la misma base llega a Windows y a WSL.</p>

## Cómo funciona

<div class="dk-pasos" markdown>
<div class="dk-paso" markdown>
<img class="dk-icono" alt="" src="iconos/organizaciones.svg#only-light"><img class="dk-icono" alt="" src="iconos/organizaciones-dark.svg#only-dark">

### Sus reglas en git

Un repositorio de configuración guarda reglas, skills y hooks.
</div>
<div class="dk-paso" markdown>
<img class="dk-icono" alt="" src="iconos/destinos.svg#only-light"><img class="dk-icono" alt="" src="iconos/destinos-dark.svg#only-dark">

### `devkit apply` las copia

Cada proyecto recibe la versión del repositorio.
</div>
<div class="dk-paso" markdown>
<img class="dk-icono" alt="" src="iconos/agentes.svg#only-light"><img class="dk-icono" alt="" src="iconos/agentes-dark.svg#only-dark">

### El agente las lee

Claude Code y los agentes que leen `AGENTS.md`.
</div>
</div>

<p class="dk-nota"><a href="tutoriales/primeros-pasos/">Probarlo en una carpeta aparte</a></p>

## Qué trae el pack `estandar`

<ul class="dk-chips" aria-label="Stacks de la biblioteca">
<li>Laravel</li>
<li>Inertia</li>
<li>Blade</li>
<li>Django</li>
<li>DRF</li>
<li>ASP.NET Core</li>
<li>Vue</li>
<li>React</li>
<li>Angular</li>
<li>Astro</li>
<li>Tailwind</li>
<li>TypeScript</li>
<li>Bruno</li>
<li>Paquete npm</li>
<li>Paquete Composer</li>
<li>Paquete PyPI</li>
</ul>

<p class="dk-nota">Pruebas para Laravel, Python, React, Angular, .NET y el
navegador. La base rige en todos sus proyectos con reglas de conducta,
nombres, comentarios, commits, seguridad, pruebas y documentación, y hooks
que las vigilan.</p>

<p class="dk-nota"><a href="referencia/contenido-del-pack/">Contenido del pack</a></p>

## Pruébelo sin riesgo

<div class="dk-riesgo" markdown>

:material-test-tube:{ .dk-riesgo__icono } <span>Se prueba en una carpeta aparte, sin tocar su `~/.claude`.</span>

:material-clipboard-check-outline:{ .dk-riesgo__icono } <span>`apply` muestra el plan, pide confirmación y respalda lo que borra o cambia.</span>

:material-file-document-outline:{ .dk-riesgo__icono } <span>Todo son archivos de texto en su repositorio de git.</span>

:material-shield-check-outline:{ .dk-riesgo__icono } <span>Sin servicio externo ni telemetría, con licencia Apache 2.0.</span>

</div>

## Resultados medidos

<div class="dk-cifras" markdown>
<div>
<strong class="dk-cifra">98 % <small class="dk-cifra__frente">frente a 5 %</small></strong>
<span class="dk-cifra__que">de las respuestas del agente siguen la convención cuando la regla está cargada; sin la regla, 5 %</span>
<span class="dk-dueno">Pack · 600 sesiones con Claude Haiku</span>
</div>
<div>
<strong class="dk-cifra">24 proyectos</strong>
<span class="dk-cifra__que">de 3 organizaciones reciben sus reglas, cada una de su repositorio de configuración; cada regla se edita una vez para los proyectos que la usan</span>
<span class="dk-dueno">Motor · 172 copias de 41 reglas</span>
</div>
</div>

<p class="dk-nota"><a href="explicacion/resultados/">Método y límites</a></p>

## Comparado con lo que ya usa

<div class="dk-tabla dk-comparacion" markdown>

| Lo que usted necesita | A mano | Submódulo o enlace | Plugin de Claude Code | devkit |
| --- | --- | --- | --- | --- |
| <span class="dk-necesidad">Solo las reglas de su stack<span class="dk-ejemplo">Un proyecto Laravel no carga las de React</span></span> | <span class="dk-celda dk-si">:material-check:<span class="dk-oculto">Sí</span> archivo a archivo</span> | <span class="dk-celda dk-no">:material-close:<span class="dk-oculto">No</span> llega todo</span> | <span class="dk-celda dk-no">:material-close:<span class="dk-oculto">No</span> no lleva reglas</span> | <span class="dk-celda dk-si">:material-check:<span class="dk-oculto">Sí</span></span> |
| <span class="dk-necesidad">Que Claude Code las lea<span class="dk-ejemplo">Una regla enlazada desde otra carpeta no se carga</span></span> | <span class="dk-celda dk-si">:material-check:<span class="dk-oculto">Sí</span></span> | <span class="dk-celda dk-no">:material-close:<span class="dk-oculto">No</span> si enlaza fuera</span> | <span class="dk-celda dk-no">:material-close:<span class="dk-oculto">No</span> solo skills</span> | <span class="dk-celda dk-si">:material-check:<span class="dk-oculto">Sí</span></span> |
| <span class="dk-necesidad">Saber qué copia quedó vieja<span class="dk-ejemplo">Qué proyecto difiere del repositorio</span></span> | <span class="dk-celda dk-no">:material-close:<span class="dk-oculto">No</span></span> | <span class="dk-celda dk-si">:material-check:<span class="dk-oculto">Sí</span> con git</span> | <span class="dk-celda dk-no">:material-close:<span class="dk-oculto">No</span></span> | <span class="dk-celda dk-si">:material-check:<span class="dk-oculto">Sí</span> `status`</span> |
| <span class="dk-necesidad">Pasar una mejora a los demás<span class="dk-ejemplo">Lo que corrige en un proyecto llega al resto</span></span> | <span class="dk-celda dk-no">:material-close:<span class="dk-oculto">No</span> copiar a mano</span> | <span class="dk-celda dk-si">:material-check:<span class="dk-oculto">Sí</span> con commit</span> | <span class="dk-celda dk-no">:material-close:<span class="dk-oculto">No</span> otro repositorio</span> | <span class="dk-celda dk-si">:material-check:<span class="dk-oculto">Sí</span> `save`</span> |

</div>

## Por dónde empezar

<div class="dk-puertas" markdown>
<div class="dk-puerta" markdown>
:material-account:{ .dk-puerta__icono }

[Para usted, a mano](guias/empezar-en-su-maquina.md)

Adóptelo en su máquina, con vista previa y respaldo de cada cambio.
</div>
<div class="dk-puerta" markdown>
:material-account-group:{ .dk-puerta__icono }

[Para su equipo](guias/adoptar-devkit.md)

Las reglas cambian por PR y se revisan.
</div>
<div class="dk-puerta" markdown>
:material-account-plus:{ .dk-puerta__icono }

[Sumarse a un equipo](guias/sumarse-a-un-equipo.md)

Clone, instale y aplique en cuatro comandos.
</div>
</div>

## Preguntas frecuentes

??? faq "¿Pisa mis archivos?"

    Solo los que nombra el plan, tras su confirmación y con respaldo. El
    detalle está en
    [Antes de adoptarlo](explicacion/antes-de-adoptar.md#qué-cambia-en-mi-máquina).

??? faq "¿Funciona en Windows, macOS, Linux y WSL?"

    Sí. La integración continua lo prueba en Linux, Windows y macOS, y desde
    Windows la clave `espejos` copia la base también a la carpeta de WSL.

??? faq "¿Necesito Python?"

    El motor corre con Python 3.11 o superior y no tiene dependencias. Si no
    lo tiene, `uv tool install` lo descarga.

??? faq "¿Sirve con Cursor, Copilot o Codex?"

    Sí, con el adaptador `agents-md`, que escribe `AGENTS.md` y `.agents/`.
    Lo que recibe cada agente está en
    [Usar AGENTS.md](guias/usar-agents-md.md#qué-recibe-cada-agente).

??? faq "¿Cuándo no me conviene?"

    Con un solo proyecto y solo Claude Code bastan las reglas de
    `.claude/rules/`. Los demás casos están en
    [Antes de adoptarlo](explicacion/antes-de-adoptar.md#cuándo-no-le-conviene).
