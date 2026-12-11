---
paths:
  - "**/*.cs"
  - "**/*.csproj"
---

# ASP.NET Core y EF Core (backend)

DIRECTIVA: el servidor decide y valida todo antes de escribir; la regla
de negocio vive en una clase que se prueba sin HTTP ni base.

## Estándares de referencia

- Microsoft docs, *ASP.NET Core fundamentals* y *EF Core performance*
- .NET coding conventions · C# nullable reference types
- OWASP ASVS nivel 2 (los controles de `core/05` en .NET)

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Regla de negocio escrita dentro de la acción | método estático o servicio en `Services/`, llamado por la acción |
| Validar después de `SaveChangesAsync` o `CommitAsync` | validar y derivar todo antes de abrir la transacción |
| `FromSqlRaw` o `ExecuteSqlRaw` con texto concatenado | `FromSqlInterpolated`, `ExecuteSqlInterpolated` o LINQ |
| Entidad recibida o devuelta tal cual | DTO de entrada y de salida, mapeados |
| `.Result`, `.Wait()`, `async void` | `await` de punta a punta; `async Task` |
| Lectura con seguimiento de cambios | `AsNoTracking()` y `Select` de lo que se usa |
| `Include` en bucle o consulta por fila | una consulta con `Include` o proyección |
| `catch (Exception) { }` | `logger.LogError(ex, ...)` con la entidad, o dejarla subir |
| Secreto en `appsettings.json` | variable de entorno o almacén de secretos |

## Reglas

1. **El orden del registro.** Una acción que crea un registro
   valida y deriva todo lo que puede rechazarlo (cuentas, estados,
   límites, listas) antes de abrir la transacción. Tras el `CommitAsync`
   ya no se devuelve un error de negocio. El cliente lo reintentaría y el
   registro a medias quedaría guardado.
2. **Transacción corta.** Abarca solo las escrituras que deben ir juntas.
   Una llamada externa (correo, SUNAT, colas) va después del commit y su
   fallo se registra sin deshacer lo guardado.
3. **Idempotencia.** Un registro de dinero o de correlativo acepta un
   identificador de solicitud y un índice único. El reintento devuelve el
   registro ganador, no un duplicado.
4. **Autorización por acción.** `[Authorize(Policy = "modulo.accion")]`
   o la convención del proyecto en cada acción nueva. El recurso se busca
   filtrado por el usuario o el tenant (anti-IDOR), no solo por su id.
5. **Asignación masiva.** El mapeo de DTO a entidad ignora los campos que
   fija el servidor (estado, montos sellados, responsables, banderas de
   cumplimiento). Se prueba que un campo no permitido se ignora.
6. **Nullable activo.** Lo que puede faltar se declara `T?` y se
   comprueba; el `!` solo con el motivo en un comentario.
7. **Migraciones.** Todo cambio de modelo trae su migración en cada motor
   que soporta el proyecto. La CI comprueba que no queden cambios de
   modelo sin migrar.
8. **Archivos subidos.** Tipo por contenido (firma de bytes), tamaño
   máximo antes de leer el cuerpo y nombre regenerado (`core/05` regla 5).
   El límite se aplica también en el servidor web.
9. **Fechas.** Una sola fuente de hora inyectable o estática del
   proyecto. Ni `DateTime.Now` ni `UtcNow` sueltos en el dominio, porque
   el servidor y la base pueden estar en otra zona.
10. **Puertas.** `dotnet build` sin advertencias nuevas y `dotnet test`
    verdes antes de entregar; `dotnet list package --vulnerable` sin
    hallazgos altos o críticos (`core/05` regla 7).
