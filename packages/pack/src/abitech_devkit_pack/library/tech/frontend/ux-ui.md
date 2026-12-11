---
paths:
  - "**/*.astro"
  - "**/*.vue"
  - "**/*.tsx"
  - "**/*.jsx"
  - "**/*.svelte"
  - "resources/js/**"
---

# UX/UI — jerarquía, carga e interacción

DIRECTIVA: cada bloque responde primero lo que la persona vino a ver,
sin saltos de layout ni dudas de si el sistema la escuchó.

## Estándares de referencia

- Nielsen, *10 Usability Heuristics* · Yablonski, *Laws of UX* (Hick,
  Miller, Jakob, proximidad)
- Wathan y Schoger, *Refactoring UI* (jerarquía) · Tufte, proporción
  entre dato y tinta
- WCAG 2.2, criterios 1.4.10 (reflujo) y 1.4.13 (contenido al pasar el
  puntero)

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Spinner global / pantalla en blanco | esqueleto con la forma del dato |
| Botón clickeable durante la petición | botón deshabilitado con carga |
| Contenedor que crece al llegar la data | `min-height` desde el inicio |
| Lista plana donde todo pesa igual | un dato principal y el resto subordinado |
| Raya entre cada par de etiqueta y valor | espacio; la raya, entre filas de una tabla |
| Detalle que solo aparece al pasar el puntero | visible en nivel de apoyo, o `<details>` |
| Toast para un bloqueo que la persona debe corregir | aviso fijo junto a la acción, también en una ventana |
| La misma palabra en etiquetas vecinas | la etiqueta dice lo que distingue al dato |
| Degradado, sombra o icono en recuadro de adorno | superficie del kit; el icono, si informa |
| Paleta, fuente o componente ajeno al kit | tokens y kit del proyecto |

## Reglas

1. **Dato principal.** Antes del código se nombra la respuesta que la
   persona busca en el bloque. Va primero, con el mayor tamaño y peso,
   al menos dos pasos de la escala sobre su etiqueta. Un bloque, un
   dato principal.

2. **Tres niveles.** Principal, secundario y apoyo. Tamaño, peso y
   color cambian juntos; un cuarto nivel se funde con otro.

3. **Grupos por papel.** Resultado, contexto (de dónde salen los datos)
   y detalle (las filas). Entre grupos va al menos el doble del espacio
   que dentro de uno, y un grupo lleva hasta siete datos.

4. **Espacio y superficie antes que rayas.** Hasta dos superficies
   anidadas. La raya queda para las filas de una tabla y para separar
   el resultado de lo que lo explica.

5. **Cifras.** `tabular-nums`, a la derecha en columnas, con los mismos
   decimales por columna y espacio duro entre símbolo y monto.

6. **Cálculo a la vista.** Una cifra derivada muestra su operación en
   el nivel de apoyo, con el nombre de cada operando sobre los números.
   Lo que no hace falta para decidir se pliega con un control que
   funciona al tocar.

7. **Estado junto al dato.** El aviso va donde nace, con icono y texto,
   y dice la consecuencia y qué hacer. La acción que lo resuelve queda
   al lado.

8. **Sobriedad.** Una pantalla de trabajo es compacta y se parece al
   resto del producto. Lo que no informa se quita.

9. **Botones con estado.** Con la prop de carga del kit: deshabilitado,
   micro-loader y texto sustituido. El ancho no cambia: si el botón se
   encoge, arrastra el layout. Un solo componente de botón del kit lo
   resuelve para todos.

10. **Esqueletos** que imitan la estructura final de la pantalla.

11. **Cero CLS.** Dimensiones reservadas desde la carga; el reemplazo
    no desplaza ningún nodo. Presupuesto en móvil de gama baja con red
    lenta, el de «Rendimiento web» de `tech/testing.md`. Fuentes
    típicas: listas que llegan por la API, imágenes sin dimensiones y
    toasts que empujan contenido.

12. **Errores 422 por campo**, nunca como toast; la política de cada
    código la fija la regla del cliente HTTP.

13. **Captura revisada.** Una pantalla nueva o cambiada se captura en
    celular y laptop, en cada tema y en cada estado (vacío, normal y
    error), y se revisa contra estas reglas antes de entregar. Con los
    ojos entrecerrados se distingue el dato principal.
