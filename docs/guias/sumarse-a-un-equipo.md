# Sumarse a un equipo

Para quien llega a un equipo que ya guarda sus reglas con devkit. Al
terminar, su máquina tiene la versión del equipo y cada proyecto sus
reglas.

--8<-- "requisitos.md"
Pide además acceso al repositorio de configuración del equipo.

1. [Clonar el repositorio del equipo](#clonar-el-repositorio-del-equipo)
2. [Instalar la versión del equipo](#instalar-la-versión-del-equipo)
3. [Anotar el repositorio en su máquina](#anotar-el-repositorio-en-su-máquina)
4. [Copiar las reglas comunes](#copiar-las-reglas-comunes)
5. [Anotar cada proyecto](#anotar-cada-proyecto)
6. [Dar de alta un proyecto nuevo](#dar-de-alta-un-proyecto-nuevo)

<div class="dk-etapa" markdown>

## Clonar el repositorio del equipo

Al terminar este paso, tendrá en su disco el repositorio de configuración
del equipo.

Cambie la URL y `acme` por los de su equipo. `~/dev` es un ejemplo de
carpeta; use la de sus repositorios. En esta guía, una línea resaltada
lleva valores que debe cambiar por los suyos.

```bash hl_lines="2"
mkdir -p ~/dev && cd ~/dev
git clone git@github.com:acme/acme-devkit-config.git
```

Debería ver:

```text
Cloning into 'acme-devkit-config'...
```

</div>

<div class="dk-etapa" markdown>

## Instalar la versión del equipo

Al terminar este paso, tendrá devkit y el pack en la versión que fija el
equipo.

```bash
uv tool install abitechdev-devkit --with-requirements ~/dev/acme-devkit-config/requirements.txt
devkit --version
```

Debería ver la versión que fija `requirements.txt`, por ejemplo:

```text
devkit 0.10.6
```

Si la terminal no encuentra `devkit`, corra `uv tool update-shell` y abra
una terminal nueva.

</div>

<div class="dk-etapa" markdown>

## Anotar el repositorio en su máquina

Al terminar este paso, devkit sabrá dónde está el repositorio del equipo.

```bash
devkit join ~/dev/acme-devkit-config
```

Debería ver:

```text
join: esta máquina usa ~/dev/acme-devkit-config (en ~/.config/devkit/machine.toml).
Proyectos sin carpeta en esta máquina: mi-app.
```

`join` escribe la ruta en `~/.config/devkit/machine.toml` y lista los
proyectos del equipo que esta máquina aún no conoce.

</div>

<div class="dk-etapa" markdown>

## Copiar las reglas comunes

Al terminar este paso, `~/.claude` tendrá las reglas comunes del equipo.

```bash
devkit apply global
```

Debería ver el plan, una pregunta y, tras responder `s`:

```text
global: 33 archivos aplicados; ajustes actualizados
```

Si ya usa Claude Code, revise antes el plan. Sus reglas propias van donde
dice [Guardar sus preferencias](mis-preferencias.md).

</div>

<div class="dk-etapa" markdown>

## Anotar cada proyecto

Al terminar este paso, cada proyecto que tenga clonado tendrá las reglas
del equipo.

Repita en la carpeta de cada proyecto de la lista de `join`. Cambie
`mi-app` por el nombre de cada uno.

```bash hl_lines="1 3"
cd ~/dev/mi-app
devkit add
devkit apply mi-app
```

Debería ver:

```text
add: mi-app ya está declarado en ~/dev/acme-devkit-config/devkit.toml; su carpeta queda anotada en ~/.config/devkit/machine.toml.
```

- Si la carpeta se llama distinto que el proyecto, use
  `devkit add --nombre mi-app`.
- Si el proyecto ya tiene `CLAUDE.md` o `.claude/` propios, `apply`
  respalda cada archivo antes de cambiarlo.

</div>

<div class="dk-etapa" markdown>

## Dar de alta un proyecto nuevo

Al terminar este paso, un proyecto que el equipo aún no tenía quedará
declarado.

`devkit detect` propone las reglas de su stack. `devkit add` lo declara y
anota su carpeta. En un equipo, el proyecto suele ir en modo compartido.

```bash
cd ~/dev/otro-proyecto
devkit detect
devkit add --modo compartido
```

Debería ver lo que detecta, por ejemplo en un proyecto Python:

```text
otro-proyecto: detecta python.
```

En Claude Code, al abrir sesión en un repositorio sin configuración, el
hook de inicio sugiere pedir «agrega este proyecto a devkit». La skill
`adding-projects` conduce el alta.

El alta cambia `devkit.toml` en su copia del repositorio de configuración.
Aplique las reglas y propóngala al equipo en un PR:

```bash
devkit apply otro-proyecto
devkit save otro-proyecto --pr
```

Debería ver, tras el plan de `apply`:

```text
otro-proyecto: 2 archivos guardados
otro-proyecto: 4 archivos en la rama devkit/guardar-otro-proyecto-20261219-202607; abra el PR en el remoto
acme-devkit-config queda sin esos cambios hasta el git pull que trae el PR fusionado.
```

Cuando el equipo fusione el PR, corra `git pull` en el repositorio de
configuración.
[Declarar los proyectos del equipo](adoptar-devkit.md#declarar-los-proyectos-del-equipo)
explica qué lleva la rama.

</div>

## Varias organizaciones

Si además trabaja para otra organización, siga
[Varias organizaciones](varias-organizaciones.md).

## Problemas frecuentes

| Síntoma | Causa y solución |
| --- | --- |
| `apply mi-app` dice «no tiene destino en esta máquina» | falta anotar su carpeta; corra `devkit add` en ella |
| `doctor` avisa que los hooks no correrán | falta Python en el PATH o, en Windows, responde el alias de Microsoft Store; instale Python 3.11 o mayor y vuelva a abrir la terminal |
| `doctor` avisa que los hooks de un proyecto compartido no correrán | la máquina tiene `python3` y no `python`, como Ubuntu sin `python-is-python3`. Los hooks de la máquina usan `python3`, pero el `settings.json` de un compartido lo usa todo el equipo y llama a `python`; en Debian o Ubuntu, `sudo apt install python-is-python3` |

## Siguiente paso

- [Trabajar a diario](trabajar-a-diario.md), con `status`, `apply` y
  `save`.
- [Guardar sus preferencias](mis-preferencias.md), para que lo suyo no se
  pierda.
