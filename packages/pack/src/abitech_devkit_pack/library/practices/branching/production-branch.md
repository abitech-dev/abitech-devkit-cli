---
paths:
  - ".github/workflows/**"
---

# Ramas: rama de producción

DIRECTIVA: `develop` reúne el trabajo y arma la imagen; `main` es lo
publicado y recibe esa misma imagen sin volver a armarla.

## Estándares de referencia

- GitLab, *GitLab flow* (variante de rama de producción)
- *The Twelve-Factor App*, «Config» · Conventional Branch

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Recompilar al unir a `main` | promover la imagen de `develop` por la huella del árbol |
| Arreglo directo en `main` | `hotfix/*` → `develop` → `main` |
| Rama `staging` | un ambiente `uat` con imagen promovida, si hace falta |

## Reglas

1. **Ramas.** `feature/*` y `fix/*` → `develop` → `main`, cada paso por
   PR. Lo urgente, `hotfix/*` hacia `develop` y luego a `main`.
2. **`develop` prueba y arma.** Corre `ci` y publica la imagen con la
   huella del árbol.
3. **`main` publica.** Un push a `main` despliega en `prod` la imagen ya
   armada; si falta, corre `ci` y la arma.
4. **Cuándo conviene.** Sitio o servicio sin cliente que apruebe, donde
   basta ver en git qué está publicado.
