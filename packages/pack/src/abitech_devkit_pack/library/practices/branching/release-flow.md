---
paths:
  - ".github/workflows/**"
---

# Ramas: Release Flow

DIRECTIVA: el trabajo va a `main` como en trunk-based, y al cerrar cada
sprint se corta una rama `releases/` con lo que pasa a producción.

## Estándares de referencia

- Microsoft, *How Microsoft develops with DevOps* · DORA

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Arreglo hecho primero en `releases/` | `hotfix/*` → `main` y luego `cherry-pick` a `releases/` |
| Publicar a todos de una vez | por etapas: pocos servidores y luego el resto |
| Release Flow en un equipo chico | `trunk-based` |

## Reglas

1. **Ramas.** `feature/*` y `fix/*` hacia `main`; `releases/<sprint>`
   (`releases/M129`) se corta de `main` al cerrar el sprint.
2. **Ambientes.** `main` en `dev`; la rama del sprint va a `prod` por
   etapas, sin `uat`.
3. **Arreglo urgente.** `hotfix/*` entra a `main` y se copia con
   `git cherry-pick` a la rama del sprint vigente.
4. **Cuándo conviene.** Producto con millones de usuarios que publica por
   oleadas.
