# Primer repositorio central

Para quien prueba `devkit` por primera vez. Al terminar habrá un
repositorio central con una regla global y una de biblioteca, un proyecto
que recibe solo la suya y una edición hecha en el proyecto que vuelve al
repositorio. Todo ocurre en una carpeta de prueba: no toca `~/.claude`.

Hace falta `devkit` instalado ([Inicio](../README.md#instalación)) y git.

## 1. Una carpeta de prueba

```bash
mkdir -p ~/prueba-devkit && cd ~/prueba-devkit
mkdir -p devkit-config/global/rules/core devkit-config/library/tech/backend mi-app claude-global
export XDG_CONFIG_HOME=~/prueba-devkit/xdg
```

`XDG_CONFIG_HOME` aparta el `machine.toml` de prueba del real. En
PowerShell es `$env:XDG_CONFIG_HOME = "$HOME/prueba-devkit/xdg"`.

## 2. El repositorio central

Una regla de la base, que vale en todo proyecto:

```bash
cat > devkit-config/global/rules/core/estilo.md <<'EOF'
# Estilo

- Respuestas breves, en viñetas.
EOF
```

Una regla de la biblioteca, que un proyecto elige y que carga al tocar un
archivo `.py`. Cada regla de `library/tech/` va dentro de una familia, como
`backend/`; el proyecto la recibe plana, en `.claude/rules/tech/`.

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

`doctor` termina con `ok` en las líneas `máquina` y `central`.

## 4. Ver qué falta

```bash
devkit status
```

```text
global: 1 diferencias
  solo en el repositorio: rules/core/estilo.md
mi-app (privado): 1 diferencias
  solo en la biblioteca: rules/tech/python.md
```

`plan` dice qué escribiría `apply`, sin escribir nada:

```bash
devkit plan
```

```text
global: 1 cambios
  crear: rules/core/estilo.md
mi-app: 4 cambios
  crear: <central>/devkit.lock
  crear: .claude/rules/tech/python.md
  cambiar: .git/info/exclude
  crear: CLAUDE.local.md
```

## 5. Aplicar

```bash
devkit apply --si
```

Repite el plan y termina con:

```text
global: 1 archivos restaurados
mi-app: 0 archivos restaurados; biblioteca copiada (1 cambios); CLAUDE.local.md actualizado; excluido de git: /CLAUDE.md, /CLAUDE.local.md, /.claude/
mi-app: hook commit-msg omitido; ni el central ni un pack traen hooks/check_commit_message.py
```

- `claude-global/rules/core/estilo.md` es la base. Claude Code la carga en
  todo proyecto desde `~/.claude`, así que el proyecto privado no la copia.
- `mi-app/.claude/rules/tech/python.md` es la regla elegida, y
  `.git/info/exclude` la deja fuera de git, porque el proyecto es privado.
- `devkit-config/devkit.lock` guarda la huella de la regla adoptada.
- El hook de commits llega con el pack de abitech; sin él, se omite.

`devkit status` ya no muestra diferencias.

## 6. Editar en el proyecto y guardar

Se edita donde se trabaja, en el proyecto:

```bash
printf '# Mi app\n\nAplicación de ejemplo en Python.\n' > mi-app/CLAUDE.md
echo "- Pruebas con pytest." >> mi-app/.claude/rules/tech/python.md
devkit status mi-app
```

```text
mi-app (privado): 2 diferencias
  solo en el destino: CLAUDE.md
  editada en el proyecto: rules/tech/python.md
```

`pull` lo trae al repositorio central: el `CLAUDE.md` a
`projects/mi-app/` y la regla, a la biblioteca.

```bash
devkit pull mi-app
```

```text
mi-app: 1 archivos guardados; biblioteca: 1 archivos guardados
```

Los dos quedan en `devkit-config/`, en `projects/mi-app/CLAUDE.md` y
`library/tech/backend/python.md`, listos para un commit. Otro proyecto que
elija `python` recibe la regla nueva en su próximo `apply`.

## Qué sigue

- Cada clave de `devkit.toml`, en su [referencia](../referencia/devkit-toml.md).
- La diferencia entre un proyecto privado y uno compartido, en
  [Modos](../explicacion/modos.md).
- Para borrar la prueba, `rm -rf ~/prueba-devkit` y `unset XDG_CONFIG_HOME`.
