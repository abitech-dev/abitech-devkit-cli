# Primeros pasos

Este tutorial recorre el ciclo completo de `devkit` en una carpeta de
prueba. Crea un repositorio de configuración con las reglas del pack
`estandar`, suma un proyecto de Python, ve una regla rechazar un commit,
guarda una edición hecha en el proyecto y reemplaza una regla del pack.
No toca su `~/.claude` ni su configuración real.

!!! note "Antes de empezar"

    - Requiere [uv](https://docs.astral.sh/uv/), git y `python` 3.11 o
      superior en el PATH, porque los hooks del pack lo llaman.
    - Cada paso trae sus comandos para Bash, que sirven en Linux, macOS,
      WSL y Git Bash, y para PowerShell.
    - `acme` y `mi-app` son nombres de ejemplo. En la prueba conviene
      dejarlos así.

## 1. Instalar el motor y el pack

```bash
uv tool install abitechdev-devkit --with abitechdev-devkit-pack
```

## 2. Abrir una carpeta de prueba

`XDG_CONFIG_HOME` aparta el `machine.toml` de prueba del real:

=== "Bash"

    ```bash
    mkdir -p ~/prueba-devkit && cd ~/prueba-devkit
    export XDG_CONFIG_HOME=~/prueba-devkit/xdg
    ```

=== "PowerShell"

    ```powershell
    New-Item -ItemType Directory -Force ~/prueba-devkit | Out-Null; cd ~/prueba-devkit
    $env:XDG_CONFIG_HOME = "$HOME/prueba-devkit/xdg"
    ```

## 3. Crear el repositorio de configuración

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
git y anota el repositorio en `machine.toml`, como hace `join`.

| Archivo | Para qué |
| --- | --- |
| `devkit.toml` | las rutas de la base y el pack `estandar`, aún sin proyectos |
| `projects/_plantilla/` | el `CLAUDE.md` de partida de cada proyecto |
| `requirements.txt` | la versión del motor y del pack que usa el equipo |
| `.github/` | la integración continua con `devkit --central . check` y Dependabot |
| `README.md` | qué es el repositorio y cómo se suma una persona |

## 4. Traer las reglas comunes

`devkit.toml` lleva la base a `~/.claude`. Para la prueba, `machine.toml`
la desvía a `claude-global/`:

=== "Bash"

    ```bash
    mkdir claude-global
    cat >> xdg/devkit/machine.toml <<'EOF'

    [destinos]
    global = "~/prueba-devkit/claude-global"
    EOF
    ```

=== "PowerShell"

    ```powershell
    New-Item -ItemType Directory claude-global | Out-Null
    Add-Content xdg/devkit/machine.toml @'

    [destinos]
    global = "~/prueba-devkit/claude-global"
    '@
    ```

```bash
devkit apply global --si
```

Muestra el plan, con cada archivo que crea, y termina con:

```text title="Salida"
global: 32 archivos aplicados; ajustes actualizados
```

`claude-global/` tiene ahora las reglas `core/` y `tech/`, los hooks, las
skills y el `settings.json` del pack.

## 5. Sumar un proyecto

Un proyecto de Python con una función y su prueba:

=== "Bash"

    ```bash
    mkdir -p mi-app/tests && git -C mi-app init -q
    printf '[project]\nname = "mi-app"\nversion = "0.1.0"\n' > mi-app/pyproject.toml
    printf 'def saludar(nombre: str) -> str:\n    return f"Hola, {nombre}"\n' > mi-app/app.py
    printf 'from app import saludar\n\n\ndef test_saludar() -> None:\n    assert saludar("Ana") == "Hola, Ana"\n' > mi-app/tests/test_app.py
    ```

=== "PowerShell"

    ```powershell
    New-Item -ItemType Directory -Force mi-app/tests | Out-Null; git -C mi-app init -q
    Set-Content mi-app/pyproject.toml @'
    [project]
    name = "mi-app"
    version = "0.1.0"
    '@
    Set-Content mi-app/app.py @'
    def saludar(nombre: str) -> str:
        return f"Hola, {nombre}"
    '@
    Set-Content mi-app/tests/test_app.py @'
    from app import saludar


    def test_saludar() -> None:
        assert saludar("Ana") == "Hola, Ana"
    '@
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

`add` declara esa entrada en `devkit.toml`, copia la plantilla y anota la
carpeta del proyecto en esta máquina:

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

`apply` muestra el plan y lo escribe:

```bash
devkit apply mi-app --si
```

```text title="Salida, últimas líneas"
mi-app: 1 archivo aplicado; biblioteca copiada (2 cambios); CLAUDE.local.md actualizado; excluido de git: /CLAUDE.md, /CLAUDE.local.md, /.claude/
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

El proyecto es privado, así que sus reglas quedan fuera de su git.

## 6. Ver una regla actuar

`apply` instaló en `mi-app` un hook `commit-msg` de git que revisa cada
mensaje con la regla `core/03`. Un commit con un mensaje libre no pasa:

```bash
git -C mi-app add -A
git -C mi-app commit -m "cambios varios"
```

```text title="Salida"
El mensaje incumple core/03-git-commits.md:
  · el asunto no sigue «tipo(ámbito): descripción»
Formato: <tipo>(<ámbito>): <descripción>, en minúsculas, máx. 50 caracteres, verbo imperativo y sin punto final.
```

Con un mensaje que cumple la regla, el commit entra:

```bash
git -C mi-app commit -m "feat(app): saludar por nombre"
```

El hook corre en git, así que rige igual para una persona, para Claude
Code o para cualquier otro agente que haga el commit.

## 7. Guardar una edición del proyecto

Una regla se corrige donde se nota el problema, en el proyecto. Aquí se
suma una línea al `CLAUDE.md` de `mi-app`:

=== "Bash"

    ```bash
    echo "Las pruebas usan pytest." >> mi-app/CLAUDE.md
    ```

=== "PowerShell"

    ```powershell
    Add-Content mi-app/CLAUDE.md 'Las pruebas usan pytest.'
    ```

```bash
devkit status mi-app
```

```text title="Salida"
mi-app (privado): 1 diferencia
  distintos: CLAUDE.md
```

`save` lo guarda en el repositorio de configuración. Sin `--si`, muestra
cada archivo y pregunta antes de escribir:

```bash
devkit save mi-app --si
```

```text title="Salida"
mi-app: 1 cambio en <carpeta>/acme-devkit-config
  cambiar: projects/mi-app/CLAUDE.md
mi-app: 1 archivo guardado
```

La línea queda en `acme-devkit-config/projects/mi-app/CLAUDE.md`, y otra
máquina la recibe con `devkit apply mi-app`.

## 8. Reemplazar una regla del pack

Una regla en `global/` con la misma ruta que una del pack la reemplaza. Las
demás siguen llegando del pack.

=== "Bash"

    ```bash
    mkdir -p acme-devkit-config/global/rules/core
    cat > acme-devkit-config/global/rules/core/04-language-standards.md <<'EOF'
    # 04. Idioma

    Código, comentarios, commits y textos de interfaz se escriben en inglés.
    EOF
    ```

=== "PowerShell"

    ```powershell
    New-Item -ItemType Directory -Force acme-devkit-config/global/rules/core | Out-Null
    $regla = "# 04. Idioma`n`nCódigo, comentarios, commits y textos de interfaz se escriben en inglés.`n"
    [IO.File]::WriteAllText("$PWD/acme-devkit-config/global/rules/core/04-language-standards.md", $regla)
    ```

    `Set-Content -Encoding utf8` de Windows PowerShell 5.1 antepone una
    marca BOM, y `check` deja de reconocer el título de la regla.

```bash
devkit plan global
```

```text title="Salida"
global: 1 cambio
  cambiar: rules/core/04-language-standards.md
```

`apply` copia esa regla, con respaldo de la anterior, y `status` confirma
que todo quedó al día:

```bash
devkit apply global --si
devkit status
```

```text title="Salida de status"
global: sin diferencias
mi-app (privado): sin diferencias
```

## 9. Hacer el primer commit

```bash
git -C acme-devkit-config add -A
git -C acme-devkit-config commit -m "chore(config): crear la configuración"
```

El commit lleva también `devkit.lock`, con la huella de cada regla que
adoptó el proyecto.

## Qué sigue

Para llevarlo a un equipo, siga
[Llevar devkit a un equipo](../guias/adoptar-devkit.md); los términos de
este recorrido están en [Conceptos](../explicacion/conceptos.md). La prueba
se borra con `rm -rf ~/prueba-devkit` y `unset XDG_CONFIG_HOME` en Bash, o
con `Remove-Item -Recurse -Force ~/prueba-devkit` y
`Remove-Item Env:XDG_CONFIG_HOME` en PowerShell.
