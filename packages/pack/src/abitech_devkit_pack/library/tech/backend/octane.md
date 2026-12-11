---
paths:
  - "app/**"
  - "bootstrap/**"
  - "config/octane.php"
---

# Laravel Octane (aplicación residente en memoria)

DIRECTIVA: la aplicación arranca una vez y atiende miles de peticiones;
nada de una petición puede sobrevivir a la siguiente.

## Estándares de referencia

- Laravel docs, *Octane*: «Dependency Injection & Octane», «Managing
  Memory Leaks»

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `Request`, contenedor o `config` inyectados en el constructor de un singleton | resolverlos al usarlos (`request()`, `app()`, `config()`) o un closure |
| Propiedad `static` o variable global que acumula | `Cache::`, Redis o la base de datos, con vencimiento |

## Reglas

1. **Arranque único.** `register()` y `boot()` de los providers corren
   una vez por worker. Lo que dependa del usuario o de la petición va en
   un middleware, un listener o el propio servicio.
2. **Pruebas ciegas.** PHPUnit y Pest no corren bajo Octane, así que una
   fuga de estado entre peticiones solo se ve en revisión. Todo
   `singleton()` nuevo lleva una frase que diga por qué no guarda
   estado.
