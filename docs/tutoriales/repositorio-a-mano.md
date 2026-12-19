# Repositorio de configuración a mano

Un repositorio de configuración de prueba en diez minutos, en una carpeta aparte
que no toca `~/.claude`. Lleva una regla global y una de biblioteca, un
proyecto que recibe solo la suya y una edición que vuelve del proyecto al
repositorio.

!!! note "Requisitos"

    `devkit` instalado ([Inicio](../index.md#instalación)) y git.

## 1. Una carpeta de prueba

```bash
mkdir -p ~/prueba-devkit && cd ~/prueba-devkit
mkdir -p devkit-config/global/rules/core devkit-config/library/tech/backend mi-app claude-global
```

`XDG_CONFIG_HOME` aparta el `machine.toml` de prueba del real:

=== "Bash"

    ```bash
    export XDG_CONFIG_HOME=~/prueba-devkit/xdg
    ```

=== "PowerShell"

    ```powershell
    $env:XDG_CONFIG_HOME = "$HOME/prueba-devkit/xdg"
    ```

## 2. El repositorio de configuración

Una regla de la base, que vale en todo proyecto:

```bash
cat > devkit-config/global/rules/core/estilo.md <<'EOF'
# Estilo

- Respuestas breves, en viñetas.
EOF
```

Una regla de la biblioteca, que un proyecto elige y que carga al tocar un
archivo `.py`:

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

!!! tip "Familias"

    Cada regla de `library/tech/` va dentro de una familia, como
    `backend/`. El proyecto la recibe plana, en `.claude/rules/tech/`.

Lo que lleva cada destino:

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

## 3. Las rutas de esta máquina

`devkit.toml` no lleva rutas de una máquina. Van en `machine.toml`, que
aquí desvía la base global a `claude-global/`:

```bash
mkdir -p xdg/devkit
cat > xdg/devkit/machine.toml <<EOF
central = "$HOME/prueba-devkit/devkit-config"

[destinos]
global = "$HOME/prueba-devkit/claude-global"
mi-app = "$HOME/prueba-devkit/mi-app"
EOF
git -C mi-app init -q
devkit doctor
```

`doctor` termina con `ok` en las líneas `máquina`, `config` y `carga`.

## 4. Ver qué falta

```bash
devkit status
```

```text title="Salida"
global: 1 diferencias
  solo en el repositorio: rules/core/estilo.md
mi-app (privado): 1 diferencias
  solo en la biblioteca: rules/tech/python.md
```

`plan` dice qué escribiría `apply`, sin escribir nada:

```bash
devkit plan
```

```text title="Salida"
global: 1 cambios
  crear: rules/core/estilo.md
mi-app: 4 cambios
  crear: <repositorio>/devkit.lock
  crear: .claude/rules/tech/python.md
  cambiar: .git/info/exclude
  crear: CLAUDE.local.md
```

## 5. Aplicar

```bash
devkit apply --si
```

Repite el plan y termina con:

```text title="Salida"
global: 1 archivos aplicados
mi-app: 0 archivos aplicados; biblioteca copiada (1 cambios); CLAUDE.local.md actualizado; excluido de git: /CLAUDE.md, /CLAUDE.local.md, /.claude/
```

!!! info "Qué quedó escrito"

    - `claude-global/rules/core/estilo.md` es la base. Claude Code la carga
      en todo proyecto desde `~/.claude`, así que el proyecto privado no la
      copia.
    - `mi-app/.claude/rules/tech/python.md` es la regla elegida, fuera de
      git por `.git/info/exclude` porque el proyecto es privado.
    - `devkit-config/devkit.lock` guarda la huella de la regla adoptada.

    Sin `verificador_de_commits` en `[global]`, `apply` no instala el hook
    `commit-msg` de git.

`devkit status` ya no muestra diferencias.

## 6. Editar en el proyecto y guardar

Se edita donde se trabaja, en el proyecto:

```bash
printf '# Mi app\n\nAplicación de ejemplo en Python.\n' > mi-app/CLAUDE.md
echo "- Pruebas con pytest." >> mi-app/.claude/rules/tech/python.md
devkit status mi-app
```

```text title="Salida"
mi-app (privado): 2 diferencias
  solo en el destino: CLAUDE.md
  editada en el proyecto: rules/tech/python.md
```

`save` lo guarda en el repositorio de configuración: el `CLAUDE.md` en
`projects/mi-app/` y la regla, en la biblioteca. Antes de escribir
muestra cada archivo y pregunta.

```bash
devkit save mi-app
```

```text title="Salida"
mi-app: 2 cambios en <repositorio>
  cambiar: library/tech/backend/python.md
  crear: projects/mi-app/CLAUDE.md
¿Guardar estos cambios? [s/N] s
mi-app: 1 archivos guardados; biblioteca: 1 archivos guardados
```

Los dos quedan en `devkit-config/`, en `projects/mi-app/CLAUDE.md` y
`library/tech/backend/python.md`, listos para un commit. Otro proyecto que
elija `python` recibe la regla nueva en su próximo `apply`.

## Qué sigue

<div class="grid cards dk-tres" markdown>

-   :material-file-cog-outline:{ .lg } __Cada clave__

    [:octicons-arrow-right-24: Referencia de devkit.toml](../referencia/devkit-toml.md)

-   :material-lock-outline:{ .lg } __Privado o compartido__

    [:octicons-arrow-right-24: Modos de un proyecto](../explicacion/modos.md)

-   :material-broom:{ .lg } __Borrar la prueba__

    `rm -rf ~/prueba-devkit` y `unset XDG_CONFIG_HOME`.

</div>
