---
paths:
  - ".github/workflows/**"
---

# Ambientes: `local`, `uat` y `prod`

DIRECTIVA: cada persona prueba en su `local`, el cliente o el negocio
aprueban en `uat` y `prod` recibe la imagen aprobada.

## Estándares de referencia

- *The Twelve-Factor App*, «Config» · ISO/IEC 27001:2022 A.8.31
- PCI DSS 4.0, 6.5.3–6.5.5 (sin tarjetas reales fuera de `prod`)

## Reglas

1. **Nombres.** `local`, `uat` y `prod`, iguales en `APP_ENV`, en el
   *Environment* de GitHub y en la etiqueta de imagen.
   - Mal: `staging` o `qa` como ambiente, `prd`, `production`.
   - Bien: `APP_ENV=uat`, `environment: uat`, imagen `:uat`.
2. **Archivos.** `.env.example` para `local`, `.env.uat.example` y
   `.env.prod.example`; cada *Environment* con sus propios secretos.
3. **`uat` no es `prod`.** Pasarelas en modo de prueba, correo real solo
   a cuentas del equipo y datos de ejemplo.
4. **Cuándo conviene.** Alguien aprueba antes de publicar y el equipo no
   necesita un servidor compartido aparte.
