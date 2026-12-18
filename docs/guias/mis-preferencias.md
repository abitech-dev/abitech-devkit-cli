# Guardar mis preferencias personales

Para quien usa devkit y quiere que sus reglas, skills, permisos y notas
propias sigan ahí después de cada `devkit apply`. Dice dónde va cada cosa
y cómo comprobar que devkit no la toca.

!!! note "Requisitos"

    - devkit instalado y la máquina unida a su organización con
      `devkit join`.
    - `devkit apply global` corrido al menos una vez.

## Dónde va cada cosa

| Qué | Dónde | Qué hace devkit |
| --- | --- | --- |
| Reglas propias para todo proyecto | `~/.claude/rules/<carpeta propia>/`, como `rules/mias/` | no la toca mientras ninguna organización liste esa carpeta en `rutas` |
| Skills propias | `~/.claude/skills/<nombre>/` | no la toca mientras `<nombre>` no figure en `rutas` |
| Preferencias para todo proyecto | `~/.claude/CLAUDE.md` | no lo toca |
| Permisos de un proyecto | `.claude/settings.local.json` del proyecto | conserva sus claves; en un proyecto compartido solo escribe `claudeMdExcludes` y en uno privado solo la quita |
| Notas de un proyecto | `CLAUDE.local.md` del proyecto | escribe solo entre `<!-- devkit:inicio -->` y `<!-- devkit:fin -->` y conserva lo demás |

`rules/core`, `rules/tech`, `hooks` y cada ruta de `[global]` de sus
organizaciones son de devkit. `apply` deja esas carpetas iguales a la
base: lo propio que haya ahí lo respalda en
`~/.config/devkit/respaldos/<fecha>/` y lo borra.

## Sumar una regla propia

1. Cree su carpeta y la regla, con los `paths` a los que aplica:

    ```markdown title="~/.claude/rules/mias/tablas.md"
    ---
    paths:
      - "**/*.md"
    ---

    # Tablas

    Prefiero tablas de pocas columnas.
    ```

2. Compruebe que devkit no la toca:

    ```bash
    devkit plan global
    ```

    ```text title="Salida"
    global: sin cambios
    ```

3. Revise su costo en un proyecto:

    ```bash
    devkit check mi-app
    ```

    Una regla sin `paths` se carga en todas las sesiones, y `check` la
    informa con un `AVISO … sin paths`.

Una skill propia sigue los mismos pasos en `~/.claude/skills/<nombre>/`.

## Una regla personal en su propia organización

Quien lleva sus proyectos personales en una segunda organización, como
`personal` en [Trabajar para varias
organizaciones](adoptar-devkit.md#4-trabajar-para-varias-organizaciones),
puede versionar ahí sus reglas:

```text title="Estructura"
personal-devkit-config/
  global/rules/core/30-mis-gustos.md
```

La regla llega a `~/.claude` y a los proyectos compartidos de `personal`.
Un proyecto compartido de la otra organización no la recibe, porque cada
proyecto copia solo la base de su organización. `devkit plan <proyecto>`
lo muestra antes de escribir.

Para que no llegue a ningún proyecto compartido, ni siquiera a los de
`personal`, póngala en una carpeta propia de `global/` y agréguela a
las listas `rutas` y `rutas_personales` que ya tiene su `[global]`. En
este fragmento, `rules/core` es la ruta que ya estaba:

```toml title="personal-devkit-config/devkit.toml (fragmento)"
[global]
rutas = ["rules/core", "rules/solo-mias"]
rutas_personales = ["rules/solo-mias"]
```

`rutas_personales` también admite skills, y `plugins_personales` deja en
`~/.claude` los plugins de Claude Code que no son del equipo. Ver
[devkit.toml](../referencia/devkit-toml.md#global).

## Problemas frecuentes

| Síntoma | Causa y solución |
| --- | --- |
| `plan global` dice `borrar:` de un archivo suyo | está en una carpeta de devkit; muévalo a una carpeta propia, o recupérelo del respaldo tras `apply` |
| Su carpeta propia empieza a aparecer en `plan global` | una organización sumó esa carpeta a `rutas`; cámbiela de nombre |
| `check` da `AVISO … sin paths` de una regla suya | la regla carga en toda sesión; agregue sus `paths` si no aplica siempre |
