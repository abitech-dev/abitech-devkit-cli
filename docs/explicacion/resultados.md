# Resultados medidos

Cuánto cambia el trabajo del agente con las reglas que entrega `devkit` y
cuánto contexto ahorra cargarlas por ruta. Para quien decide si adoptarlo.

Medido el 2026-12-15 con `abitechdev-devkit` y `abitechdev-devkit-pack`
0.5.1 sobre Claude Code.

## Resumen

| Medida | Con `devkit` | Sin `devkit` |
| --- | --- | --- |
| Respuestas que cumplen la convención de la regla | **96 %** (287 de 300) | 6 % (17 de 300) |
| Reglas cargadas al tocar un archivo, en bytes | **33 %** | 100 %, un `CLAUDE.md` con todo |
| Tokens de reglas por archivo tocado, mediana | **10,5k** | 30,7k |

## El efecto de cada regla

Una regla de la biblioteca enseña una convención que el modelo no sigue
por sí solo, como `bg-linear-to-r` de Tailwind 4 o `use()` de React 19.
Cada regla trae sus casos en un `<regla>.cases.json`: una tarea corta y
los patrones que la respuesta debe tener o no tener.

- **Método.** Cada caso corre en un proyecto aislado, 5 veces con su regla
  y 5 sin ella, con Claude Haiku. Un caso pasa si cumple en al menos 3 de
  5 con la regla y no lo hace sin ella. El que cumple igual sin la regla
  no prueba nada y se marca «no discrimina».
- **Resultado.** 60 casos de 42 reglas, 600 sesiones. Con la regla
  cumplen 287 de 300 respuestas; sin ella, 17 de 300. Los 60 casos
  distinguen su regla.
- **Casos corregidos.** En la primera corrida, tres casos no distinguían
  su regla. El de `tech/channels` rechazaba `close(code=self.CODIGO)`,
  que es lo que pide la regla. Los dos de `tech/python-package` pedían lo
  que el modelo ya hace sin ella. Se corrigieron y se volvieron a correr
  aparte el mismo día; el total los cuenta con su resultado nuevo.
- **Límite.** Mide si la respuesta sigue la convención, no si el código
  funciona. Un modelo mayor que Haiku sigue más convenciones sin ayuda,
  así que la diferencia puede ser menor con él.

## El costo de contexto

Claude Code carga una regla con `paths` solo al tocar un archivo que
coincide; un `CLAUDE.md` carga entero en toda sesión. `devkit` reparte
las reglas por ruta y cada proyecto lleva solo las de su stack.

- **Método.** En 22 proyectos reales, cada uno con sus muestras en
  `devkit.toml` (89 archivos en total), se suma el tamaño de las reglas
  que cargan al tocar cada muestra. Se compara con el de todas las reglas
  del proyecto y de la base juntas, que es lo que cargaría un solo
  `CLAUDE.md`. Los tokens se estiman a 3,5 caracteres por token.
- **Resultado.** Se carga el 33,1 % de los bytes, un 66,9 % menos. Por
  muestra va del 15 % al 49 %.
- **Límite.** La comparación es conservadora. Sin `devkit`, cada proyecto
  tendría que copiar a mano las reglas de su stack, o cargar la
  biblioteca entera.

## Cómo reproducirlo

Desde una copia de este repositorio, con `uv sync`, el repositorio de configuración indicado
en [machine.toml](../referencia/machine-toml.md) y los proyectos clonados:

```bash
uv run python packages/pack/scripts/medir_contexto.py
cd packages/pack/src/abitech_devkit_pack
uv run python ../../scripts/check_library_cases.py --muestras 5 --modelo haiku
```

El primero tarda alrededor de un minuto y medio. El segundo abre 600
sesiones de Claude Code y tarda alrededor de una hora con 4 en paralelo.
