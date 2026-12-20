# Para su equipo

Para quien administra las reglas de los agentes de un equipo. Al terminar,
el equipo tiene su repositorio de configuración en su servidor de git, con
revisión por PR y la versión de devkit fijada.

Haga primero [Para usted, a mano](empezar-en-su-maquina.md) con el nombre
del equipo, como `acme-devkit-config`. Esta guía suma solo lo del equipo.

1. [Elegir la licencia y quién aprueba](#elegir-la-licencia-y-quién-aprueba)
2. [Subir el repositorio al servidor del equipo](#subir-el-repositorio-al-servidor-del-equipo)
3. [Proteger la rama principal](#proteger-la-rama-principal)
4. [Declarar los proyectos del equipo](#declarar-los-proyectos-del-equipo)
5. [Sumar a las personas](#sumar-a-las-personas)
6. [Mantener la versión al día](#mantener-la-versión-al-día)

<div class="dk-etapa" markdown>

## Elegir la licencia y quién aprueba

Al terminar este paso, el repositorio dirá quién aprueba cada cambio de
reglas y, si hace falta, bajo qué licencia se comparte.

En la carpeta del repositorio de configuración, complete dos archivos:

- `.github/CODEOWNERS`, que `init` creó con el marcador
  `* @organizacion/equipo`. Cámbielo por quien aprueba los cambios, por
  ejemplo `* @acme/plataforma`.
- `LICENSE`, con la licencia que elija el equipo. En un repositorio
  privado es opcional; sin él, el README declara todos los derechos
  reservados. Si lo crea con otra licencia, cámbiela también en la
  sección «Licencia» del README.

```bash
cd ~/dev/acme-devkit-config
git status --short
```

Debería ver:

```text
 M .github/CODEOWNERS
?? LICENSE
```

Haga el commit de los dos archivos.

</div>

<div class="dk-etapa" markdown>

## Subir el repositorio al servidor del equipo

Al terminar este paso, el repositorio estará en un remoto privado del
equipo, con su integración continua.

Cree antes el repositorio vacío en su servidor de git. Cambie la URL por la
suya. En un servidor propio, créelo con `git init --bare -b main`, así su
rama principal es `main`.

```bash hl_lines="1"
git remote add origin git@github.com:acme/acme-devkit-config.git
git push -u origin main
```

Debería ver:

```text
branch 'main' set up to track 'origin/main'.
```

`devkit init` dejó en `.github/` la integración continua y Dependabot. La
integración busca secretos con Gitleaks y corre `devkit --central . check`
en cada PR.

!!! note "Fuera de GitHub"

    `.github/` solo funciona en GitHub. En otro servidor, como GitLab, pase
    esas comprobaciones a su propia integración continua.

</div>

<div class="dk-etapa" markdown>

## Proteger la rama principal

Al terminar este paso, `main` solo cambiará por un PR con la integración
continua en verde.

Las reglas de este repositorio llegan con `apply` a la máquina de cada
persona, así que un push directo a `main` llegaría a todas sin revisión.
Esta regla de GitHub exige un PR que se une con squash y el check
«Secretos y proyectos» de la integración continua. Tampoco deja borrar
`main` ni forzar un push. No pide aprobación mientras el equipo tenga un
solo integrante. Corra el comando antes de sumar a nadie y cambie
`acme/acme-devkit-config` por su repositorio.

```bash hl_lines="1"
gh api --method POST repos/acme/acme-devkit-config/rulesets --input - <<'EOF'
{
  "name": "Proteger main",
  "target": "branch",
  "enforcement": "active",
  "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
  "rules": [
    {"type": "deletion"},
    {"type": "non_fast_forward"},
    {"type": "pull_request", "parameters": {
      "required_approving_review_count": 0,
      "dismiss_stale_reviews_on_push": false,
      "require_code_owner_review": false,
      "require_last_push_approval": false,
      "required_review_thread_resolution": false,
      "allowed_merge_methods": ["squash"]}},
    {"type": "required_status_checks", "parameters": {
      "strict_required_status_checks_policy": false,
      "required_status_checks": [{"context": "Secretos y proyectos", "integration_id": 15368}]}}
  ]
}
EOF
```

`gh` responde con la regla creada en JSON, y en *Settings*, *Rules* figura
como «Proteger main».

- `integration_id` 15368 es GitHub Actions. Así el check solo cuenta si lo
  informa la integración continua del repositorio.
- Con la segunda persona, suba `required_approving_review_count` a 1 y
  active `require_code_owner_review`, para que apruebe quien nombra
  `CODEOWNERS`.

En una organización con plan Free, un repositorio privado no admite
reglas; ahí la protección queda como norma del equipo.

</div>

<div class="dk-etapa" markdown>

## Declarar los proyectos del equipo

Al terminar este paso, un proyecto que el equipo aún no tenía figurará en
`devkit.toml`, propuesto en un PR.

Este paso es para un proyecto que todavía no figura en `devkit.toml`. Si
ya lo sumó en privado con la guía anterior, cambie su modo según
[¿Cómo se cambia de modo?](../explicacion/modos.md#cómo-se-cambia-de-modo).

Un proyecto del equipo suele ir en modo compartido, que versiona sus
reglas. Uno de un cliente va en privado, el valor por defecto.
[Privado o compartido](../explicacion/modos.md) explica cuál elegir.

```bash hl_lines="1"
devkit add ~/dev/mi-app --modo compartido
devkit apply mi-app
```

Debería ver, por ejemplo en un proyecto Python:

```text
mi-app: detecta python.
add: mi-app queda en ~/dev/acme-devkit-config/devkit.toml, con extends ["python-cli"].
Su carpeta queda anotada en ~/.config/devkit/machine.toml.
Luego `devkit apply mi-app` copia sus reglas y `devkit check mi-app` las valida.
```

`add` cambió `devkit.toml` y creó `projects/mi-app/` en el repositorio de
configuración. Propóngalo en un PR:

```bash
devkit save mi-app --pr
```

Debería ver:

```text
mi-app: 2 archivos guardados
mi-app: 4 archivos en la rama devkit/guardar-mi-app-20261219-200558; abra el PR en el remoto
acme-devkit-config queda sin esos cambios hasta el git pull que trae el PR fusionado.
```

La rama sale de la principal del remoto y lleva la tabla del proyecto, su
huella en `devkit.lock` y `projects/mi-app/`. Con `gh` instalado, la
segunda línea termina con el enlace del PR. Su copia del repositorio de
configuración sigue en su rama y sin esos cambios, así que, hasta fusionar,
devkit avisa que `machine.toml` anota un proyecto que no existe. Cuando se
fusione, tráigalo con `git pull` en el repositorio de configuración.

</div>

<div class="dk-etapa" markdown>

## Sumar a las personas

Al terminar este paso, cada persona tendrá las reglas del equipo en su
máquina.

Envíe a cada persona la URL del repositorio y la guía
[Sumarse a un equipo](sumarse-a-un-equipo.md). Son cuatro comandos para la
máquina y dos más por proyecto.

Cada persona debería ver, al terminar, en `devkit status`:

```text
mi-app (compartido): sin diferencias
```

</div>

<div class="dk-etapa" markdown>

## Mantener la versión al día

Al terminar este paso, el equipo recibirá cada versión nueva solo después
de revisarla.

`devkit init` escribió `requirements.txt` con la versión del motor y del
pack que usa el equipo. Cada persona instala esa versión.

Dependabot abre un PR que sube las dos cuando sale una versión nueva.

1. Revise el CHANGELOG de la versión.
2. Espere a que la integración continua pase `check`.
3. Si `check` dice que `devkit.lock` no corresponde a los packs instalados,
   traiga la rama del PR, instale esa versión, corra `devkit apply` en los
   proyectos que nombra y suba `devkit.lock` a la misma rama.
4. Fusione el PR.

Cada persona la recibe con
[Recibir una versión nueva](trabajar-a-diario.md#recibir-una-versión-nueva).

</div>

## Ajustar las reglas comunes

El pack `estandar` llega tal cual. Para reemplazar o quitar una de sus
reglas, vea
[Contenido del pack](../referencia/contenido-del-pack.md#cómo-se-cambia-una-pieza).
Para un estándar propio, [Crear un pack](crear-un-pack.md). Sin pack,
[Empezar sin el pack](empezar-sin-el-pack.md).

## Problemas frecuentes

| Síntoma | Causa y solución |
| --- | --- |
| `add` dice que el proyecto ya está declarado | `--modo` sirve solo al declararlo; cambie el modo en `devkit.toml` |
| `init` termina con «no está vacía» | la carpeta ya tiene archivos; use una carpeta nueva |
| `init` creó la organización con otro nombre | el nombre sale de la carpeta; borre la carpeta, su línea de `machine.toml`, y repita con el nombre correcto |
| `check` falla en la integración continua y no en local | la versión de `requirements.txt` difiere de la instalada; `devkit doctor` da el comando que las iguala |

## Siguiente paso

- [Contenido del pack](../referencia/contenido-del-pack.md), para ajustar
  las reglas comunes.
- [Trabajar a diario](trabajar-a-diario.md), con el ciclo de cada día.
