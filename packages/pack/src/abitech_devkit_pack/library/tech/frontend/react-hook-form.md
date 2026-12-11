---
paths:
  - "**/*Form*.tsx"
  - "**/*Dialog.tsx"
  - "**/*Field.tsx"
  - "**/form.ts"
---

# React Hook Form + Zod 4 (formularios)

DIRECTIVA: el esquema del cliente avisa antes de la vuelta al servidor;
no sustituye a la validación del backend, que es la única que manda.

## Estándares de referencia

- React Hook Form docs, *useForm* · Zod 4 docs,
  *Migration guide*

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `useState` por cada campo | `useForm` |
| Validar a mano en el `onSubmit` | `zodResolver(esquema)` |
| `z.string().email()`, `.url()`, `.uuid()` (obsoletos en Zod 4) | `z.email()`, `z.url()`, `z.uuid()` |
| Mensaje de error por omisión en inglés | mensaje propio en el esquema |
| `disabled` sin decir por qué | texto o `aria-describedby` con el motivo |
| Botón de envío sin estado de espera | `isSubmitting` o `isPending` |
| `required` solo en el atributo HTML | el esquema, más el atributo |

## Reglas

1. **El esquema vive junto al formulario,** no en un archivo de esquemas
   compartido. Reutilizado en dos formularios acaba con campos opcionales
   para contentar a los dos y deja de validar.
2. **Los mensajes del esquema dicen qué hacer,** en el idioma de la
   interfaz: `'Usa al menos 8 caracteres.'`, no `'String too short'`.
3. **El envío se bloquea mientras está en vuelo.** Un doble clic crea dos
   registros: el backend no distingue las dos peticiones.
