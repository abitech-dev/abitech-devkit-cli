---
name: creating-laravel-endpoints
description: Procedimiento para crear o cambiar un endpoint JSON en un proyecto Laravel con Inertia y Vue. Decide permiso y ruta, escribe FormRequest, Policy, Service o Action, JsonResource con allow-list y excepciones de dominio para el 409, lo cubre con las pruebas de seguridad por endpoint, actualiza la documentación de la API y pasa las puertas de calidad. Usar cuando se añada, cambie o revise una ruta de `routes/api.php`, un controlador de API o la forma de una respuesta JSON.
---

# Crear un endpoint de API

Norma: `tech/laravel.md` (reglas 3 rutas y controladores, 4 validación,
5 códigos HTTP y 7 seguridad), `tech/inertia.md` regla 2 (endpoints
agnósticos del cliente),
`core/05-security-baseline.md` y `tech/testing.md`.

Adaptación del proyecto: su `CLAUDE.md` y `.claude/rules/project/`
(forma de la respuesta, códigos de negocio, alta de permisos,
documentación de la API). Prevalecen sobre este procedimiento.

## Flujo

```
- [ ] 1. Leer la adaptación del proyecto
- [ ] 2. Fijar el contrato: verbo, URI, nombre de ruta, códigos
- [ ] 3. Decidir el permiso y declarar la ruta
- [ ] 4. FormRequest
- [ ] 5. Policy
- [ ] 6. Service o Action, con excepciones de dominio
- [ ] 7. Controlador y JsonResource
- [ ] 8. Pruebas
- [ ] 9. Documentación de la API
- [ ] 10. Puertas de calidad
```

## Pasos

1. **Adaptación.** Ubicar en `CLAUDE.md` y `.claude/rules/project/` el
   prefijo y la versión de la API, la envoltura de éxito y error, el
   procedimiento para un permiso nuevo y dónde se documenta la API.
2. **Contrato.** Verbo REST semántico, URI en plural y nombre de ruta
   con punto. Anotar la respuesta de cada caso: 200, 201, 204, 401, 403,
   404, 409 y 422.
3. **Permiso y ruta.**
   - El permiso (`modulo.accion`) lo decide la acción, no el módulo
     donde cuelga la ruta. Si no existe, se crea con el procedimiento
     del proyecto antes de seguir.
   - Ruta en `routes/api.php`, dentro del grupo de su dominio, con el
     middleware `permission:` (o el que declare el proyecto). Nunca por
     rol.
   - Controlador, nunca closure (rompe `route:cache` y no pasa por
     Policy). `throttle` en mutaciones públicas. Route Model Binding.
4. **FormRequest** (`php artisan make:request <Modulo>/<Accion>Request`).
   - `authorize()` delega en la Policy:
     `return $this->user()->can('accion', $modelo);`. Corre antes que
     `rules()`.
   - `rules()` en arreglos (`['required', 'string', 'max:120']`), nunca
     con pipes; `bail` en validaciones pesadas; reglas cruzadas en una
     Custom Rule (`make:rule`).
   - Normalizar en `prepareForValidation()`: recortar, unificar
     mayúsculas, vacío a `null`.
   - Atributos y mensajes en `lang/`. Una clave sin regla desaparece de
     `validated()` sin aviso.
5. **Policy** (`php artisan make:policy <Modelo>Policy --model=<Modelo>`):
   permiso más pertenencia del registro (anti-IDOR). El estado del
   registro no es asunto de la Policy: un 403 por estado oculta la causa.
6. **Service o Action** en `app/Services/`.
   - Sin `Request` ni `Response`; recibe `validated()`, nunca `all()`.
   - Varias tablas: `DB::transaction()` con closure.
   - Estado que no admite la acción: excepción de dominio renderable con
     409 y un código textual estable. Sin `try/catch` mudo ni `abort()`
     con texto.
   - Más de 1–2 s (PDF, correo, API externa): a un Job.
7. **Controlador y recurso.**
   - Controlador anémico: inyecta el Service, lo llama y devuelve el
     recurso. 201 al crear, 204 sin cuerpo.
   - `JsonResource` con allow-list explícita: nunca `parent::toArray()`
     ni el modelo crudo, y nada que el cliente no use. Relaciones con
     `whenLoaded()`. Colecciones paginadas con tope de tamaño.
   - Si una pantalla Vue lo consume, el permiso que la interfaz espeja
     solo decide qué pintar: el control es el middleware y la Policy.
8. **Pruebas** (skill `testing-changes`). Fila «Endpoint nuevo o
   cambiado» de «Qué exige cada cambio» en `tech/testing.md`: regla 5
   completa más el camino feliz.
   - Sin sesión 401; sin permiso 403; recurso ajeno 403/404; campo no
     permitido ignorado; entrada inválida 422 por campo; estado que no
     admite la acción 409; `<script>` y `' OR 1=1 --` vuelven como texto.
   - `assertExactJsonStructure` si lo consume una app nativa o un
     tercero.
   - Partir del archivo modelo que indique el proyecto.
9. **Documentación.** En el mismo cambio, la documentación de la API que
   el proyecto declare en su `CLAUDE.md` o en `.claude/rules/project/`:
   qué hace, permiso, campos,
   códigos y un ejemplo de respuesta real. Si no declara ninguna,
   preguntar antes de crear una.
10. **Puertas.** Las del `CLAUDE.md` del proyecto, completas, con el
    resultado de cada una en cifras.

## Al entregar

- Ruta, permiso y Policy nombrados.
- Casos de la regla 5 cubiertos y los que no aplican, con el motivo.
- Documentación de la API actualizada (ruta del archivo).
