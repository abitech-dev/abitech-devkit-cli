# DevKit CLI

Índice de la documentación, para quien la lee desde el repositorio. El
sitio publicado la ordena en las mismas seis pestañas.

## Índice

| Quiero… | Documento |
| --- | --- |
| Saber qué es y qué instalar | [Inicio](index.md) |
| Elegir cómo empezar | [Empezar](tutoriales/index.md) |
| Que Claude Code lo instale | [Con Claude Code](tutoriales/con-claude-code.md) e [instrucciones para el agente](agentes/instalar.md) |
| Adoptarlo en mi máquina | [Para usted, a mano](guias/empezar-en-su-maquina.md) |
| Llevarlo a mi equipo | [Para su equipo](guias/adoptar-devkit.md) |
| Sumarme a un equipo que ya lo usa | [Sumarse a un equipo](guias/sumarse-a-un-equipo.md) |
| Probarlo sin tocar mi configuración | [Probar en una carpeta aparte](tutoriales/primeros-pasos.md) |
| Ver qué cambió, traer o guardar una regla | [Trabajar a diario](guias/trabajar-a-diario.md) |
| Que mis reglas, skills y permisos propios sobrevivan a `apply` | [Guardar sus preferencias](guias/mis-preferencias.md) |
| Trabajar para más de una organización | [Varias organizaciones](guias/varias-organizaciones.md) |
| Que Codex, Cursor o Copilot lean las mismas reglas | [Usar AGENTS.md](guias/usar-agents-md.md) |
| Que Claude Code consulte la base o los registros del proyecto | [Usar servidores MCP](guias/usar-servidores-mcp.md) |
| Decidir si adoptarlo | [Antes de adoptarlo](explicacion/antes-de-adoptar.md) |
| Conocer el significado de cada término | [Conceptos](explicacion/conceptos.md) |
| Entender de dónde sale cada regla y cómo viaja un cambio | [Cómo funciona](explicacion/arquitectura.md) |
| Elegir entre versionar las reglas o no | [Privado o compartido](explicacion/modos.md) |
| Ver qué se midió y de quién es cada cifra | [Resultados medidos](explicacion/resultados.md) |
| Consultar un comando o una clave | [Comandos](referencia/comandos.md), [devkit.toml](referencia/devkit-toml.md) y [machine.toml](referencia/machine-toml.md) |
| Ver cada regla, skill, hook y perfil del pack | [Contenido del pack](referencia/contenido-del-pack.md) |
| Usar el motor con mis propias reglas, sin pack | [Empezar sin el pack](guias/empezar-sin-el-pack.md) |
| Repartir mis reglas y skills como paquete | [Crear un pack](guias/crear-un-pack.md) |
| Llevar la configuración a otro agente | [Escribir un adaptador](guias/escribir-un-adaptador.md) |
| Saber qué debe declarar un pack o un adaptador | [Contratos](referencia/contratos.md) |
| Comprobar que lo instalado salió de este repositorio | [Verificar una versión](guias/verificar-una-version.md) |
| Saber por qué se publica así | [ADR 0002](decisiones/0002-publicar-en-pypi.md) |

## Un dueño por tema

Cada tema se explica en una sola página. Las demás lo dicen en una línea y
enlazan a su dueña. Un cambio de comportamiento se escribe primero en la
dueña.

| Tema | Página dueña |
| --- | --- |
| Qué es y por qué usarlo | [Inicio](index.md) |
| Comando de instalación | `fragmentos/instalar.txt`, incluido con snippets |
| Prompt para Claude Code | `fragmentos/prompt-claude-code.txt`, incluido con snippets |
| Entrevista y pasos del agente | [instrucciones para el agente](agentes/instalar.md) |
| Definición de cada término | [Conceptos](explicacion/conceptos.md) y `fragmentos/glosario.md` |
| Crear el repositorio, primer `apply global` y primer proyecto | [Para usted, a mano](guias/empezar-en-su-maquina.md) |
| Remoto, CODEOWNERS, PR y Dependabot | [Para su equipo](guias/adoptar-devkit.md) |
| Instalar la versión fijada y anotar proyectos del equipo | [Sumarse a un equipo](guias/sumarse-a-un-equipo.md) |
| Ciclo de `status`, `plan`, `apply` y `save`, y recibir versiones | [Trabajar a diario](guias/trabajar-a-diario.md) |
| Qué escribe en la máquina, retiro, costo, madurez y cuándo no conviene | [Antes de adoptarlo](explicacion/antes-de-adoptar.md) |
| Conservar lo propio en `~/.claude` | [Guardar sus preferencias](guias/mis-preferencias.md) |
| Qué trae el pack y cómo cambiar una pieza | [Contenido del pack](referencia/contenido-del-pack.md) |
| Publicar un pack propio | [Crear un pack](guias/crear-un-pack.md) |
| Modos privado y compartido | [Privado o compartido](explicacion/modos.md) |
| Varias organizaciones | [Varias organizaciones](guias/varias-organizaciones.md) |
| Qué recibe cada agente | [Usar AGENTS.md](guias/usar-agents-md.md) |
| Por qué copia en lugar de enlazar | [Cómo funciona](explicacion/arquitectura.md) |
| Comportamiento exacto de cada verbo y códigos de salida | [Comandos](referencia/comandos.md) |
| Claves de configuración | [devkit.toml](referencia/devkit-toml.md) y [machine.toml](referencia/machine-toml.md) |
| Presupuesto de contexto y cifras | [Resultados medidos](explicacion/resultados.md) |
| Cadena de suministro | [Verificar una versión](guias/verificar-una-version.md) |
| Contratos de packs y adaptadores | [Contratos](referencia/contratos.md) |
| Con qué está hecho | `CONTRIBUTING.md` |

Los diagramas de `diagramas/` se generan con el plugin `diagram-design`;
cada SVG tiene al lado el HTML del que sale.
