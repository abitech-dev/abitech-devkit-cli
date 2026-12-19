# CLAUDE.md

<!-- Plantilla de proyecto nuevo. Los comentarios HTML no llegan al
contexto de Claude: se pueden dejar como guía o borrar. Tope de 200
líneas (core/08). Solo lo que haría equivocarse a Claude en cualquier
sesión; lo de un área va a su regla en .claude/rules/project/. -->

## 1. Proyecto

<!-- Qué es, para quién y el requisito que no se negocia, en 3 a 5
líneas. Idioma del dominio si no es español (core/04). -->

## 2. Comandos

```bash
# servidor de desarrollo
# una prueba con filtro
# build
```

## 3. Puertas de calidad

<!-- Los comandos que deben pasar antes de dar algo por terminado:
formato, análisis estático, pruebas, lint y build, con su criterio
(cero errores, cero avisos). -->

## 4. Lo que sorprende

<!-- Trampas que no se ven leyendo el código y no tienen dueño en una
regla de project/. Una por párrafo: el hecho en negrita y el porqué en
una frase. -->

## 5. Configuración de Claude Code

<!-- Sin rutas de la máquina ni el nombre del repositorio de configuración: un
proyecto compartido es autocontenido (core/06). Eso va en
CLAUDE.local.md, que escribe la sincronización. -->

Las reglas viven en `.claude/rules/`, con `core/` para la base, `tech/`
para las tecnologías y `project/` para lo propio de este repositorio.
Dónde va cada pieza, `core/06`; cómo se escribe, `core/08`.

## 6. Despliegue

<!-- Lo que no se puede olvidar al desplegar y dónde está la guía. -->

## 7. Deuda conocida

| Tema | Estado |
|---|---|
