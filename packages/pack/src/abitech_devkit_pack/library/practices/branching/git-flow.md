---
paths:
  - ".github/workflows/**"
---

# Ramas: Git Flow

DIRECTIVA: `develop` reúne lo terminado, cada versión numerada se prueba en
su rama `release/` y `main` guarda solo lo publicado.

## Estándares de referencia

- V. Driessen, *A successful Git branching model* (2010, con su nota de
  2020) · Semantic Versioning 2.0 · Conventional Branch

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Git Flow en una web que publica seguido | `trunk-based` o `github-flow` |
| `hotfix/*` que vuelve solo a `main` | a `main` y a `develop` |
| Publicar sin número | etiqueta `vX.Y.Z` en el merge a `main` |

## Reglas

1. **Ramas.** `main` y `develop` permanentes; `feature/*` hacia
   `develop`; `release/X.Y` sale de `develop` y entra a `main`;
   `hotfix/*` sale de `main` y vuelve a `main` y a `develop`.
2. **Ambientes.** `develop` en `dev`, `release/X.Y` en `uat` y `main` en
   `prod`.
3. **Versión.** El merge de `release/X.Y` o de `hotfix/*` a `main` lleva
   su etiqueta `vX.Y.Z`.
4. **Cuándo conviene.** Software con versiones numeradas que conviven:
   una app móvil o una librería.
