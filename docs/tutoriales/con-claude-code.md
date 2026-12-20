# Empezar con Claude Code

Para quien usa Claude Code y prefiere que él instale devkit. Al terminar,
su máquina y sus proyectos tendrán sus reglas, con su visto bueno en cada
paso.

Abra una sesión de Claude Code en la carpeta de uno de los proyectos que
quiere sumar. Copie en ella este mensaje:

```text
--8<-- "prompt-claude-code.txt"
```

Antes de tocar nada, Claude Code le hace unas preguntas y le muestra el
plan. Después instala devkit, prepara sus repositorios de configuración y
suma sus proyectos, con su confirmación antes de cada cambio.

## Qué le preguntará

- Si trabaja solo, con un equipo o para varias empresas o clientes.
- Si ya existe el repositorio de configuración de su organización
  principal, o qué nombre y carpeta lleva el nuevo. La principal es la suya
  si trabaja solo, la de su equipo o la de su empleador.
- Lo mismo para cada empresa o cliente adicional, cuyas reglas llegan solo
  a sus proyectos. [Varias organizaciones](../guias/varias-organizaciones.md)
  explica cómo se reparten.
- Qué proyectos sumar, de qué organización es cada uno y si sus reglas
  quedan fuera de su git o se versionan.
- Si quiere conservar lo que ya tiene en `~/.claude`.

## Qué hará Claude Code

1. Le muestra el plan completo en una tabla y espera su sí.
2. Comprueba que tiene uv, git y Python.
3. Instala devkit y el pack `estandar` y revisa la instalación con
   `devkit doctor`.
4. Crea o clona cada repositorio de configuración y lo anota en esta
   máquina.
5. Le muestra qué cambiaría en `~/.claude` y lo copia cuando usted
   confirma.
6. Suma cada proyecto, copia sus reglas y las valida.

Claude Code no borra nada que no le haya mostrado antes en el plan, y no
sube nada a un remoto. Lo que `devkit` cambia o borra queda respaldado en
`~/.config/devkit/respaldos/`.

## Siguiente paso

- [Para usted, a mano](../guias/empezar-en-su-maquina.md), con los mismos
  pasos y sus comandos.
- [Trabajar a diario](../guias/trabajar-a-diario.md), cuando ya esté
  instalado.
