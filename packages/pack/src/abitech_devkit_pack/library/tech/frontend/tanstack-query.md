---
paths:
  - "**/api.ts"
  - "**/query-client.ts"
  - "src/**/use-*.ts"
  - "**/*{Page,Dialog,Sheet,Tab,Panel}.tsx"
---

# TanStack Query (datos del servidor)

DIRECTIVA: el dato del servidor vive en la caché de consultas, con una
clave que dice de quién es y se invalida al mutar; la pantalla lo lee de
ahí y nunca lo copia.

## Estándares de referencia

- TanStack Query v5 docs, *Query Keys*, *Query Invalidation*,
  *Effective React Query Keys* (fábricas de claves)
- Server State vs Client State

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `useEffect` + `useState` para cargar | `useQuery` |
| `queryKey: ['servers']` escrita a mano | la fábrica de claves del módulo |
| `refetch()` tras una mutación | `invalidateQueries` con la clave afectada |
| Guardar la respuesta en `useState` | leerla de la caché |
| `try/catch` en el componente para una mutación | `onError` de la mutación |
| `retry: 3` para todo | `retry` que solo reintenta red caída y `5xx` |
| `staleTime` por omisión sin pensarlo | un valor elegido por dato |

## Reglas

1. **Claves en una fábrica, no en cadenas sueltas.** Cada módulo exporta
   un objeto con una función por consulta. Escrita a mano en dos sitios,
   invalidar una deja la otra obsoleta sin ningún síntoma.

   ```ts
   export const clavesFactura = {
     todas: (cuenta: string | null) => ['facturas', cuenta] as const,
     detalle: (id: string) => ['facturas', 'detalle', id] as const,
   }
   ```

2. **El contexto que cambia el dato va en la clave.** Cuenta,
   organización o idioma actual: sin ellos, cambiar de contexto pinta
   los datos del anterior.
3. **Tras mutar, se invalida.** `refetch()` solo actualiza la pantalla
   que lo pide y deja al resto con la versión vieja. Una mutación que
   afecta a varias claves las invalida desde una sola función del
   módulo.
4. **No se reintenta lo que no cambia al reintentar.** Un `403`, un
   `404` o una validación dan el mismo resultado tres veces y retrasan el
   aviso.
5. **`staleTime` se elige por dato.** Un saldo y una lista no envejecen
   igual; el valor por omisión del proyecto se declara en su cliente de
   consultas.
6. **Cerrar sesión vacía la caché** (`queryClient.clear()`), no solo el
   token: en un equipo compartido los datos de la sesión anterior siguen
   en memoria.
