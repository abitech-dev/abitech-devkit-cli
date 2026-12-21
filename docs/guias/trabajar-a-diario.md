# Trabajar a diario

Para quien ya tiene devkit en su máquina y sus proyectos sumados. Al
terminar, sabrá ver qué cambió, traer la versión guardada, proponer una
mejora y recibir las del equipo.

Los ejemplos usan `mi-app` y `acme`. Cámbielos por su proyecto y su
organización.

| Para | Comando |
| --- | --- |
| Ver qué difiere entre el repositorio y cada destino | `devkit status` |
| Ver qué escribiría `apply`, sin escribir | `devkit plan mi-app` |
| Traer al proyecto la versión guardada | `devkit apply mi-app` |
| Guardar una regla editada en el proyecto | `devkit save mi-app` |
| Proponer esa edición al equipo como PR | `devkit save mi-app --pr` |
| Validar las reglas y su costo de contexto | `devkit check mi-app` |

<div class="dk-etapa" markdown>

## Ver qué cambió

Al terminar este paso, sabrá si algún archivo de `mi-app` difiere del
repositorio de configuración.

```bash
devkit status mi-app
```

Debería ver, si editó `CLAUDE.md` en el proyecto:

```text
mi-app (privado): 1 diferencia
  distintos: CLAUDE.md
```

Sin cambios, la línea dice `mi-app (privado): sin diferencias`. Sin
proyecto, `devkit status` revisa todos y también `~/.claude`.

</div>

<div class="dk-etapa" markdown>

## Traer la versión guardada

Al terminar este paso, `mi-app` tendrá otra vez lo que guarda el
repositorio de configuración.

!!! warning "Guarde antes lo que quiera conservar"

    `apply` reemplaza lo editado en el proyecto por la versión guardada.
    Para conservarlo, siga antes [Proponer una mejora](#proponer-una-mejora).

```bash
devkit plan mi-app
devkit apply mi-app
```

Debería ver el plan y una pregunta antes de escribir:

```text
mi-app: 1 cambio
  cambiar: CLAUDE.md
```

Responda `s`. `apply` respalda antes cada archivo que cambia o borra, en
`~/.config/devkit/respaldos/`.

</div>

<div class="dk-etapa" markdown>

## Proponer una mejora

Al terminar este paso, su regla corregida estará en una rama del
repositorio de configuración, lista para revisión.

Una regla se corrige donde se nota el problema, dentro del proyecto.
Edítela en `mi-app/.claude/` o en `mi-app/CLAUDE.md` y corra:

```bash
devkit save mi-app --pr
```

Debería ver, sin `gh` instalado:

```text
mi-app: 1 archivo guardado
mi-app: 1 archivo en la rama devkit/guardar-mi-app-<fecha>; abra el PR en el remoto
```

Con `gh`, `save` abre el PR por usted. Hasta que el equipo lo fusiona, la
regla nueva solo existe en su máquina.

Si trabaja solo, use `devkit save mi-app` sin `--pr` y haga el commit en
su repositorio de configuración.

Una regla que viene del pack no se guarda con `save`. Su original está en
[packages/pack](https://github.com/abitech-dev/abitech-devkit-cli/tree/main/packages/pack/src/abitech_devkit_pack)
del repositorio de devkit.
[Contenido del pack](../referencia/contenido-del-pack.md#cómo-se-cambia-una-pieza)
dice cómo cambiarla.

</div>

<div class="dk-etapa" markdown>

## Recibir una versión nueva

Al terminar este paso, su máquina tendrá las reglas y la versión de devkit
que el equipo fusionó.

```bash
git -C ~/dev/acme-devkit-config pull
uv tool install --force abitechdev-devkit --with-requirements ~/dev/acme-devkit-config/requirements.txt
devkit status
devkit apply
```

`apply` muestra el plan de lo que trae la versión nueva y pregunta antes
de escribir. Si no trae nada para su máquina, dice:

```text
global: sin cambios
mi-app: sin cambios
```

`devkit status` consulta el `origin` de cada repositorio de configuración.
Si hay commits sin traer, pide el `git pull`. En Claude Code, el hook de
inicio da el mismo aviso al abrir sesión. Sin red, la consulta se omite a
los 5 segundos.

</div>

<div class="dk-etapa" markdown>

## Llevar la versión nueva a los proyectos compartidos

Al terminar este paso, cada proyecto compartido tendrá un PR con la
configuración nueva, y su carpeta de trabajo seguirá igual.

Un proyecto compartido versiona sus reglas en su propio git, así que cada
cambio de la base pide un commit en cada uno. `apply --pr` los prepara
todos:

```bash
devkit apply todo --pr
```

Debería ver una línea por proyecto:

```text
mi-api: 44 archivos en la rama devkit/aplicar-20261221-120416; abra el PR en el remoto
mi-app: privado; sus reglas no entran a git, así que no hay PR que abrir.
```

Con `gh` instalado, la línea termina con el enlace del PR, abierto con la
cuenta de GitHub que corresponde al remoto del proyecto. Si una rama
pendiente ya propone lo mismo, `apply --pr` no sube otra y pide fusionar
ese PR.

</div>

## Problemas frecuentes

| Síntoma | Causa y solución |
| --- | --- |
| `save` se detiene con una regla del pack | la regla vive en el pack instalado; cópiela a `global/` o `library/` del repositorio de configuración |
| `save --pr` o `apply --pr` dice que `gh` no pudo abrir el PR | `gh` está instalado sin sesión o sin permiso en el remoto; la rama ya se subió, así que abra el PR en el remoto. `gh auth login` deja abrirlo la próxima vez |
| `save --pr` dice que no se sabe cuál es la rama principal de `origin` | `origin` no tiene `main` ni `master` y el clon no registró su rama principal; corra el `git remote set-head origin <rama>` que da el mensaje, con la rama principal |

## Siguiente paso

- [Guardar sus preferencias](mis-preferencias.md), para que sus reglas
  propias sigan ahí después de cada `apply`.
- [Comandos](../referencia/comandos.md), con el detalle de cada verbo.
