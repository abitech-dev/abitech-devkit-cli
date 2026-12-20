# Guardar sus preferencias personales

Para quien usa devkit y quiere que sus reglas, skills, permisos y notas
propias sigan ahí después de cada `devkit apply`. Al terminar, sabrá dónde
va cada cosa y cómo comprobar que devkit no la toca.

Requiere haber corrido `devkit apply global` al menos una vez.

## Dónde va cada cosa

La clave `rutas`, en la tabla `[global]` del `devkit.toml` de cada
repositorio de configuración, lista las carpetas de `~/.claude` que
administra devkit. Son, por ejemplo, `rules/core`, `rules/tech` y `hooks`. `apply` deja esas carpetas iguales a
la base. Lo propio que haya ahí lo respalda en
`~/.config/devkit/respaldos/<fecha>/` y lo borra.

| Qué | Dónde | Qué hace devkit |
| --- | --- | --- |
| Reglas propias para todo proyecto | `~/.claude/rules/<carpeta propia>/`, como `rules/mias/` | no la toca mientras ninguna organización liste esa carpeta en `rutas` |
| Skills propias | `~/.claude/skills/<nombre>/` | no la toca mientras `<nombre>` no figure en `rutas` |
| Preferencias para todo proyecto | `~/.claude/CLAUDE.md` | no lo toca |
| Permisos de un proyecto | `.claude/settings.local.json` del proyecto | conserva sus claves; en un proyecto [compartido](../explicacion/modos.md) solo escribe `claudeMdExcludes` y en uno privado solo la quita |
| Notas de un proyecto | `CLAUDE.local.md` del proyecto | escribe solo entre `<!-- devkit:inicio -->` y `<!-- devkit:fin -->` y conserva lo demás |

<div class="dk-etapa" markdown>

## Crear una regla propia

Al terminar este paso, tendrá una regla suya en una carpeta que devkit no
administra.

Cree la carpeta y la regla, con los `paths` a los que aplica.

```markdown title="~/.claude/rules/mias/tablas.md"
---
paths:
  - "**/*.md"
---

# Tablas

Prefiero tablas de pocas columnas.
```

Una skill propia sigue los mismos pasos en `~/.claude/skills/<nombre>/`.

</div>

<div class="dk-etapa" markdown>

## Comprobar que devkit no la toca

Al terminar este paso, sabrá que el próximo `apply` no la cambia.

```bash
devkit plan global
```

Debería ver:

```text
global: sin cambios
```

</div>

<div class="dk-etapa" markdown>

## Revisar su costo en un proyecto

Al terminar este paso, sabrá cuánto contexto suma la regla.

Cambie `mi-app` por uno de sus proyectos.

```bash hl_lines="1"
devkit check mi-app
```

Una regla sin `paths` se carga en todas las sesiones. `check` la informa
con un `AVISO … sin paths`.

</div>

## Una regla personal en su propia organización

Quien lleva sus proyectos personales aparte, en una organización como
`personal`, puede versionar ahí sus reglas. Lo explica
[Varias organizaciones](varias-organizaciones.md).

```text title="Estructura"
personal-devkit-config/
  global/rules/core/30-mis-gustos.md
```

- La regla llega a `~/.claude` y a los proyectos compartidos de
  `personal`.
- Un proyecto compartido de la otra organización no la recibe, porque cada
  proyecto copia solo la base de su organización.
- `devkit plan <proyecto>` lo muestra antes de escribir.

??? detalle "Que no llegue a ningún proyecto compartido"

    Póngala en una carpeta propia de `global/` y agréguela a las listas
    `rutas` y `rutas_personales` que ya tiene su `[global]`. En este
    fragmento, `rules/core` es la ruta que ya estaba.

    ```toml title="personal-devkit-config/devkit.toml (fragmento)"
    [global]
    rutas = ["rules/core", "rules/solo-mias"]
    rutas_personales = ["rules/solo-mias"]
    ```

    `rutas_personales` también admite skills. `plugins_personales` deja en
    `~/.claude` los plugins de Claude Code que no son del equipo. Ver
    [devkit.toml](../referencia/devkit-toml.md#global).

## Problemas frecuentes

| Síntoma | Causa y solución |
| --- | --- |
| `plan global` dice `borrar:` de un archivo suyo | está en una carpeta de devkit; muévalo a una carpeta propia, o recupérelo del respaldo tras `apply` |
| Su carpeta propia empieza a aparecer en `plan global` | una organización sumó esa carpeta a `rutas`; cámbiela de nombre |
| `check` da `AVISO … sin paths` de una regla suya | la regla carga en toda sesión; agregue sus `paths` si no aplica siempre |

## Siguiente paso

- [Trabajar a diario](trabajar-a-diario.md), con `status`, `apply` y
  `save`.
- [Varias organizaciones](varias-organizaciones.md), para versionar sus
  reglas personales.
