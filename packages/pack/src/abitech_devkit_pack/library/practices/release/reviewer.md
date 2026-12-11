---
paths:
  - ".github/workflows/**"
---

# Publicar: con revisor

DIRECTIVA: la imagen que pasó por `uat` espera, en el mismo flujo, la
aprobación de un revisor del *Environment* `prod` antes de publicarse.

## Estándares de referencia

- GitHub, *Deployment environments* (*required reviewers*)
- Humble y Farley, *Continuous Delivery* (la misma imagen en cada etapa)

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Rama para retener lo que espera aprobación | el job de `prod` en espera dentro del mismo flujo |
| Revisor que es quien hizo el cambio | *Prevent self-review* activado |
| Revisor en un plan que no lo ofrece | `release/tag` |

## Reglas

1. **Cuándo conviene.** Alguien de fuera del equipo aprueba y el plan da
   revisores: repositorio público, o privado en Team o Enterprise.
