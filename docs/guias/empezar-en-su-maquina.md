# Para usted, a mano

Para quien trabaja solo y quiere usar devkit en su máquina real. Al
terminar, sus reglas comunes estarán en `~/.claude` y su proyecto tendrá las
de su stack, con respaldo de todo lo que cambie.

1. [Instalar devkit](#instalar-devkit)
2. [Crear su repositorio de configuración](#crear-su-repositorio-de-configuración)
3. [Revisar qué cambiaría en ~/.claude](#revisar-qué-cambiaría-en-claude)
4. [Copiar las reglas comunes](#copiar-las-reglas-comunes)
5. [Sumar su proyecto](#sumar-su-proyecto)
6. [Guardar la configuración en git](#guardar-la-configuración-en-git)

<div class="dk-etapa" markdown>

## Instalar devkit

Al terminar este paso, tendrá el comando `devkit` y el pack `estandar`.

--8<-- "requisitos.md"

```bash
--8<-- "instalar.txt"
devkit --version
```

Debería ver:

```text
devkit 0.12.1
```

Si la terminal no encuentra `devkit`, corra `uv tool update-shell` y abra
una terminal nueva.

</div>

<div class="dk-etapa" markdown>

## Crear su repositorio de configuración

Al terminar este paso, tendrá su repositorio de configuración, un
repositorio de git con sus reglas y la lista de sus proyectos.

Cambie `acme` por su nombre o el de su empresa. `~/dev` es un ejemplo de
carpeta; use la de sus repositorios. En esta guía, una línea resaltada
lleva valores que debe cambiar por los suyos.

```bash hl_lines="1"
devkit init ~/dev/acme-devkit-config
```

Debería ver, con sus rutas:

```text
init: ~/dev/acme-devkit-config lleva devkit.toml, la plantilla de proyecto, la CI, CODEOWNERS y el README.
Packs declarados en paquetes: estandar.
Faltan la licencia, quien aprueba en .github/CODEOWNERS, el primer commit y el remoto en GitHub.
join: esta máquina usa ~/dev/acme-devkit-config (en ~/.config/devkit/machine.toml).
Luego traiga la configuración con `devkit apply global` y `devkit apply <proyecto>`.
```

El commit llega en el último paso. La licencia, `CODEOWNERS` y el remoto
solo hacen falta para compartirlo, según [Para su equipo](adoptar-devkit.md).

</div>

<div class="dk-etapa" markdown>

## Revisar qué cambiaría en ~/.claude

Al terminar este paso, sabrá qué archivos de `~/.claude` crea, cambia o
borra devkit, sin que nada se haya escrito.

```bash
devkit plan global
```

Con un `~/.claude` que ya tiene reglas suyas, el plan se ve así:

```text
global: 35 cambios
  crear: hooks/check_comments.py
  ...
  cambiar: rules/core/03-git-commits.md
  ...
  borrar: rules/core/99-vieja.md
  ...
  cambiar: settings.json (permissions, hooks)
  ATENCIÓN: se borra 1 archivo; apply lo respalda antes en ~/.config/devkit/respaldos.
```

- `crear:` es un archivo nuevo del pack.
- `cambiar:` y `borrar:` tocan un archivo que ya existe en las carpetas que
  administra devkit, como `rules/core/`.
- En `settings.json` solo cambian las claves entre paréntesis. Las demás,
  como `model`, se conservan.

Su `~/.claude/CLAUDE.md` y las reglas fuera de esas carpetas, como
`~/.claude/rules/mi-estilo.md`, no aparecen y no se tocan. Para conservar
una regla suya que el plan borra, siga antes
[Guardar sus preferencias](mis-preferencias.md).

</div>

<div class="dk-etapa" markdown>

## Copiar las reglas comunes

Al terminar este paso, `~/.claude` tiene las reglas, skills y hooks del pack.

!!! warning "Rige en todos sus proyectos"

    Desde este paso, Claude Code responde en español, exige Conventional
    Commits y revisa los comentarios en todos sus proyectos. También en los
    que no sume a devkit. [Contenido del pack](../referencia/contenido-del-pack.md)
    lista cada regla.

```bash
devkit apply global
```

`apply` muestra el mismo plan y pregunta `¿Aplicar estos cambios? [s/N]`.
Responda `s`.

Debería ver:

```text
global: 34 archivos aplicados; ajustes actualizados
```

El plan contaba `settings.json` entre sus 35 cambios. El resumen lo informa
aparte, como «ajustes actualizados».

Lo que cambia o borra queda antes en
`~/.config/devkit/respaldos/<fecha>/global/`.

</div>

<div class="dk-etapa" markdown>

## Sumar su proyecto

Al terminar este paso, su proyecto figura en el repositorio de
configuración y tiene las reglas de su stack.

Cambie `<ruta de su proyecto>` por la carpeta del proyecto.

```bash
devkit add <ruta de su proyecto>
```

Debería ver, en un proyecto Python llamado `tienda`:

```text
tienda: detecta python.
add: tienda queda en ~/dev/acme-devkit-config/devkit.toml, con extends ["python-cli"].
Su carpeta queda anotada en ~/.config/devkit/machine.toml.
Luego `devkit apply tienda` copia sus reglas y `devkit check tienda` las valida.
```

- El proyecto toma el nombre de su carpeta. Úselo en lugar de `<nombre>`.
- `add` lo declara en modo privado, el valor por defecto. Sus reglas
  quedan fuera del git del proyecto, en `.git/info/exclude`.
- Si ya tiene `CLAUDE.md` o `.claude/`, `add` los guarda primero en su
  repositorio de configuración.

```bash
devkit apply <nombre>
devkit check <nombre>
devkit status <nombre>
```

`apply` muestra el plan y pregunta `¿Aplicar estos cambios? [s/N]`.
Responda `s`. Al final debería ver:

```text
tienda (privado): sin diferencias
```

Un aviso de `check` que dice «ningún patrón coincide» indica una regla sin
archivos donde aplicarse todavía.

</div>

<div class="dk-etapa" markdown>

## Guardar la configuración en git

Al terminar este paso, su configuración tiene su primer commit.

```bash
cd ~/dev/acme-devkit-config
git add -A
git commit -m "chore(config): crear la configuración"
```

Debería ver:

```text
[main (root-commit) b0b5bd2] chore(config): crear la configuración
```

</div>

## Siguiente paso

- [Trabajar a diario](trabajar-a-diario.md), con `status`, `apply` y
  `save`.
- [Para su equipo](adoptar-devkit.md), para subir el repositorio a un
  remoto y sumar a otras personas.
