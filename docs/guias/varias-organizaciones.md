# Trabajar con varias organizaciones

Para quien trabaja para más de una empresa o cliente, o lleva sus
proyectos personales aparte de los de su empleador. Al terminar, cada
proyecto recibe desde la misma máquina las reglas de su organización.

Los ejemplos usan `acme` como organización principal y `cliente` como
adicional. Cámbielos por los suyos.

1. [Sumar la otra organización](#sumar-la-otra-organización)
2. [Dar de alta un proyecto en una organización](#dar-de-alta-un-proyecto-en-una-organización)
3. [Aplicar las reglas](#aplicar-las-reglas)

## Cómo se reparten las reglas

- La primera organización que anota la máquina es la principal. Las que
  se suman después son adicionales.
- Cada proyecto recibe la base, la biblioteca, los perfiles y los packs de
  su organización, igual que en su integración continua. Un proyecto
  compartido de una no recibe nada del `global/` de la otra.
- `~/.claude` es uno solo por máquina y reúne la base de todas. Ante un
  mismo archivo gana la principal, con sus packs.
- Ningún repositorio de configuración nombra a otro.

!!! warning "Lo global llega a todas"

    Una regla personal de la base llega también a las sesiones de los
    proyectos de la otra organización. No entra en su git, pero Claude
    Code la lee.

<div class="dk-etapa" markdown>

## Sumar la otra organización

Al terminar este paso, su máquina conocerá las dos organizaciones.

Si su repositorio de configuración ya existe, clónelo y anótelo:

```bash hl_lines="1 2"
git clone <url> ~/dev/cliente-devkit-config
devkit join ~/dev/cliente-devkit-config
```

Debería ver:

```text
join: esta máquina suma la organización cliente (~/dev/cliente-devkit-config) junto a la principal, ~/dev/acme-devkit-config (en ~/.config/devkit/machine.toml).
Luego traiga la configuración con `devkit apply global` y `devkit apply <proyecto>`.
```

Si no existe, créelo. `init` lo anota igual que `join`:

```bash
devkit init ~/dev/cliente-devkit-config
```

Debería ver la creación y, al final, la misma línea `join` con su consejo:

```text
init: ~/dev/cliente-devkit-config lleva devkit.toml, la plantilla de proyecto, la CI, CODEOWNERS y el README.
Packs declarados en paquetes: estandar.
Faltan la licencia, quien aprueba en .github/CODEOWNERS, el primer commit y el remoto en GitHub.
join: esta máquina suma la organización cliente (~/dev/cliente-devkit-config) junto a la principal, ~/dev/acme-devkit-config (en ~/.config/devkit/machine.toml).
Luego traiga la configuración con `devkit apply global` y `devkit apply <proyecto>`.
```

El nombre de la organización es el de la carpeta sin `-devkit-config`.
[machine.toml](../referencia/machine-toml.md) guarda la principal en
`central` y la nueva en `[organizaciones]`. La principal no cambia; para
cambiarla se edita ese archivo a mano.

</div>

<div class="dk-etapa" markdown>

## Dar de alta un proyecto en una organización

Al terminar este paso, el proyecto quedará declarado en el `devkit.toml`
de `cliente`.

```bash
devkit add ~/dev/portal --organizacion cliente
```

Debería ver:

```text
add: portal queda en ~/dev/cliente-devkit-config/devkit.toml, con extends ["python-cli"].
```

- Sin la opción, `add` pregunta en una terminal, por número o nombre.
  Fuera de ella termina con error, lista las organizaciones y no escribe
  nada.
- El perfil, `--mas` y la detección salen de la biblioteca, los perfiles
  y los packs de esa organización. `devkit detect` acepta la misma opción.
- Un proyecto que la organización ya declaró se suma con
  `devkit add <ruta del proyecto>`, sin más opciones.

</div>

<div class="dk-etapa" markdown>

## Aplicar las reglas

Al terminar este paso, cada proyecto tendrá las reglas de su organización.

```bash
devkit apply
devkit status
```

Los proyectos de las dos organizaciones llegan con el mismo `apply`.
Debería ver:

```text
global: sin diferencias
tienda (privado): sin diferencias
portal (compartido): sin diferencias
```

</div>

## Qué declara cada repositorio

- Toda organización lleva su `[global]` en `devkit.toml`. Sin él, `check`
  da `falta «global»` y los verbos se detienen en sus proyectos, no en los
  de otra.
- `~/.claude` suma las `rutas`, `rutas_personales`, `plugins_personales`
  y los packs de todas.
- Ante un mismo archivo en `~/.claude`, el orden es el `global/` de la
  principal, sus packs, el `global/` de la segunda y sus packs.
- Una skill que solo trae una organización se declara en su repositorio,
  no en el principal.
- La integración continua de cada organización valida su repositorio con
  `devkit --central . check`, como lo ve cada proyecto.

## Problemas frecuentes

| Síntoma | Causa y solución |
| --- | --- |
| `join` termina con «Esta máquina ya tiene la organización» | otra carpeta con el mismo nombre ya está en `[organizaciones]`; edite `machine.toml` |
| `add` termina con error y lista las organizaciones | falta `--organizacion`; agréguela |
| `add` se detiene con `--organizacion` | el proyecto ya está declarado en otra organización; su declaración se edita en el `devkit.toml` de esa |

## Siguiente paso

- [Guardar sus preferencias](mis-preferencias.md), con una regla personal
  en su propia organización.
- [machine.toml](../referencia/machine-toml.md), con la tabla
  `[organizaciones]`.
