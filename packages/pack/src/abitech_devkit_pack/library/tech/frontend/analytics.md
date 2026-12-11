---
paths:
  - "src/layouts/**"
  - "src/components/**"
  - "src/pages/**"
  - "astro.config.*"
  - "resources/views/**"
  - "resources/js/**"
---

# Analítica y conversión (CRO)

DIRECTIVA: se mide lo necesario para decidir, sin cookies ni datos
personales, y medir no hace más lenta ni inestable la página.

## Estándares de referencia

- Ley 29733 de Protección de Datos Personales (Perú) y su reglamento,
  DS 016-2024-JUS
- RGPD (Reglamento UE 2016/679) · Directiva ePrivacy, art. 5.3
- Umami y Plausible: *Track events*

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Analítica con cookies y banner por costumbre | Umami o Plausible, sin cookies ni huella persistente |
| Script de analítica síncrono | `<script defer>` |
| ID del sitio o URL del script en el código | variables de entorno públicas; sin ellas no se pinta el script |
| `onclick` o un script por botón para medir | atributo del proveedor en el elemento (`data-umami-event="cv-descargar"`) |
| Tag manager síncrono en `<head>` | sin tag manager; si el cliente lo exige, asíncrono y tras el consentimiento (decisión del cliente) |
| A/B en el cliente que oculta la página y la cambia | variante decidida en el servidor o en el borde |
| Correo, nombre o texto libre en un evento | nombre del catálogo y propiedades sin datos personales |

## Reglas

1. **Carga condicionada.** El layout pinta el script solo si existen sus
   variables de entorno. Desarrollo y pruebas no las tienen, así no
   ensucian los datos. El script se limita al dominio de producción
   (`data-domains` en Umami).
2. **Catálogo de eventos.** Cada conversión (contacto, descarga,
   suscripción) tiene un evento `objeto-accion` en kebab-case. El
   catálogo vive en un solo sitio del proyecto y los atributos lo citan.
3. **Costo cero en la página.** El script no entra en el presupuesto
   crítico de `tech/performance.md`. Su origen exacto va en `script-src`
   y `connect-src` de la CSP (`tech/web-security.md`).
4. **Datos personales.** Una cookie no esencial, una IP completa o un
   identificador de persona exigen consentimiento previo, informado y
   revocable (Ley 29733 y RGPD), y la política de privacidad que lo
   declara. En Perú, el banco de datos se inscribe ante la Autoridad
   Nacional de Protección de Datos Personales.
5. **Experimentos.**
   - La variante se asigna en el servidor o en el borde y llega en el
     HTML: sin parpadeo ni CLS. Si la asignación se guarda en una cookie,
     aplica la regla 4.
   - Hipótesis, métrica principal y tamaño de muestra se fijan antes de
     empezar; dura semanas completas y no se corta al ver un resultado.
