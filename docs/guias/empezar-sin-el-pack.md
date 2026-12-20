# Empezar sin el pack

Para quien ya tiene sus reglas y no quiere el pack `estandar`. Al
terminar, tendrá un repositorio de prueba que aplica una regla a un
proyecto y guarda una edición de vuelta.

Requiere el motor instalado con `uv tool install abitechdev-devkit`, sin
pack, y git. Los comandos son de Bash, que sirve en Linux, macOS y WSL. En
Windows, córralos en Git Bash.

1. [Preparar la carpeta de prueba](#preparar-la-carpeta-de-prueba)
2. [Escribir una regla de la base](#escribir-una-regla-de-la-base)
3. [Escribir una regla de la biblioteca](#escribir-una-regla-de-la-biblioteca)
4. [Declarar qué recibe cada destino](#declarar-qué-recibe-cada-destino)
5. [Anotar las rutas de esta máquina](#anotar-las-rutas-de-esta-máquina)
6. [Ver qué falta](#ver-qué-falta)
7. [Aplicar](#aplicar)
8. [Editar en el proyecto y guardar](#editar-en-el-proyecto-y-guardar)

<div class="dk-etapa" markdown>

## Preparar la carpeta de prueba

Al terminar este paso, tendrá las carpetas del repositorio, del proyecto y
de una carpeta global de prueba.

```bash
mkdir -p ~/prueba-devkit && cd ~/prueba-devkit
mkdir -p devkit-config/global/rules/core devkit-config/library/tech/backend mi-app claude-global
git init -q devkit-config
export XDG_CONFIG_HOME=~/prueba-devkit/xdg
```

??? detalle "Para qué sirve XDG_CONFIG_HOME"

    devkit guarda las rutas de la máquina en `machine.toml`, dentro de
    `XDG_CONFIG_HOME`. La variable aparta el de prueba del real, que queda
    en `~/.config/devkit/`.

</div>

<div class="dk-etapa" markdown>

## Escribir una regla de la base

Al terminar este paso, tendrá una regla que vale en todo proyecto.

```bash
cat > devkit-config/global/rules/core/estilo.md <<'EOF'
# Estilo

- Respuestas breves, en viñetas.
EOF
```

</div>

<div class="dk-etapa" markdown>

## Escribir una regla de la biblioteca

Al terminar este paso, tendrá una regla que un proyecto elige y que carga
al tocar un archivo `.py`.

```bash
cat > devkit-config/library/tech/backend/python.md <<'EOF'
---
paths:
  - "**/*.py"
---

# Python

- Tipado en toda función pública.
EOF
```

Cada regla de `library/tech/` va dentro de una familia, como `backend/`. El
proyecto la recibe sin ella, en `.claude/rules/tech/`.

</div>

<div class="dk-etapa" markdown>

## Declarar qué recibe cada destino

Al terminar este paso, `devkit.toml` dirá qué recibe `~/.claude` y qué
recibe el proyecto.

```bash
cat > devkit-config/devkit.toml <<'EOF'
[global]
destino = "~/.claude"
rutas = ["rules/core"]

[proyectos.mi-app]
modo = "privado"
mas = ["python"]
EOF
```

</div>

<div class="dk-etapa" markdown>

## Anotar las rutas de esta máquina

Al terminar este paso, devkit sabrá dónde están el repositorio, la carpeta
global de prueba y el proyecto.

`devkit.toml` no lleva rutas de una máquina. Van en `machine.toml`, que
aquí desvía la base global a `claude-global/`.

```bash
mkdir -p xdg/devkit
cat > xdg/devkit/machine.toml <<'EOF'
central = "~/prueba-devkit/devkit-config"

[destinos]
global = "~/prueba-devkit/claude-global"
mi-app = "~/prueba-devkit/mi-app"
EOF
git -C mi-app init -q
devkit doctor
```

Debería ver `ok` al final de las líneas `máquina`, `config` y `carga`.

</div>

<div class="dk-etapa" markdown>

## Ver qué falta

Al terminar este paso, sabrá qué copiaría devkit, sin que nada se haya
escrito.

```bash
devkit status
```

Debería ver:

```text
global: 1 diferencia
  solo en el repositorio: rules/core/estilo.md
mi-app (privado): 1 diferencia
  solo en la biblioteca: rules/tech/python.md
```

??? detalle "Lo que diría devkit plan"

    `plan` dice qué escribiría `apply`, sin escribir nada.

    ```text
    global: 1 cambio
      crear: rules/core/estilo.md
    mi-app: 4 cambios
      crear: ~/prueba-devkit/devkit-config/devkit.lock
      crear: .claude/rules/tech/python.md
      cambiar: .git/info/exclude
      crear: CLAUDE.local.md
    ```

</div>

<div class="dk-etapa" markdown>

## Aplicar

Al terminar este paso, la carpeta global de prueba tendrá la base y el
proyecto su regla.

```bash
devkit apply --si
```

Debería ver, tras repetir el plan:

```text
global: 1 archivo aplicado
mi-app: 0 archivos aplicados; biblioteca copiada (1 cambio); CLAUDE.local.md actualizado; excluido de git: /CLAUDE.md, /CLAUDE.local.md, /.claude/
```

«0 archivos aplicados» cuenta los archivos propios del proyecto, como su
`CLAUDE.md`, que aún no tiene. La regla elegida llega como «biblioteca
copiada».

??? detalle "Qué quedó escrito"

    - `claude-global/rules/core/estilo.md` es la base. Claude Code la carga
      en todo proyecto desde `~/.claude`, así que el proyecto privado no la
      copia.
    - `mi-app/.claude/rules/tech/python.md` es la regla elegida. Queda
      fuera de git por `.git/info/exclude`, porque el proyecto es privado.
    - `devkit-config/devkit.lock` guarda la huella de la regla adoptada.
    - Sin `verificador_de_commits` en `[global]`, `apply` no instala el hook
      `commit-msg` de git.

</div>

<div class="dk-etapa" markdown>

## Editar en el proyecto y guardar

Al terminar este paso, su edición estará en el repositorio de
configuración, lista para un commit.

Se edita donde se trabaja, en el proyecto.

```bash
printf '# Mi app\n\nAplicación de ejemplo en Python.\n' > mi-app/CLAUDE.md
echo "- Pruebas con pytest." >> mi-app/.claude/rules/tech/python.md
devkit status mi-app
devkit save mi-app
```

Debería ver la diferencia, la pregunta de `save` y el resultado:

```text
mi-app (privado): 2 diferencias
  solo en el destino: CLAUDE.md
  editada en el proyecto: rules/tech/python.md
mi-app: 2 cambios en ~/prueba-devkit/devkit-config
  cambiar: library/tech/backend/python.md
  crear: projects/mi-app/CLAUDE.md
¿Guardar estos cambios? [s/N] s
mi-app: 1 archivo guardado; biblioteca: 1 archivo guardado
```

`save` copia los dos archivos al repositorio de configuración. Otro
proyecto que elija `python` recibe la regla nueva en su próximo `apply`.

</div>

## Borrar la prueba

```bash
cd ~ && rm -rf ~/prueba-devkit && unset XDG_CONFIG_HOME
```

`devkit init`, con el motor instalado sin pack, crea un repositorio real
con `paquetes = []` y una regla de ejemplo.

## Siguiente paso

- [devkit.toml](../referencia/devkit-toml.md), con cada clave.
- [Crear un pack](crear-un-pack.md), para compartir sus reglas.
