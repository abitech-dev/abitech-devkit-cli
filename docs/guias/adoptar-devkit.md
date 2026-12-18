# Adoptar devkit en una organización

Para quien lleva devkit a su equipo. Cubre el repositorio de la
organización, cómo tomar las reglas comunes, la llegada de cada
desarrollador y las preferencias personales que devkit respeta.

!!! note "Requisitos"

    - [uv](https://docs.astral.sh/uv/), git y una cuenta de GitHub o de
      otro servidor de git para el equipo.
    - Haber seguido el [tutorial](../tutoriales/primera-organizacion.md)
      ayuda a reconocer cada paso.

## 1. Crear el repositorio de la organización

```bash
uv tool install abitechdev-devkit --with abitechdev-devkit-pack
devkit init ~/dev/acme-devkit-config
```

Luego:

1. Agregue `LICENSE` con la licencia que elija la organización y nómbrela
   en la sección «Licencia» del README.
2. Haga el primer commit y súbalo a un repositorio privado de la
   organización.
3. Agregue `CODEOWNERS` con quien aprueba los cambios de las reglas.

La CI que trae el repositorio corre `devkit --central . check` en cada PR.

## 2. Elegir cómo se toman las reglas comunes

| Camino | Cuándo conviene | Cómo |
| --- | --- | --- |
| Usar el pack tal cual | las reglas de abitech sirven como están | nada: `paquetes = ["abitech"]` ya viene en `devkit.toml` |
| Reemplazar algunas reglas | unas pocas reglas no encajan, como el idioma | la misma ruta en `global/` del repositorio |
| Publicar un pack propio | muchas reglas propias, o varios repositorios las comparten | un paquete de Python declarado antes de `abitech` en `paquetes` |

### Reemplazar una regla

Una regla en `global/` con la misma ruta que una del pack la reemplaza.
Las demás reglas del pack siguen llegando, con sus actualizaciones.

```text title="Estructura"
acme-devkit-config/
  global/rules/core/04-language-standards.md
```

`devkit plan global` muestra el cambio antes de aplicarlo.

### Publicar un pack propio

1. Cree el pack según [Crear un pack de contenido](crear-un-pack.md).
2. Declárelo antes de `abitech`. El primero de la lista gana:

    ```toml
    paquetes = ["acme", "abitech"]
    ```

3. Fije su versión en `requirements.txt`, junto al motor, para que cada
   desarrollador lo instale con `uv tool install`.

Con `paquetes = ["acme"]`, la organización deja el pack de abitech y
trae toda su base del propio.

## 3. Sumar a cada desarrollador

Cada persona clona el repositorio e instala la versión fijada:

```bash
git clone <url del repositorio> acme-devkit-config
uv tool install abitechdev-devkit --with-requirements acme-devkit-config/requirements.txt
devkit join acme-devkit-config
devkit apply global
```

Después, en la carpeta de cada proyecto que tenga clonado, corre
`devkit add`, que anota esa carpeta en `~/.config/devkit/machine.toml`,
y lo trae con `devkit apply <proyecto>`. Si la carpeta se llama distinto
que el proyecto, se indica con `--nombre`:

```bash
cd ~/dev/mi-app
devkit add
devkit apply mi-app
```

Un proyecto que aún no figura en la configuración se da de alta desde su
carpeta. `devkit detect` propone las reglas de su stack y `devkit add` lo
declara y anota su carpeta. En Claude Code, al abrir sesión en un
repositorio sin configuración, el hook de inicio sugiere pedir al agente
«agrega este proyecto a devkit», y la skill `adding-projects` conduce el
alta. Luego el cambio del repositorio de configuración se sube en un PR.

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
`~/.config/devkit/respaldos/<fecha>/global/`. Desde ahí recupere lo
propio y llévelo a una carpeta que devkit no administra, como
`~/.claude/rules/personal/`.

## 4. Trabajar para varias organizaciones

Quien trabaja para otra organización clona su repositorio y vuelve a
correr `join`:

```bash
devkit join otra-devkit-config
```

```text title="Salida"
join: esta máquina suma la organización otra (<carpeta>/otra-devkit-config) junto a <carpeta>/acme-devkit-config (en <carpeta>/machine.toml).
```

El primero sigue como principal. Los proyectos de las dos llegan con el
mismo `devkit apply`, y ninguno de los dos repositorios nombra al otro.

- Cada proyecto recibe la base, la biblioteca, los perfiles y los packs
  de su organización, igual que en su CI. Un proyecto compartido de una no
  recibe nada del `global/` de la otra.
- `~/.claude` es uno solo por máquina y reúne las bases de las dos. Ante
  un mismo archivo gana la principal.

Para dar de alta un proyecto nuevo, indique en qué organización se
declara. Sin la opción, `add` lo pregunta en una terminal y, fuera de
ella, sale con 2 y lista las organizaciones:

```bash
cd ~/dev/mi-blog
devkit add --organizacion personal
```

El nombre es el de la carpeta sin `-devkit-config`, como lo anotó `join`
en `[organizaciones]` de `machine.toml`.

## 5. Respetar las preferencias personales

| Dónde | Qué guarda | Qué hace devkit |
| --- | --- | --- |
| `~/.claude/CLAUDE.md` | las preferencias de la persona en todo proyecto | no lo toca, porque no figura en `rutas` |
| `CLAUDE.local.md` del proyecto | notas de la persona en ese proyecto | escribe solo entre `<!-- devkit:inicio -->` y `<!-- devkit:fin -->`, y conserva lo demás |
| `rutas_personales` en `[global]` | skills de la organización que no salen de `~/.claude` | no las copia a los proyectos compartidos |
| `plugins_personales` en `[global]` | plugins de Claude Code que no son del equipo | no los copia a los proyectos compartidos |

## 6. Mantener la versión al día

Dependabot abre un PR cuando sale una versión nueva del motor o del pack.
Tras fusionarlo, cada desarrollador la instala y revisa qué cambió:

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

## Problemas frecuentes

| Síntoma | Causa y solución |
| --- | --- |
| `init` termina con «no está vacía» | la carpeta ya tiene archivos; use una carpeta nueva |
| `join` termina con «Esta máquina ya tiene la organización» | otra carpeta con el mismo nombre ya está en `[organizaciones]`; edite `machine.toml` |
| `apply <proyecto>` dice «no tiene destino en esta máquina» | falta anotar su carpeta; corra `devkit add` en ella |
| `pull` se detiene con un pack instalado desde PyPI | el pack se edita en su repositorio, instalado con `--with-editable` |
