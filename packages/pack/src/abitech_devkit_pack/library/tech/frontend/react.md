---
paths:
  - "**/*.tsx"
  - "**/*.jsx"
  - "src/**/use-*.ts"
---

# React 19 (frontend)

DIRECTIVA: el componente pinta; no decide reglas de negocio ni guarda
estado que ya vive en el servidor. `use`, `useSyncExternalStore` y las
acciones de React 19 sustituyen a patrones que antes exigían librerías.

## Estándares de referencia

- react.dev, *Rules of React* (Rules of Hooks) y *You Might Not Need an
  Effect*
- Colocation · Single Source of Truth · Composition over configuration

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `useEffect` para traer datos | `useQuery` (`tech/tanstack-query.md`) |
| `useState` con datos del servidor | la caché de consultas |
| `useEffect` que solo deriva un valor | calcularlo en el render |
| `useContext` | `use(Context)` |
| `<Context.Provider value>` | `<Context value>` |
| Suscribirse a algo externo con `useEffect` | `useSyncExternalStore` |
| `window.location.href = ...` | `useNavigate()` o `<Link>` |
| `<a href>` a una ruta interna | `<Link>` o `<NavLink>` |
| `index` como `key` en una lista mutable | el id del dominio |
| `React.FC<Props>` | `function Componente({ ... }: Props)` |
| `any` en un manejador | el tipo del evento |
| `style={{ ... }}` para lo estático | clases de Tailwind |
| `console.log` de diagnóstico | quitarlo antes de entregar |
| Redux o un store global de conveniencia | consultas, un store externo acotado o props |

## Reglas

1. **El servidor es el dueño de sus datos.** Nada que venga de la API se
   copia a `useState`; la copia se desincroniza en cuanto otra pantalla
   invalida la consulta.
   - `useState` es para lo que solo existe en la pantalla: un diálogo
     abierto, un filtro sin confirmar, un paso del asistente.
2. **Un efecto sincroniza con algo de fuera.** `localStorage`,
   `matchMedia`, un WebSocket o un evento de `window`. Si solo calcula a
   partir de props o estado, ese cálculo va en el cuerpo del componente.
   - Todo efecto que suscribe devuelve su limpieza; sin ella el listener
     se acumula en cada montaje.
3. **Nombres por lo que son.** `ServerFormDialog`, `EmptyState`,
   `OrganizationSwitcher`. `Handler`, `Wrapper` o `Manager` no dicen
   nada.
4. **Un componente, una responsabilidad.** Pantalla, formulario y
   mutación son tres piezas. La fila de una tabla se extrae en cuanto
   tiene condicionales propios.
5. **Cuatro estados en toda pantalla que pide datos.** Cargando (hueso
   con la forma del contenido), error con reintento
   si el fallo lo admite, vacío con la acción que lo resuelve, y datos.
6. **Carga diferida por ruta.** Las áreas privadas y las dependencias
   pesadas entran por `lazy` en el router; quien abre la portada no
   descarga el panel.
7. **Estado compartido sin store global.** Datos del servidor en la caché
   de consultas; sesión y contexto actual en un store externo leído con
   `useSyncExternalStore`; lo demás por props o contexto acotado a su
   rama.
8. **`key` con el id del dominio.** Con el índice, borrar una fila
   reutiliza el estado interno de la siguiente y un campo abierto
   muestra datos de otra fila.
