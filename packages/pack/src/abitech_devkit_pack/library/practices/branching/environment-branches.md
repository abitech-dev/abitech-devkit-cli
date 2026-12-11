---
paths:
  - ".github/workflows/**"
---

# Ramas: una por ambiente

DIRECTIVA: cada ambiente tiene su rama y un cambio avanza uniendo cada
rama con la siguiente, sin saltarse ninguna.

## Estándares de referencia

- GitLab, *GitLab flow* (ramas por ambiente) · Conventional Branch
- ISO/IEC 27001:2022 A.8.31 (separar ambientes; no exige una rama por cada uno)

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Arreglo directo en `main` o en `staging` | `hotfix/*` → `develop` → `staging` → `main` |
| Recompilar en cada rama | promover la imagen por la huella del árbol |
| Saltar un ambiente | un PR por cada paso |

## Reglas

1. **Ramas y ambientes.** `feature/*` y `fix/*` en `local`, `develop` en
   `dev`, `staging` en `uat` y `main` en `prod`.
2. **Avanzar.** Un PR de `develop` a `staging` y otro de `staging` a
   `main`. El merge sin cambios propios deja el mismo árbol, y la imagen
   se promueve por su huella.
3. **Riesgo.** Un commit que entra a una rama y no a las demás las
   desalinea; antes de cada PR, la rama destino no tiene commits que
   falten en la de origen.
4. **Cuándo conviene.** La organización exige ver en git qué hay en cada
   ambiente.
