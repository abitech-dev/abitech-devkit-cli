---
paths:
  - "**/serializers.py"
  - "**/views.py"
  - "**/urls.py"
  - "**/permissions.py"
  - "**/pagination.py"
  - "**/throttling.py"
---

# Django REST Framework

DIRECTIVA: el status HTTP dice qué pasó con la petición y el cuerpo lleva
el recurso; el acceso está cerrado salvo lo que se abre a propósito.

## Estándares de referencia

- REST (verbos y status semánticos) · RFC 9110
- Deny by default · OWASP API Security Top 10 (BOLA, exposición de datos)

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `{"success": true, "code": 200}` | status HTTP real y un `code` textual en el error |
| `fields = '__all__'` | lista explícita de campos |
| `queryset = Model.objects.all()` como filtro real | `get_queryset()` filtrado por lo que ve el usuario |
| Lista sin tope | paginación |
| `try/except` en cada método | excepciones de DRF y un manejador global |
| Lógica de negocio en la vista | `services.py` |
| `AllowAny` sin motivo | `IsAuthenticated` por defecto |
| Ruta abierta sin `throttle_classes` | freno por IP y por identidad |
| Comprobar el rol en el serializer | `permissions.py` |
| `HttpResponse` con JSON a mano | `Response` |

## Reglas

1. **Cerrado por defecto.** `DEFAULT_PERMISSION_CLASSES` es
   `IsAuthenticated`. Una vista pública se abre una a una con
   `permission_classes = [AllowAny]` y el motivo en un comentario.
2. **Toda ruta abierta lleva freno.** Por IP, holgado, y por la identidad
   que se ataca (correo, teléfono), estricto: rotar la IP no libera la
   cuenta. El contador vive en una caché compartida (Redis); con caché
   local cada worker lleva el suyo y el límite se multiplica.
3. **El queryset es el control de acceso.** `get_queryset()` filtra por lo
   que el usuario puede ver.
   - Lo que no ve responde `404`, no `403`: revelar que existe ya es una
     fuga.
   - `403` queda para lo que ve pero no puede cambiar.
4. **Permisos en su módulo.** Las preguntas de acceso viven en
   `permissions.py` como funciones con nombre de pregunta (`can_view`,
   `can_manage`). La vista pregunta, no razona.
5. **Serializers.**
   - `fields` siempre explícito: `'__all__'` expone el campo nuevo sin
     que nadie lo decida, también una credencial.
   - Los secretos entran con `write_only` y nunca salen. La respuesta
     dice si existe con un booleano: `api_key` lleva al lado
     `has_api_key = serializers.SerializerMethodField()`.
   - La validación cruzada va en `validate()`; la de un campo, en
     `validate_<campo>()`.
6. **El serializer no consulta.** Un `SerializerMethodField` que toca la
   base multiplica las consultas por las filas. El dato sube al
   `annotate` del queryset y el método lo lee con
   `getattr(obj, 'campo', defecto)`, porque al crear no hay anotación.
7. **Vistas delgadas.** El `ViewSet` resuelve queryset, permisos y
   serializer; lo demás delega en `services.py`. Un método con más de una
   regla de negocio está mal puesto.
8. **Paginación obligatoria** en toda lista de dominio, con un tope de
   `page_size`.
9. **Acciones adicionales** con `@action`, nombradas por el sustantivo del
   recurso (`history`, `members`), no por el verbo.
10. **La auditoría va en la vista.** Lo que registra quién actuó se
    escribe en `perform_create`, `perform_update` o `destroy`, donde está
    el `request` con su usuario e IP; un `signal` no sabe quién fue.
11. **Firmas del framework.** `get_<campo>(self, obj)` y `pk=None` en una
    acción conservan sus nombres; `core/01` no las renombra.
12. **Pruebas.** Con token, `APIClient().force_authenticate(user)`;
    `client.force_login()` deja la sesión de Django y `JWTAuthentication`
    responde `401`. Cada endpoint cubre la regla 5 de `tech/testing.md`.
