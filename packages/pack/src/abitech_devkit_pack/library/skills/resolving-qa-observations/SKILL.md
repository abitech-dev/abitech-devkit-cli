---
name: resolving-qa-observations
description: Procedimiento para levantar una observación de una matriz de QA en Excel, una por una y en orden de ID. Lee la fila, la contrasta con el catálogo de reglas de negocio, la reproduce en local con evidencia, la clasifica, escribe la prueba en rojo, aplica el arreglo mínimo, vuelve a reproducir y registra el resultado en la copia de levantamiento. Usar cuando se pida levantar, subsanar, reproducir o revisar una incidencia u observación de QA (INC-n, CP-xxx, bug de ADO) o actualizar la matriz de levantamiento.
---

# Levantar una observación de QA

Norma: `core/07` regla 5 (prueba en rojo antes del arreglo), `core/00`
regla 7 (alcance quirúrgico) y `tech/testing.md`. Rutas de la matriz,
del catálogo y del entorno local: el `CLAUDE.md` del proyecto, que
prevalece.

## Flujo

```
- [ ] 1. Leer la fila completa
- [ ] 2. Contrastar con el catálogo de reglas
- [ ] 3. Reproducir en local, con evidencia
- [ ] 4. Clasificar
- [ ] 5. Prueba en rojo
- [ ] 6. Arreglo mínimo
- [ ] 7. Prueba en verde y puertas
- [ ] 8. Reproducir de nuevo, con evidencia
- [ ] 9. Registrar en la copia de levantamiento
```

## Pasos

1. **Leer la fila.** El orden es el del ID, sin saltar ninguno.
   ```bash
   python <skill>/scripts/leer_observacion.py <matriz.xlsx> INC-1
   ```
   La columna «Nota de análisis» trae lo ya revisado (duplicado, código
   mal citado, sustento que no corresponde).
2. **Contrastar.** El texto que manda es el del catálogo de reglas, no
   el «texto oficial» de la matriz, que puede citar otra regla. Se busca
   la regla por tema y su «Mensaje al usuario», que es el texto exacto
   que debe mostrar el sistema.
3. **Reproducir.** En el entorno local del `CLAUDE.md`, con los pasos de
   la fila. En el navegador se graba la evidencia con Chrome DevTools
   (`screencast_start` y `screencast_stop`, o capturas). Si el defecto
   está en el servidor, se confirma además en la base o en la respuesta
   HTTP. La evidencia va en su carpeta (sección «Evidencias»).
4. **Clasificar.**
   - Defecto, cuando el sistema contradice el catálogo.
   - NO ES ERROR, cuando el sistema cumple el catálogo. Se registra con
     la regla que lo respalda y se pasa a la siguiente.
   - DUPLICADO, cuando otra fila tiene la misma causa. Se corrige una
     vez y se registran las dos.
   - Mejora, cuando el catálogo no lo pide. Se registra y no se programa
     sin aprobación.
5. **Prueba en rojo.** En la capa donde vive el defecto (skill
   `testing-changes`). Se corre y se confirma que falla por el motivo de
   la observación, no por otro.
6. **Arreglo mínimo.** Solo lo que corrige la causa. Lo demás que se vea
   se propone en una línea y no se toca.
7. **Verde y puertas.** La prueba nueva y la suite del área pasan; luego
   las puertas del `CLAUDE.md`.
8. **Reproducir de nuevo.** Los mismos pasos del punto 3, ahora con el
   resultado esperado, grabados como evidencia del levantamiento.
9. **Registrar.** Con el Excel cerrado:
   ```bash
   python <skill>/scripts/registrar_levantamiento.py <copia.xlsx> INC-1 \
     --estado "PENDIENTE DE PUBLICAR" --comentario "<causa y corrección>"
   ```
   El comentario lo lee el cliente. Va en una o dos frases llanas, sin
   rutas, nombres de clase, commits ni ramas.

## Evidencias

Cada observación tiene su carpeta con el ID y un video por toma,
numerado en el orden en que se ve:

```
evidencias/INC-1/
  01-antes.mp4
  02-despues.mp4
```

- **Prefijo.** `01-antes`, `02-despues` y, si hay una mejora, `03-<tema>`.
- **Captura** solo si muestra lo que el video no (otro ancho de pantalla,
  un dato de la base); lleva el prefijo de su video.
- **Video.** La grabación de DevTools sale como MP4 fragmentado sin
  duración y algunos reproductores lo repiten sin fin. Se corrige al
  grabarlo y solo se guarda la copia corregida:
  ```bash
  python <skill>/scripts/fijar_duracion.py <grabado.mp4> evidencias/INC-1/01-antes.mp4
  ```
- **Una toma que se repite** reemplaza el archivo; no quedan intentos
  sueltos fuera de la carpeta.

## Estados

| Estado | Cuándo |
| --- | --- |
| EN CURSO | mientras se trabaja la fila |
| PENDIENTE DE PUBLICAR | corregido y probado en local |
| PUBLICADO | desplegado en el ambiente de QA |
| NO ES ERROR | el sistema cumple el catálogo |
| DUPLICADO | otra fila tiene la misma causa |

El commit se hace solo cuando la persona lo pide (skill
`committing-changes`), en una rama `fix/` según el `CLAUDE.md`.
