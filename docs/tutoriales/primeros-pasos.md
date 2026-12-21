# Probar en una carpeta aparte

Para quien quiere evaluar devkit sin tocar su configuración. Al terminar,
habrá creado un repositorio de configuración, sumado un proyecto y guardado un
cambio, todo en una carpeta de prueba.

Para adoptarlo de verdad, vea [Con Claude Code](con-claude-code.md) o
[Para usted, a mano](../guias/empezar-en-su-maquina.md).

1. [Instalar devkit](#instalar-devkit)
2. [Preparar la carpeta de prueba](#preparar-la-carpeta-de-prueba)
3. [Crear su repositorio de configuración](#crear-su-repositorio-de-configuración)
4. [Sumar su proyecto](#sumar-su-proyecto)
5. [Copiar las reglas al proyecto](#copiar-las-reglas-al-proyecto)
6. [Mejorar una regla y guardarla](#mejorar-una-regla-y-guardarla)

<div class="dk-etapa" markdown>

## Instalar devkit

Al terminar este paso, tendrá el comando `devkit` y el pack `estandar`.

El pack es un juego de reglas, skills y hooks ya escritos.

--8<-- "requisitos.md"

```bash
--8<-- "instalar.txt"
devkit --version
```

Debería ver:

```text
devkit 0.11.1
```

Si la terminal no encuentra `devkit`, corra `uv tool update-shell` y abra
una terminal nueva.

</div>

<div class="dk-etapa" markdown>

## Preparar la carpeta de prueba

Al terminar este paso, tendrá la carpeta `prueba-devkit` con un proyecto de
ejemplo, `mi-app`.

La prueba guarda su propia configuración de devkit, así que no toca la suya.

=== "Bash"

    ```bash
    mkdir -p ~/prueba-devkit && cd ~/prueba-devkit
    export XDG_CONFIG_HOME=~/prueba-devkit/xdg
    uv init --bare mi-app
    git init -q mi-app
    ```

=== "PowerShell"

    ```powershell
    mkdir -Force ~/prueba-devkit | Out-Null; cd ~/prueba-devkit
    $env:XDG_CONFIG_HOME = "$HOME/prueba-devkit/xdg"
    uv init --bare mi-app
    git init -q mi-app
    ```

Si va a usar uno de sus proyectos, omita las dos últimas líneas. En ese
caso no verá la salida siguiente.

Debería ver:

```text
Initialized project `mi-app` at `~/prueba-devkit/mi-app`
```

Siga en esta misma terminal hasta el final.

??? detalle "Qué hace cada comando"

    - `XDG_CONFIG_HOME` lleva la configuración de devkit en esta máquina,
      `machine.toml`, a la carpeta `xdg/` de la prueba.
    - `uv init --bare` crea solo `mi-app/pyproject.toml`, el archivo del que
      devkit deduce el stack.
    - `git init` hace de `mi-app` un repositorio, porque devkit le instala un
      hook de git.
    - Si cierra la terminal, vuelva a la carpeta y repita las dos primeras
      líneas.

</div>

<div class="dk-etapa" markdown>

## Crear su repositorio de configuración

Al terminar este paso, tendrá `acme-devkit-config`, su repositorio de
configuración.

Es un repositorio de git con sus reglas y la lista de sus proyectos.

Cambie `acme` por el nombre de su empresa o equipo. devkit toma el nombre
de la organización de la carpeta, `<nombre>-devkit-config`. Una línea
resaltada lleva valores que puede cambiar por los suyos.

```bash hl_lines="1"
devkit init acme-devkit-config
devkit doctor
```

`devkit doctor` muestra qué repositorio y qué configuración usa devkit.

Debería ver:

```text
config   ~/prueba-devkit/acme-devkit-config ok
```

??? detalle "Qué se creó"

    | Archivo | Para qué |
    | --- | --- |
    | `devkit.toml` | las reglas comunes y el pack `estandar`, aún sin proyectos |
    | `projects/_plantilla/` | el `CLAUDE.md` de partida de cada proyecto |
    | `requirements.txt` | la versión de devkit y del pack que usa el equipo |
    | `.github/` | la integración continua, que valida las reglas en cada PR, Dependabot y `CODEOWNERS` |
    | `README.md` | qué es el repositorio y cómo se suma una persona |

    `init` también inicia git y anota el repositorio en `machine.toml`.

</div>

<div class="dk-etapa" markdown>

## Sumar su proyecto

Al terminar este paso, `mi-app` figura en su repositorio de configuración
con el perfil de su stack.

Un perfil es la lista de reglas para un stack, como `python-cli`.

=== "Proyecto de ejemplo"

    ```bash
    devkit add mi-app
    ```

=== "Uno de sus proyectos"

    ```bash
    devkit add <ruta de su proyecto>
    ```

    - devkit lo nombra como su carpeta. Donde dice `mi-app`, use ese nombre
      en los comandos `devkit` y la ruta del proyecto en los demás.
    - En modo privado, sus reglas quedan fuera del git del proyecto, en
      `.git/info/exclude`.
    - Si ya tiene `CLAUDE.md` o `.claude/`, `add` los guarda primero en su
      repositorio de configuración.

Debería ver:

```text
mi-app: detecta python.
```

`devkit detect` muestra la misma propuesta sin escribir nada.

</div>

<div class="dk-etapa" markdown>

## Copiar las reglas al proyecto

Al terminar este paso, `mi-app` tiene las reglas de su stack y un hook que
revisa sus commits.

`plan` muestra qué escribiría `apply`, sin escribir. En su máquina real,
`devkit apply global` copiaría estas reglas a `~/.claude`.

Con `--si`, `apply` escribe sin preguntar.

```bash
devkit plan global
devkit apply mi-app --si
devkit check mi-app
devkit status mi-app
```

Debería ver:

```text
mi-app (privado): sin diferencias
```

El aviso de `check` dice que la regla de pruebas no encuentra archivos de
prueba. En un proyecto real desaparece.

??? detalle "Salida completa"

    ```text
    global: 35 cambios
      crear: agents/auditing-instructions.md
      crear: hooks/check_comments.py
      crear: hooks/check_commit_message.py
      crear: hooks/check_config_drift.py
      crear: hooks/format_edited_file.py
      crear: hooks/select_github_account.py
      crear: rules/core/00-core-philosophy.md
      crear: rules/core/01-naming-conventions.md
      crear: rules/core/02-comment-standards.md
      crear: rules/core/03-git-commits.md
      crear: rules/core/04-language-standards.md
      crear: rules/core/05-security-baseline.md
      crear: rules/core/06-ai-instructions.md
      crear: rules/core/07-design-principles.md
      crear: rules/core/08-instruction-writing.md
      crear: rules/tech/continuous-integration.md
      crear: rules/tech/documentation.md
      crear: rules/tech/readme.md
      crear: rules/tech/repository.md
      crear: rules/tech/testing.md
      crear: settings.json
      crear: skills/adding-projects/SKILL.md
      crear: skills/choosing-delivery-strategy/SKILL.md
      crear: skills/committing-changes/SKILL.md
      crear: skills/configuring-ai-setup/scripts/check_hooks.py
      crear: skills/configuring-ai-setup/scripts/check_rule_behavior.py
      crear: skills/configuring-ai-setup/scripts/check_rule_loading.py
      crear: skills/configuring-ai-setup/scripts/rule-cases.json
      crear: skills/configuring-ai-setup/SKILL.md
      crear: skills/preparing-repositories/scripts/check_readme.py
      crear: skills/preparing-repositories/SKILL.md
      crear: skills/preparing-repositories/templates.md
      crear: skills/testing-changes/SKILL.md
      crear: skills/writing-documentation/SKILL.md
      crear: skills/writing-documentation/templates.md
    mi-app: 8 cambios
      crear: ~/prueba-devkit/acme-devkit-config/devkit.lock
      crear: .claude/rules/tech/python-testing.md
      crear: .claude/rules/tech/python.md
      crear: .git/hooks/commit-msg
      crear: .git/hooks/devkit-commit-msg.py
      cambiar: .git/info/exclude
      crear: CLAUDE.local.md
      crear: CLAUDE.md
    Respaldo de 1 archivo en ~/prueba-devkit/xdg/devkit/respaldos/20261219-163854.
    mi-app: 1 archivo aplicado; biblioteca copiada (2 cambios); CLAUDE.local.md actualizado; excluido de git: /CLAUDE.md, /CLAUDE.local.md, /.claude/
    mi-app: hook commit-msg instalado
    mi-app:
      AVISO  ~/prueba-devkit/mi-app/.claude/rules/tech/python-testing.md: ningún patrón coincide; carga cuando el proyecto tenga esos archivos. Si no la usa, quítela con menos = ["python-testing"] en devkit.toml
      0 errores, 1 aviso
    mi-app (privado): sin diferencias
    ```

### Ver una regla actuar

`apply` instaló en `mi-app` un hook de git que revisa cada mensaje de
commit.

```bash
git -C mi-app commit --allow-empty -m "cambios varios"
```

Debería ver:

```text
El mensaje incumple core/03-git-commits.md:
```

Con un mensaje que cumple la regla, como `feat(app): crear el proyecto`, el
commit entra.

El hook rige igual para una persona, para Claude Code o para otro agente.

</div>

<div class="dk-etapa" markdown>

## Mejorar una regla y guardarla

Al terminar este paso, su cambio en `mi-app` queda guardado en el
repositorio de configuración.

Una regla se corrige donde se nota el problema, en el proyecto.

=== "Bash"

    ```bash
    echo "Las pruebas usan pytest." >> mi-app/CLAUDE.md
    devkit status mi-app
    devkit save mi-app --si
    ```

=== "PowerShell"

    ```powershell
    Add-Content mi-app/CLAUDE.md 'Las pruebas usan pytest.'
    devkit status mi-app
    devkit save mi-app --si
    ```

Debería ver:

```text
mi-app: 1 cambio en ~/prueba-devkit/acme-devkit-config
  cambiar: projects/mi-app/CLAUDE.md
mi-app: 1 archivo guardado
```

`status` marca `distintos: CLAUDE.md` antes de guardar.

En un uso real, siga con el commit y el push del repositorio de
configuración. Otra máquina recibe el cambio con `git pull` en ese
repositorio y `devkit apply mi-app`.

</div>

## Borrar la prueba

Cuando termine, borre la carpeta y la variable de entorno.

=== "Bash"

    ```bash
    cd ~ && rm -rf ~/prueba-devkit && unset XDG_CONFIG_HOME
    ```

=== "PowerShell"

    ```powershell
    cd ~; Remove-Item -Recurse -Force ~/prueba-devkit; Remove-Item Env:XDG_CONFIG_HOME
    ```

Si no va a adoptar devkit, desinstálelo también:

```bash
uv tool uninstall abitechdev-devkit
```

## Siguiente paso

- [Para usted, a mano](../guias/empezar-en-su-maquina.md), para adoptarlo
  en su máquina real.
- [Para su equipo](../guias/adoptar-devkit.md), para llevarlo a su equipo.
