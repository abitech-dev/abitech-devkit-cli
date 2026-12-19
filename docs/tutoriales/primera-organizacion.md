# Configuración de una organización

Este tutorial crea con `devkit init`, en quince minutos, el repositorio de
configuración de una organización. Trae las reglas comunes del pack
`estandar`, suma un proyecto que recibe las de su stack y reemplaza una regla
del pack por una propia. Todo ocurre en una carpeta de prueba que no toca
`~/.claude`.

!!! note "Requisitos"

    [uv](https://docs.astral.sh/uv/) y git.

## 1. Instalar el motor y el pack

```bash
uv tool install abitechdev-devkit --with abitechdev-devkit-pack
```

## 2. Una carpeta de prueba

```bash
mkdir -p ~/prueba-org && cd ~/prueba-org
```

`XDG_CONFIG_HOME` aparta el `machine.toml` de prueba del real:

=== "Bash"

    ```bash
    export XDG_CONFIG_HOME=~/prueba-org/xdg
    ```

=== "PowerShell"

    ```powershell
    $env:XDG_CONFIG_HOME = "$HOME/prueba-org/xdg"
    ```

## 3. Crear el repositorio

```bash
devkit init acme-devkit-config
```

```text title="Salida"
init: <carpeta>/acme-devkit-config lleva devkit.toml, la plantilla de proyecto, la CI y el README.
Packs declarados en paquetes: estandar.
Faltan la licencia, el primer commit y el remoto en GitHub.
join: esta máquina usa <carpeta>/acme-devkit-config (en <carpeta>/xdg/devkit/machine.toml).
Luego traiga la configuración con `devkit apply global` y `devkit apply <proyecto>`.
```

El nombre de la carpeta da el de la organización, `acme`. `init` inicia
git en `main` y anota el repositorio en `machine.toml`, como hace `join`.

| Archivo | Para qué |
| --- | --- |
| `devkit.toml` | las rutas de la base y el pack `estandar`; aún sin proyectos |
| `projects/_plantilla/` | el `CLAUDE.md` de partida de cada proyecto |
| `requirements.txt` | la versión del motor y del pack que usa el equipo |
| `.github/` | la CI con `devkit --central . check` y Dependabot |
| `README.md` | qué es el repositorio y cómo se suma un desarrollador |

## 4. Traer las reglas comunes

`devkit.toml` lleva la base a `~/.claude`. Para la prueba, `machine.toml`
la desvía a `claude-global/`:

```bash
mkdir claude-global
cat >> xdg/devkit/machine.toml <<EOF

[destinos]
global = "$HOME/prueba-org/claude-global"
EOF
devkit apply global --si
```

Muestra el plan y termina con:

```text title="Salida"
global: 38 archivos restaurados; ajustes actualizados
```

`claude-global/` tiene ahora las reglas `core/` y `tech/`, los hooks y
las skills del pack.

## 5. Sumar un proyecto

Un proyecto de Python con una función y su prueba:

```bash
mkdir -p mi-app/tests && git -C mi-app init -q
printf '[project]\nname = "mi-app"\nversion = "0.1.0"\n' > mi-app/pyproject.toml
printf 'def saludar(nombre: str) -> str:\n    return f"Hola, {nombre}"\n' > mi-app/app.py
printf 'from app import saludar\n\n\ndef test_saludar() -> None:\n    assert saludar("Ana") == "Hola, Ana"\n' > mi-app/tests/test_app.py
```

`detect` lee sus manifiestos y propone el perfil de su stack:

```bash
devkit detect mi-app
```

```text title="Salida"
mi-app: detecta python.
Entrada propuesta para devkit.toml:

[proyectos.mi-app]
modo = "privado"
extends = ["python-cli"]
```

`add` declara esa entrada en `devkit.toml`, copia la plantilla y anota
la carpeta del proyecto en esta máquina:

```bash
devkit add mi-app
```

```text title="Salida"
mi-app: detecta python.
add: mi-app queda en <carpeta>/acme-devkit-config/devkit.toml, con extends ["python-cli"].
Su carpeta queda anotada en <carpeta>/xdg/devkit/machine.toml.
Luego `devkit apply mi-app` copia sus reglas y `devkit check mi-app` las valida.
```

!!! tip "Con el agente"

    En una sesión de Claude Code abierta en el proyecto, la skill
    `adding-projects` hace este paso conversando. Basta con pedir
    «agrega este proyecto a devkit».

`status` muestra lo que falta copiar:

```bash
devkit status mi-app
```

```text title="Salida"
mi-app (privado): 3 diferencias
  solo en el repositorio: CLAUDE.md
  solo en la biblioteca: rules/tech/python-testing.md
  solo en la biblioteca: rules/tech/python.md
```

```bash
devkit apply mi-app --si
```

Muestra el plan y termina con:

```text title="Salida"
mi-app: 1 archivos restaurados; biblioteca copiada (2 cambios); CLAUDE.local.md actualizado; excluido de git: /CLAUDE.md, /CLAUDE.local.md, /.claude/
mi-app: hook commit-msg instalado
```

`check` valida las reglas contra los archivos del proyecto:

```bash
devkit check mi-app
```

```text title="Salida"
mi-app:
  0 errores, 0 avisos
```

El proyecto es privado, así que sus reglas quedan fuera de su git. El hook
`commit-msg` revisa sus mensajes de commit con la regla `core/03`.

## 6. Reemplazar una regla del pack

Una regla en `global/` con la misma ruta que una del pack la reemplaza.
Las demás siguen llegando del pack.

```bash
mkdir -p acme-devkit-config/global/rules/core
cat > acme-devkit-config/global/rules/core/04-language-standards.md <<'EOF'
# 04. Idioma

Código, comentarios, commits y textos de interfaz se escriben en inglés.
EOF
devkit plan global
```

```text title="Salida"
global: 1 cambios
  cambiar: rules/core/04-language-standards.md
```

`apply` copia esa regla y `status` confirma que todo quedó al día:

```bash
devkit apply global --si
devkit status
```

```text title="Salida de status"
global: sin diferencias
mi-app (privado): sin diferencias
```

## 7. El primer commit

```bash
git -C acme-devkit-config add -A
git -C acme-devkit-config commit -m "chore(config): crear la configuración"
```

El commit lleva también `devkit.lock`, con la huella de cada regla que
adoptó el proyecto.

## Qué sigue

<div class="grid cards dk-tres" markdown>

-   :material-account-group-outline:{ .lg } __Llevarlo al equipo__

    [:octicons-arrow-right-24: Adoptar devkit en una organización](../guias/adoptar-devkit.md)

-   :material-file-cog-outline:{ .lg } __Cada clave__

    [:octicons-arrow-right-24: Referencia de devkit.toml](../referencia/devkit-toml.md)

-   :material-broom:{ .lg } __Borrar la prueba__

    `rm -rf ~/prueba-org` y `unset XDG_CONFIG_HOME`.

</div>
