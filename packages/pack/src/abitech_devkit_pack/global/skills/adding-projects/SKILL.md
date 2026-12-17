---
name: adding-projects
description: Da de alta un proyecto en devkit con el usuario. Detecta su stack, propone perfil, reglas, skills y modo, lo declara con `devkit add`, aplica y valida sus reglas y completa su CLAUDE.md. Usar cuando se pida agregar, sumar o registrar un proyecto en devkit, o cuando el aviso de inicio diga que el repositorio aún no tiene reglas guardadas.
when_to_use: Al sumar a devkit un repositorio que todavía no tiene configuración guardada.
---

# Dar de alta un proyecto

Referencia de los verbos: `devkit <verbo> --help`. Qué es cada pieza de
la entrada (perfil, `mas`, `menos`, modo), en la referencia de devkit.

## Flujo

```
- [ ] 1. devkit status . : si ya figura, no es un alta
- [ ] 2. devkit detect : la propuesta según el catálogo
- [ ] 3. Leer manifiestos, README y estructura: lo que la detección no ve
- [ ] 4. Proponer la entrada y esperar el visto bueno
- [ ] 5. devkit add con lo aprobado; menos, a mano
- [ ] 6. devkit plan y devkit apply --si
- [ ] 7. devkit check : 0 errores
- [ ] 8. Completar el CLAUDE.md y guardarlo con devkit pull
```

**1. Comprobar.** Si `devkit status .` nombra un proyecto, el repositorio
ya está dado de alta: se informa y se termina.

**3. Leer.** La detección solo mira el stack. Falta decidir:

- Reglas o skills de la biblioteca que aplican y no son detectables,
  como las de un flujo de trabajo del equipo.
- Reglas del perfil que no aplican, que van en `menos`.
- Una tecnología sin regla en la biblioteca: se escribe en el proyecto
  con la skill `configuring-ai-setup`.

**4. Proponer** una tabla con nombre, modo, perfil, `mas` y `menos`, y el
motivo de cada pieza que se aparta de `detect`. Nada se escribe sin
visto bueno.

| Modo | Cuándo |
| --- | --- |
| `compartido` | el equipo versiona las instrucciones con el proyecto |
| `privado` | proyecto de un cliente o ajeno que no las adopta |

**5. Declarar.**

```bash
devkit add --perfil <perfil> --mas <pieza> <pieza> --modo <modo>
```

`add` escribe la tabla `[proyectos.<nombre>]` al final de la
configuración de la organización. Si hay `menos`, se agrega en esa tabla
antes de aplicar.

**6. Aplicar.** `devkit plan <nombre>` muestra lo que se copiará;
`devkit apply <nombre> --si` lo copia sin pregunta interactiva.

**8. CLAUDE.md.** `add` copió la plantilla de la organización. Se
completa con lo que el agente no deduce del código: qué es el proyecto,
comandos de las puertas y reglas propias. Luego `devkit pull <nombre>`
lo guarda en el repositorio de configuración.

## Al terminar

- Ramas, ambientes y publicación, con la skill
  `choosing-delivery-strategy`.
- El repositorio de configuración queda con cambios sin commit. El commit
  o el PR (`devkit pull --pr`) se hacen con visto bueno del usuario.
