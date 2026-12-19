# Sumarse a un equipo y trabajar a diario

Para quien llega a un equipo que ya guarda sus reglas con `devkit`. Deja la
máquina con la versión del equipo y cada proyecto con sus reglas, y cubre
el trabajo de cada día.

!!! note "Requisitos"

    - [uv](https://docs.astral.sh/uv/), git y acceso al repositorio de
      configuración del equipo.
    - `python` 3.11 o superior en el PATH, porque los hooks del pack lo
      llaman. `devkit doctor` avisa si falta.

Los ejemplos usan `acme` y `mi-app`. Cambie la URL y `acme` por los de su
equipo, y `mi-app` por cada proyecto.

## 1. Instalar la versión del equipo

Clone el repositorio de configuración e instale el motor y el pack en la
versión que fija su `requirements.txt`:

```bash
git clone git@github.com:acme/acme-devkit-config.git
uv tool install abitechdev-devkit --with-requirements acme-devkit-config/requirements.txt
devkit join acme-devkit-config
devkit apply global
```

`join` anota el repositorio en `~/.config/devkit/machine.toml`. `apply
global` muestra el plan y pregunta antes de escribir en `~/.claude`. Si ya
usa Claude Code, lea antes
[qué escribe en cada máquina](../explicacion/antes-de-adoptar.md#qué-escribe-en-cada-máquina).

## 2. Anotar cada proyecto

`join` lista los proyectos del equipo que aún no tienen carpeta en esta
máquina. En la carpeta de cada uno que tenga clonado:

```bash
cd ~/dev/mi-app
devkit add
devkit apply mi-app
```

`add` reconoce que el proyecto ya está declarado y solo anota su carpeta.
Si la carpeta se llama distinto que el proyecto, se indica con
`--nombre`. Si el proyecto ya tiene un `CLAUDE.md` o un `.claude/` propios,
`devkit plan mi-app` muestra qué cambiaría, y `apply` respalda cada
archivo antes de cambiarlo.

## 3. Dar de alta un proyecto nuevo

Un proyecto que aún no figura en la configuración se declara desde su
carpeta. `devkit detect` propone las reglas de su stack y `devkit add` lo
declara y anota su carpeta:

```bash
cd ~/dev/mi-app
devkit detect
devkit add
```

En Claude Code, al abrir sesión en un repositorio sin configuración, el
hook de inicio sugiere pedir «agrega este proyecto a devkit», y la skill
`adding-projects` conduce el alta. El cambio en `devkit.toml` llega al
equipo en un PR.

## 4. El trabajo de cada día

| Para | Comando |
| --- | --- |
| Ver qué difiere entre el repositorio y cada destino | `devkit status` |
| Ver qué escribiría `apply`, sin escribir | `devkit plan mi-app` |
| Traer al proyecto la versión guardada | `devkit apply mi-app` |
| Guardar en el repositorio una regla editada en el proyecto | `devkit save mi-app` |
| Proponer esa edición al equipo como PR | `devkit save mi-app --pr` |
| Validar las reglas y su costo de contexto | `devkit check mi-app` |

Una regla se corrige donde se nota el problema, dentro del proyecto. `save`
muestra cada archivo que guardaría y pregunta. Con `--pr` guarda en una
rama nueva del repositorio de configuración, la sube y abre el PR con `gh`
si está instalado; si no, la rama queda en el remoto para abrir el PR a
mano. Hasta que el PR se fusiona, la regla nueva solo existe en su máquina.

Una regla que viene del pack no se guarda con `save`, porque la próxima
versión del pack la pisaría. Para cambiarla, copie el archivo a la misma
ruta en `global/` o `library/` del repositorio de configuración; esa copia
va por encima del pack.

Dónde guardar reglas, skills y permisos propios para que `apply` no los
toque, en [Guardar sus preferencias personales](mis-preferencias.md).

## 5. Recibir una versión nueva

Cuando el equipo fusiona un cambio de reglas o sube la versión del motor:

```bash
git -C acme-devkit-config pull
uv tool install --force abitechdev-devkit --with-requirements acme-devkit-config/requirements.txt
devkit status
devkit apply
```

`devkit status` consulta además el `origin` de cada repositorio de
configuración y, si tiene commits sin traer, pide el `git pull`. En Claude
Code, el hook de inicio da el mismo aviso al abrir sesión. Sin red, la
consulta se omite a los 5 segundos.

## Varias organizaciones

Quien trabaja para otra organización, o lleva sus proyectos personales en
un repositorio propio, lo clona y vuelve a correr `join`:

```bash
devkit join otra-devkit-config
```

```text title="Salida"
join: esta máquina suma la organización otra (<carpeta>/otra-devkit-config) junto a la principal, <carpeta>/acme-devkit-config (en <carpeta>/machine.toml).
```

El primero sigue como principal. Los proyectos de las dos llegan con el
mismo `devkit apply`, y ninguno de los dos repositorios nombra al otro.

- Cada proyecto recibe la base, la biblioteca, los perfiles y los packs
  de su organización, igual que en su integración continua. Un proyecto
  compartido de una no recibe nada del `global/` de la otra.
- `~/.claude` es uno solo por máquina y reúne la base de las dos. Ante un
  mismo archivo gana la principal, con sus packs. Una regla personal de la
  base llega así a las sesiones de los proyectos de la otra organización,
  aunque no entre en su git.

Para dar de alta un proyecto, indique en qué organización se declara. Sin
la opción, `add` pregunta en una terminal y, fuera de ella, sale con 2 y
lista las organizaciones:

```bash
cd ~/dev/mi-blog
devkit add --organizacion personal
```

El nombre es el de la carpeta sin `-devkit-config`, como lo anotó `join`
en `[organizaciones]` de `machine.toml`.

## Problemas frecuentes

| Síntoma | Causa y solución |
| --- | --- |
| `join` termina con «Esta máquina ya tiene la organización» | otra carpeta con el mismo nombre ya está en `[organizaciones]`; edite `machine.toml` |
| `apply mi-app` dice «no tiene destino en esta máquina» | falta anotar su carpeta; corra `devkit add` en ella |
| `save` se detiene con una regla del pack | la regla vive en el pack instalado; cópiela a `global/` o `library/` del repositorio de configuración |
| `save --pr` dice que `origin` no dice cuál es su rama principal | el repositorio no se clonó con `git clone`; corra `git remote set-head origin --auto` en él |
| `doctor` avisa que los hooks no correrán | falta `python` en el PATH, o responde el alias de Microsoft Store; instale Python y vuelva a abrir la terminal |
