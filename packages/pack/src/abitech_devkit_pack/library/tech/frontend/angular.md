---
paths:
  - "**/*.component.ts"
  - "**/*.component.html"
  - "**/*.service.ts"
  - "**/*.routes.ts"
  - "**/app.config.ts"
  - "angular.json"
---

# Angular (frontend)

DIRECTIVA: componentes standalone con señales y formularios reactivos
tipados; el servidor decide, la pantalla asiste y muestra cada motivo.

## Estándares de referencia

- angular.dev, *Style guide*, *Signals*, *Reactive forms*
- Angular Material, *Component harnesses* · WCAG 2.2 AA

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `NgModule` nuevo, `standalone: false` | componente standalone con `imports` |
| Inyección por constructor en código nuevo | `inject()` |
| `*ngIf`, `*ngFor` | `@if`, `@for (x of xs; track x.id)` |
| `subscribe` dentro de `subscribe` | `switchMap`, `forkJoin` o `toSignal` |
| `subscribe` sin cierre en un componente | `takeUntilDestroyed()` o el pipe `async` |
| `FormGroup` sin tipos, `any` en el valor | `FormGroup<{...}>` o `NonNullableFormBuilder` |
| `HttpClient` dentro del componente | un servicio que devuelve el tipo del contrato |
| `[innerHTML]` con datos del usuario | interpolación; `DomSanitizer` solo con motivo |
| Texto o mensaje en inglés | español (`core/04`), incluidos los del servidor |

## Reglas

1. **Cada error, en su campo.** Un formulario muestra bajo el control el
   mensaje de cada validador que falla, con `mat-error`, al tocar el campo
   o al intentar enviar. Un botón deshabilitado sin motivo visible no
   basta.
2. **El mensaje del servidor llega al usuario.** El rechazo del backend se
   muestra con su texto. La pantalla no lo reemplaza por uno genérico.
3. **Doble envío.** Mientras una mutación está en curso, el botón queda
   deshabilitado y muestra que procesa. El servidor sigue siendo quien
   impide el duplicado.
4. **Estado de pantalla.** Carga, vacío y error se ven distintos. Al
   cambiar de cuenta o cerrar sesión se limpian los datos en memoria y
   las conexiones en vivo del usuario anterior.
5. **Permisos.** Menús y botones se ocultan según los permisos de la
   sesión. Ocultar no autoriza: el servidor valida igual (`core/05`).
6. **Fechas.** Se muestran en la zona del negocio con el formato del
   proyecto; un `Date` del servidor no se reinterpreta como hora local.
7. **Puertas.** `ng build` sin errores ni advertencias nuevas y las
   pruebas de `tech/angular-testing.md` verdes antes de entregar.
