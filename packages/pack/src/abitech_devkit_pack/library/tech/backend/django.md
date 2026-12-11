---
paths:
  - "**/models.py"
  - "**/services.py"
  - "**/views.py"
  - "**/admin.py"
  - "**/signals.py"
  - "**/migrations/*.py"
  - "**/management/commands/*.py"
  - "**/settings.py"
  - "**/settings/*.py"
---

# Django (backend)

DIRECTIVA: lo que trae Django antes que Python propio; vistas delgadas,
la lógica que cruza modelos en servicios y el ORM sin consultas de más.

## Estándares de referencia

- Django docs: *Models*, *QuerySets*, *Migrations*, *Settings*
- SOLID (vistas delgadas, servicios de dominio) · Fat models, thin views

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `datetime.now()`, `date.today()` | `timezone.now()`, `timezone.localdate()` |
| `os.environ[...]` disperso por el código | `settings.X`, leído una vez en la configuración |
| SQL crudo sin necesidad | ORM y `QuerySet` |
| `for` sobre un queryset para contar | `.count()`, `.exists()` |
| Consulta dentro de un bucle | `select_related`, `prefetch_related` o `annotate` |
| URL escrita a mano | `reverse()` y `path(name=...)` |
| `hashlib` para contraseñas | `make_password`; cifrado reversible con `Fernet` |
| Cron propio en el servidor | `BaseCommand` en `management/commands/` y un programador |
| Mismo `filter()` repetido en varias vistas | método de un `QuerySet` con `Manager.from_queryset()` |

## Reglas

1. **Modelos.**
   - `related_name` explícito en toda relación; nunca un join a mano
     donde existe la relación.
   - Estados en `TextChoices` o constantes de clase, nunca literales
     sueltos (`Session.STATUS_ACTIVE`, no `'active'`).
   - Lo derivado de la fila es una propiedad (`is_expired`); la vista no
     lo calcula.
   - `db_index=True` en el campo por el que siempre se filtra.
   - `save(update_fields=[...])` cuando se toca un subconjunto conocido.
2. **Sin N+1.** Toda lista lleva `select_related` o `prefetch_related`, y
   las métricas van con `annotate`. Un cálculo por fila que consulta la
   base sube al queryset.
3. **Servicios.** La lógica que cruza modelos vive en `services.py` de su
   app, como funciones de módulo sin estado.
   - Toda escritura que toque más de una tabla va en
     `@transaction.atomic`.
   - Un concepto con efectos (saldo, auditoría) tiene una sola función
     que lo escribe; el resto la llama.
4. **Migraciones.**
   - Generadas con `makemigrations`; a mano solo la migración de datos.
   - Un campo no nulo sobre una tabla con filas va en tres pasos: añadir
     nulo, migrar los datos y alterar a no nulo.
   - Una migración aplicada en otro entorno no se edita; se escribe otra.
5. **Configuración.** Todo secreto sale del entorno y se lee en
   `settings`, sin valor por defecto: si falta `SECRET_KEY`, el arranque
   falla. Los defectos son los seguros (`DEBUG=False`, `ALLOWED_HOSTS`
   acotado).
6. **Comandos.** El trabajo programado o de mantenimiento va en
   `management/commands/`. El que cobra, borra o envía es idempotente:
   repetirlo no duplica el efecto.
7. **Admin.** Un registro de auditoría o de dinero declara
   `has_add_permission`, `has_change_permission` y
   `has_delete_permission` en `False`: un libro mayor editable deja de
   serlo.
8. **Pruebas** según `tech/testing.md`.
