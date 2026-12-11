---
paths:
  - "**/*.vue"
  - "resources/js/**"
  - "src/**/*.{js,ts,jsx,tsx,vue,svelte}"
---

# Vue 3 (frontend)

DIRECTIVA: Composition API con `<script setup>`; cada pieza vive donde
la importan.

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Options API, mixins | `<script setup>` y composables `useX()` |
| `document.querySelector`, `addEventListener` | template refs y `@evento` |
| Mutar props | `emit` + `v-model` |
| `setTimeout` para esperar el render | `nextTick()` o `watch` |
| Estado en `window` o en una variable de módulo | composable con `provide`/`inject` o store |
| Clases armadas por concatenación | `:class` con objeto o arreglo |
| Componente de una sola vista en el kit | junto a su vista (`Partials/`) |

## Reglas

1. **Componentes.** `defineProps` y `defineEmits` tipados. Con secciones
   repetidas o más de ~300 líneas, se extraen subcomponentes.
2. **Dónde vive lo decide quién lo importa.**
   - El kit (directorio de componentes compartidos) es lo que sirve a
     cualquier pantalla. Lo que entiende una sola vista vive junto a
     ella.
   - La frontera es el número de consumidores, no el tamaño. Con dos
     módulos sube al kit; con uno, baja con él. Se mide antes de mover.
   - Un import cruzado entre módulos delata una pieza mal puesta. Sube
     al kit, o vive con su dueño y el otro la hospeda.
   - Dos excepciones. Lo que monta el layout es kit aunque lo importe
     solo el chasis. La infraestructura genérica (renderer por schema,
     visor, motor de tablas) es kit con un solo consumidor si su contrato
     no nombra el dominio; si sus props hablan de «acta», es un parcial.
3. **Reactividad.** Derivados con `computed`, sin duplicar estado que ya
   está en props o en el servidor. `watch` solo para efectos, con
   debounce si dispara red. Limpieza en `onUnmounted`.
4. **`:key` con ID de negocio**, nunca el índice en listas que se
   filtran o reordenan.
5. **Estilos.** Tailwind y el kit del proyecto; CSS propio solo `scoped`
   y justificado.
6. **Rendimiento.** Import dinámico de librerías pesadas (gráficos, firma,
   escáner) y de páginas poco usadas. Listas largas, paginadas.
7. **Inventario.** Antes de crear un componente o composable se busca en
   el inventario del proyecto (ubicación en su `CLAUDE.md` o en
   `project/`); al crearlo o cambiar su API, se registra en el mismo
   cambio.
