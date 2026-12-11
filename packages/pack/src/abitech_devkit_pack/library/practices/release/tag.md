---
paths:
  - ".github/workflows/**"
---

# Publicar: con etiqueta

DIRECTIVA: una etiqueta SemVer sobre un commit de `main` publica en `prod`
la imagen ya probada; crearla es la aprobación.

## Estándares de referencia

- Semantic Versioning 2.0 · Humble y Farley, *Continuous Delivery*

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Etiqueta sobre una rama de trabajo | rechazarla si `git merge-base --is-ancestor HEAD origin/main` falla |
| Recompilar para `prod` | buscar `arbol-$(git rev-parse HEAD^{tree})` y promoverla |
| Reutilizar o mover una etiqueta | una nueva, `v1.4.1` |

## Reglas

1. **Disparo.** `deploy-prod.yml` corre en `push` de etiquetas `v*` y a
   mano; su `concurrency` no cancela el que corre.
2. **Pasos.** Exigir el commit de `main`, buscar la imagen por la huella
   del árbol, construirla solo si falta (con `ci` antes), promoverla a
   `:prod` y esperar la versión nueva.
3. **Volver atrás.** Correr `deploy-prod.yml` a mano sobre la etiqueta
   anterior; la imagen sigue en el registro.
4. **Cuándo conviene.** Repositorio privado sin revisores en sus
   *Environments* (plan Free) o equipo que quiere versiones con número.
   - Bien: `git tag v1.4.0 && git push origin v1.4.0`.
