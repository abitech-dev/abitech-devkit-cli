# DevKit CLI

Para quien mantiene las instrucciones de agentes de IA de un equipo.
`devkit` guarda reglas, skills y hooks en un repositorio de configuración y copia a
cada destino, la carpeta global del agente y cada proyecto, lo que le
corresponde. Lo editado en un destino vuelve al repositorio con `save`.

![devkit copia del repositorio de configuración a la carpeta global de cada agente y a cada proyecto, y trae de vuelta lo editado allí](diagramas/flujo.svg#only-light)
![devkit copia del repositorio de configuración a la carpeta global de cada agente y a cada proyecto, y trae de vuelta lo editado allí](diagramas/flujo-dark.svg#only-dark)

## Por dónde empezar

| Quiero… | Documento |
| --- | --- |
| Crear la configuración de mi organización | [Crear un repositorio de configuración](tutoriales/primera-organizacion.md) |
| Llevarlo a mi equipo | [Adoptar devkit en una organización](guias/adoptar-devkit.md) |
| Que mis reglas, skills y permisos propios sobrevivan a `apply` | [Guardar mis preferencias personales](guias/mis-preferencias.md) |
| Entender el motor sin el pack, de cero | [Repositorio de configuración a mano](tutoriales/repositorio-a-mano.md) |
| Que Codex, Cursor o Copilot lean las mismas reglas | [Usar AGENTS.md con otros agentes](guias/usar-agents-md.md) |
| Repartir mis reglas y skills como paquete | [Crear un pack de contenido](guias/crear-un-pack.md) |
| Llevar la configuración a otro agente | [Escribir un adaptador](guias/escribir-un-adaptador.md) |
| Comprobar que lo instalado salió de este repositorio | [Verificar una versión](guias/verificar-una-version.md) |
| Consultar un comando o una clave | [Comandos](referencia/comandos.md), [devkit.toml](referencia/devkit-toml.md) y [machine.toml](referencia/machine-toml.md) |
| Saber qué debe declarar un pack o un adaptador | [Contratos](referencia/contratos.md) |
| Entender por qué funciona así | [Arquitectura](explicacion/arquitectura.md) y [modos privado y compartido](explicacion/modos.md) |
| Ver qué se midió y de quién es cada cifra | [Resultados medidos](explicacion/resultados.md) |
| Saber por qué se publica así | [ADR 0002](decisiones/0002-publicar-en-pypi.md) |

## Instalación

```bash
uv tool install abitechdev-devkit
devkit doctor
```

El pack `estandar`, con reglas, skills y perfiles en español, se instala
aparte; sus pasos están en
[packages/pack](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.md).
Los cambios de cada versión figuran en el
[CHANGELOG](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md).
