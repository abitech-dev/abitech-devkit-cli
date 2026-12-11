---
paths:
  - ".github/workflows/**"
---

# Ambientes: `local`, `dev`, `uat` y `prod`

DIRECTIVA: cada persona prueba en su `local`, el equipo ve junto lo
terminado en `dev`, el negocio aprueba en `uat` y `prod` recibe la misma
imagen.

## Estándares de referencia

- *The Twelve-Factor App*, «Config» · ISO/IEC 27001:2022 A.8.31
- PCI DSS 4.0, 6.5.3–6.5.5 (sin tarjetas reales fuera de `prod`)

## Reglas

1. **Nombres.** `local`, `dev`, `uat` y `prod`, iguales en `APP_ENV`, en
   el *Environment* de GitHub y en la etiqueta de imagen.
   - Mal: `dev` para la PC de cada persona, `staging`, `prd`.
   - Bien: `dev` es el servidor del equipo; la PC es `local`.
2. **Archivos.** `.env.example` para `local` y uno por ambiente desplegado:
   `.env.dev.example`, `.env.uat.example`, `.env.prod.example`.
3. **Promoción.** La imagen de `dev` pasa a `uat` y luego a `prod` sin
   recompilar.
4. **Cuándo conviene.** Varias personas necesitan ver juntas lo terminado
   antes de que el negocio lo pruebe.
