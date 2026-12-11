---
paths:
  - "bruno/**"
  - "**/*.bru"
  - "contrato/openapi.json"
---

# Colecciones de API en Bruno

DIRECTIVA: la colección cubre el contrato de la API endpoint por endpoint,
valida cada respuesta y no guarda un solo secreto ni dato real; un script
lo comprueba en la CI.

## Estándares de referencia

- Bruno: colecciones, ambientes, `vars:secret`, `assert`, `tests`, CLI
- OpenAPI 3 · Postman Collection v2.1 (export) · Keep a Changelog
- OWASP API Security Top 10 · core/05

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| URL o dominio literal | `{{API_URL}}` del ambiente |
| Contraseña o token en `vars` o en un ejemplo | `vars:secret` y el script del login |
| `Authorization` en cada petición | `auth: inherit` desde `collection.bru` |
| Solo el código de estado | `assert` más prueba de contrato en `tests` |
| Correo, DNI o RUC de una persona real | `@ejemplo.pe`, DNI `45678912`, RUC `20123456789` |
| Ambiente de producción en la colección | DEV y QA; producción, por decisión de producto |
| Endpoint escrito de memoria | el contrato `contrato/openapi.json` |

## Reglas

1. **Estructura.** `bruno/` con `bruno.json`, `collection.bru`,
   `environments/` y una carpeta por módulo con su `folder.bru`. Un `.bru`
   por endpoint, nombrado con la acción en español («Listar bancos»),
   igual a `meta.name` y con `meta.seq` correlativo en su carpeta.
2. **Contrato.** `contrato/openapi.json` sale de la API, no se edita a
   mano. Cada operación tiene exactamente una petición y ninguna petición
   queda fuera del contrato; `tools/verificar_coleccion.py` lo comprueba.
   Un cambio de la API trae el contrato nuevo y sus peticiones en el
   mismo PR.
3. **Petición.**
   - Ids como parámetro de ruta (`/api/banks/:id` con `params:path`),
     con el nombre que les da la API.
   - Parámetros de consulta opcionales desactivados (`~nombre`).
   - `auth: inherit` si pide sesión; `auth: none` si es pública.
4. **Validación.**
   - `assert` del estado que devuelve el código, no el que supone el
     OpenAPI (un `NoContent()` es 204).
   - Respuesta JSON: `tests` con tipo de contenido, forma y los campos
     que nunca llegan nulos.
   - Tiempo de respuesta, una sola vez en `collection.bru`.
5. **Autenticación.** El login guarda `TOKEN` (y su renovación) con
   `bru.setVar` en `script:post-response`; ninguna otra petición lo pide.
6. **Documentación.** Bloque `docs` con permiso, política de límite, si
   escribe datos, curl, campos del cuerpo y respuesta de ejemplo. Lo común
   a toda la API vive en `docs/respuestas.md`, no en cada petición.
7. **Humo.** Carpeta `Smoke` de solo lectura y encadenada (login y
   consultas clave), segura en QA, que corre con `bru run` y JUnit.
8. **CI.**
   - En cada PR: `verificar_coleccion.py`, pruebas de `tools/` y export
     a Postman como artefacto.
   - El humo contra QA, a mano, con credenciales en secretos del
     environment de GitHub.
9. **Postman.** Se genera con `tools/exportar_postman.py` en `dist/`,
   fuera de git, con los secretos vacíos. Nunca se mantiene a mano.
10. **Repositorio.** Nombre `[empresa]-[producto]-collection` (`core/01`);
    `CLAUDE.md` y `.claude/` fuera de su git (proyecto privado).
