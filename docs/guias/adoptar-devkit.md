# Llevar devkit a un equipo

Para quien administra las reglas de los agentes de un equipo. Deja creado
el repositorio de configuración, con la forma de tomar las reglas comunes,
el modo de cada proyecto, quién aprueba los cambios y cómo se mantiene la
versión.

!!! note "Requisitos"

    - [uv](https://docs.astral.sh/uv/), git y una cuenta en el servidor de
      git del equipo.
    - Haber leído [Antes de adoptarlo](../explicacion/antes-de-adoptar.md) y
      seguido [Primeros pasos](../tutoriales/primeros-pasos.md), que
      recorre estos pasos en una carpeta de prueba.

Los ejemplos usan `acme`. Cambie `acme` por el nombre de su equipo, que
`devkit` toma de la carpeta.

## 1. Crear el repositorio de configuración

```bash
uv tool install abitechdev-devkit --with abitechdev-devkit-pack
devkit init ~/dev/acme-devkit-config
```

`init` crea la carpeta con git, `devkit.toml`, la plantilla de proyecto,
`requirements.txt`, la integración continua y el README, y la anota en la
máquina como hace `join`. Luego:

1. Agregue `LICENSE` con la licencia que elija el equipo y nómbrela en la
   sección «Licencia» del README.
2. Agregue `CODEOWNERS` con quien aprueba los cambios de las reglas.
3. Haga el primer commit y súbalo a un repositorio privado del equipo.

La integración continua busca secretos con Gitleaks y corre
`devkit --central . check` en cada PR.

## 2. Elegir cómo se toman las reglas comunes

| Camino | Cuándo conviene | Cómo |
| --- | --- | --- |
| Usar el pack tal cual | las reglas del pack sirven como están | nada, porque `paquetes = ["estandar"]` ya viene en `devkit.toml` |
| Reemplazar algunas reglas | unas pocas reglas no encajan, como el idioma | la misma ruta en `global/` del repositorio |
| Quitar una regla de la base | una regla del pack sobra | `rutas` nombra los archivos que sí se instalan |
| Publicar un pack propio | muchas reglas propias, o varios repositorios las comparten | un paquete de Python declarado antes de `estandar` en `paquetes` |
| Sin pack | el equipo ya tiene sus reglas | `devkit init` sin pack instalado, según [Empezar sin el pack](empezar-sin-el-pack.md) |

Qué impone cada pieza del pack figura en
[Contenido del pack](../referencia/contenido-del-pack.md).

### Reemplazar una regla

Una regla en `global/` con la misma ruta que una del pack la reemplaza.
Las demás reglas del pack siguen llegando, con sus actualizaciones.

```text title="Estructura"
acme-devkit-config/
  global/rules/core/04-language-standards.md
```

`devkit plan global` muestra el cambio antes de aplicarlo.

### Quitar una regla de la base

En lugar de la carpeta, `rutas` nombra cada archivo que sí se instala. La
regla que no figura deja de llegar a `~/.claude`:

```toml title="devkit.toml (fragmento)"
[global]
rutas = [
    "rules/core/00-core-philosophy.md",
    "rules/core/03-git-commits.md",
    "rules/tech",
    "hooks",
]
```

### Publicar un pack propio

1. Cree el pack según [Crear un pack](crear-un-pack.md).
2. Declárelo antes de `estandar`. El primero de la lista gana:

    ```toml
    paquetes = ["acme", "estandar"]
    ```

3. Fije su versión en `requirements.txt`, junto al motor, para que cada
   persona lo instale con `uv tool install`.

Con `paquetes = ["acme"]`, el equipo deja el pack `estandar` y trae toda
su base del propio.

## 3. Elegir el modo de cada proyecto

| Modo | Cuándo conviene |
| --- | --- |
| `privado` | un proyecto de un cliente o ajeno, que no debe versionar las reglas del equipo |
| `compartido` | un proyecto del equipo, donde quien lo clona sin `devkit` o la integración continua deben ver las mismas reglas |

`devkit add` declara `privado` por defecto. El porqué de cada modo y cómo
se cambia figuran en [Modos privado y compartido](../explicacion/modos.md).

## 4. Sumar a las personas

Cada persona sigue
[Sumarse a un equipo y trabajar a diario](sumarse-a-un-equipo.md). Son
cuatro comandos para la máquina y uno más por proyecto clonado.

### Si ya usa Claude Code

`devkit apply global` crea `~/.claude` si aún no existe. Si ya existe,
reemplaza lo que hay bajo las `rutas` de `[global]`, como `rules/core` o
`hooks`, y las claves de `settings.json` que nombra `claves_de_ajustes`.
Mire antes qué cambia:

```bash
devkit plan global
```

El plan nombra cada archivo que se borra y las claves de `settings.json`
que cambian. `apply` copia todo eso, antes de escribir, a
`~/.config/devkit/respaldos/<fecha>/global/`. Desde ahí recupere lo propio
y llévelo a una carpeta que `devkit` no administra, como
`~/.claude/rules/mias/`, según
[Guardar sus preferencias personales](mis-preferencias.md).

## 5. Mantener la versión al día

Dependabot abre un PR en el repositorio de configuración cuando sale una
versión nueva del motor o del pack. Revise su CHANGELOG, deje que la
integración continua corra `check` y fusiónelo. Cada persona la recibe con
los pasos de
[Recibir una versión nueva](sumarse-a-un-equipo.md#5-recibir-una-versión-nueva).

## Problemas frecuentes

| Síntoma | Causa y solución |
| --- | --- |
| `init` termina con «no está vacía» | la carpeta ya tiene archivos; use una carpeta nueva |
| `init` creó la organización con otro nombre | el nombre sale de la carpeta; borre la carpeta, su línea de `machine.toml`, y repita con el nombre correcto |
| `check` falla en la integración continua y no en local | la versión de `requirements.txt` difiere de la instalada; `devkit doctor` da el comando que las iguala |
