---
paths:
  - ".github/workflows/**"
---

# Ramas: trunk-based

DIRECTIVA: `main` es la única rama larga y cada merge llega, con la misma
imagen, al primer ambiente desplegado.

## Estándares de referencia

- DORA, *Trunk-based development* (tres ramas activas o menos, de horas)
- Humble y Farley, *Continuous Delivery* · Conventional Branch

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Rama por ambiente (`develop`, `staging`) | la imagen de `main` promovida |
| Rama que vive semanas | ramas de horas o días |
| Merge a `main` sin la CI en verde | PR con `ci.yml` en verde |

## Reglas

1. **Ramas.** `main` y ramas cortas por PR: `feature/*`, `fix/*`; lo
   urgente, `hotfix/*`, sale de `main` y vuelve a `main`.
2. **Cada merge despliega.** `deploy-<primer ambiente>.yml` corre en
   `push` a `main`: `ci`, imagen y despliegue. Los ambientes, los de la
   práctica `environments/` elegida.
3. **Cuándo no.** Sin pruebas automáticas confiables, un error llega a
   `prod` en horas: elegir `github-flow` o `production-branch`.
