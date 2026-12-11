---
paths:
  - "**/*.blade.php"
  - "resources/views/**"
  - "public/js/**"
---

# Blade y JS (backoffice)

DIRECTIVA: Blade renderiza el shell; los datos operativos viajan por la
API JSON del propio proyecto. Los PDF y los correos son la excepción:
dompdf y los clientes de correo exigen estilos en línea.

## Tabla anti-vanilla

| Prohibido                        | Usar                                 |
| -------------------------------- | ------------------------------------ |
| HTML duplicado entre vistas      | componente Blade `<x-...>` / partial |
| Lógica de negocio en `@php`      | controlador/servicio                 |
| JS suelto al final del body      | `@push('scripts')` + `@stack`        |
| Helpers JS copiados entre vistas | módulo compartido único              |
| CDN con versión flotante         | versión fijada + SRI, o bundle Vite  |
| `onclick=` inline                | listeners en el script de la página  |
| Estilos inline / hex suelto      | utilidades del sistema de diseño     |

## Reglas

1. **Vistas.**
   - Una vista por pantalla (`<modulo>/index|create|edit|show`); layout
     único con `@yield`/`@stack`.
   - Vista > ~300 líneas: extraer componentes o partials.
   - Textos de UI en español; la plantilla solo pinta.

2. **Componentes.**
   - Reutilizables en `resources/views/components/` según la convención
     del proyecto; props explícitas.
   - Formularios con los componentes compartidos de formulario.

3. **JS de página.**
   - Por página en `@push('scripts')`; utilidades compartidas en un
     solo módulo, nunca copiadas.
   - HTTP con el helper del proyecto; errores al manejador global de la
     página (modal/toast), prohibido `alert()`.

4. **Seguridad de plantilla.**
   - `{!! !!}` solo con contenido saneado.
   - CSRF en toda mutación; tokens solo desde `<meta>` del layout.

5. **Rendimiento.**
   - Assets por Vite (versionado y cache-busting); librerías pesadas
     solo en las vistas que las usan (`@push('head')`).
