---
paths:
  - "**/*.spec.ts"
  - "karma.conf.*"
---

# Pruebas en Angular — herramientas

DIRECTIVA: la herramienta de cada tipo de `tech/testing.md` en una
aplicación Angular, probando lo que ve y hace la persona.

## Estándares de referencia

- angular.dev, *Testing* · Angular Material, *Component harnesses*
- Testing Library: probar como lo usa la persona

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Leer propiedades privadas del componente | el DOM renderizado o el harness |
| `By.css('.mat-mdc-button')` | harness de Material o rol y texto visible |
| `HttpClient` real o un servicio mockeado a mano | `provideHttpClientTesting` y `HttpTestingController` |
| `setTimeout` o `await` sin motivo | `fakeAsync` con `tick`, o `fixture.whenStable()` |
| Spec que solo comprueba `toBeTruthy()` | una aserción de comportamiento |

## Reglas

1. **Spec junto al archivo.** `x.component.spec.ts` al lado de
   `x.component.ts`; el `describe` nombra la pantalla y cada `it`, el
   comportamiento.
2. **Lógica pura aparte.** Formateos, cálculos y validadores se exportan
   como funciones y se prueban sin `TestBed`.
3. **Componente con su red.** Se monta con `TestBed`, se responde la
   petición con `HttpTestingController.expectOne` y se comprueba lo que
   aparece en pantalla. `verify()` al final.
4. **Formularios.** Cada validador tiene un caso que muestra su mensaje
   y uno que deja enviar.
5. **Comandos.** La suite, con
   `npx ng test --watch=false --browsers=ChromeHeadless`; un archivo, con
   `--include <ruta del spec>`.
