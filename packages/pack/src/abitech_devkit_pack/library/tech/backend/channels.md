---
paths:
  - "**/consumers.py"
  - "**/routing.py"
  - "**/middleware.py"
  - "**/asgi.py"
  - "**/tests/test_consumers.py"
---

# Django Channels (WebSocket)

DIRECTIVA: el consumer comprueba quién es antes de aceptar y nunca bloquea
el bucle de eventos, porque un bloqueo congela todas las conexiones del
proceso.

## Estándares de referencia

- Channels docs: *Consumers*, *Database access*, *Testing*
- asgiref: `sync_to_async`, `thread_sensitive` · RFC 6455 (códigos de
  cierre) · Fail closed

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `accept()` antes de autenticar | leer `scope['user']`, comprobar y luego `accept()` |
| ORM síncrono en un método `async` | `database_sync_to_async` o `sync_to_async` |
| Red en el hilo compartido de `sync_to_async` | `thread_sensitive=False`, solo sin ORM dentro |
| Llamada bloqueante en el bucle de eventos | librería asíncrona o `sync_to_async` |
| `bytes.decode()` por cada lectura | `codecs.getincrementaldecoder('utf-8')('replace')` |
| `while True` sin salida | cortar en la lectura vacía (EOF) y al cerrar el canal |
| Acumular el flujo sin techo | tope fijo y nada persistido sin filtrar |
| Cierre sin código | código `4xxx` con significado propio |
| `TestCase` para probar un consumer | `TransactionTestCase` |

## Reglas

1. **Autenticar antes de aceptar.** El token viaja en la query porque el
   navegador no admite cabeceras en el handshake; por eso es corto y en
   producción va siempre por `wss://`.
2. **Autenticado no es autorizado.** El consumer pregunta además si puede
   usar ese recurso concreto, con la misma función que usa la API; nunca
   una copia propia de la regla.
3. **Códigos de cierre.** El cliente distingue el motivo por el código,
   no por el texto. Cada código `4xxx` se declara una vez como constante.
4. **Hilos de `sync_to_async`.** Por defecto (`thread_sensitive=True`)
   todas las llamadas comparten un hilo, en orden.
   - Es lo correcto para el ORM: Django exige un hilo por conexión a la
     base.
   - Es lo incorrecto para la red: una llamada que espera a una máquina
     remota detiene a todas las demás conexiones.
   - Antes de poner `thread_sensitive=False` se comprueba que dentro no
     hay ni una consulta; el ORM desde otro hilo falla de formas
     difíciles de reproducir.
5. **El bucle de lectura termina.** Sale en la lectura vacía, al cerrarse
   el canal y al cancelarse la tarea. Sin eso la conexión queda viva para
   siempre y el proceso gira consumiendo CPU.
6. **Decodificación incremental.** Un carácter multibyte puede partirse
   entre dos lecturas; el decodificador incremental lo recompone.
7. **CORS no protege el WebSocket.** El handshake no pasa por la política
   de orígenes; la puerta es la autenticación del middleware.
8. **Pruebas asíncronas.** `TransactionTestCase` con `WebsocketCommunicator`
   y su `timeout`: con `TestCase` el código async no ve los datos creados
   en la transacción y la prueba falla sin explicación.
