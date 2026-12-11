---
paths:
  - "**/*Tests.cs"
  - "**/tests/**/*.cs"
  - "**/*.Tests.csproj"
---

# Pruebas en .NET — herramientas

DIRECTIVA: la herramienta de cada tipo de `tech/testing.md` en un
proyecto .NET con xUnit y EF Core, y cómo usarla para que el resultado
sea determinista.

## Estándares de referencia

- xUnit docs · Microsoft docs, *Testing EF Core applications*
- Meszaros, *xUnit Test Patterns* (dobles en el borde)

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `[Fact]` repetido con otro dato | `[Theory]` con `[InlineData]` o `[MemberData]` |
| Nombre `Test1`, `PostReturnsOk` | el comportamiento en una oración (`Sin_cuenta_no_se_registra`) |
| Mock de la clase bajo prueba | dobles solo del borde (correo, colas, reloj, APIs externas) |
| Base de desarrollo o compartida | base en memoria o PostgreSQL de prueba, nueva por prueba |
| `Thread.Sleep`, `Task.Delay` para esperar | reloj falso o el resultado de la tarea |
| Paquete de mocks nuevo sin necesidad | los dobles que el proyecto ya tiene |

## Reglas

1. **Capa más baja que lo demuestra.** Una regla pura se prueba como
   función estática. El flujo de una acción se prueba llamando al
   controlador con su `ControllerContext` y la base de prueba.
2. **Límites del proveedor en memoria.** No ejecuta transacciones reales,
   `ExecuteUpdate`, `ExecuteDelete` ni SQL crudo. Lo que dependa de ellos
   va en una prueba de integración con PostgreSQL. La prueba en memoria
   ignora `TransactionIgnoredWarning` de forma explícita.
3. **Integración marcada.** Las pruebas con base real llevan
   `[Trait("Category", "Integracion")]` y se omiten con un aviso si falta
   la cadena de conexión de prueba, nunca en silencio.
4. **Arrange-Act-Assert.** Un comportamiento por prueba; la aserción mira
   el efecto (filas guardadas, respuesta, correo enviado), no la llamada
   interna.
5. **Rojo antes del arreglo.** Una prueba de error se corre y falla por
   el motivo esperado antes de tocar el código (`core/07`).
6. **Comandos.** Una prueba con
   `dotnet test <proyecto> --filter "FullyQualifiedName~<Clase>"`; la
   suite, con `dotnet test <solución>`.
