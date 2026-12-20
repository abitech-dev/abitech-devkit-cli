# machine.toml

Para consultar las claves de `machine.toml`, el archivo con lo que cambia
de una máquina a otra. Al terminar, sabrá qué guarda cada clave y en qué
orden se busca el repositorio principal.

`machine.toml` nunca se versiona en un repositorio de configuración. Lo
escriben `join`, `init` y `add`.

## Ubicación

`$XDG_CONFIG_HOME/devkit/machine.toml`; sin la variable,
`~/.config/devkit/machine.toml`. En Windows, `~` es la carpeta del
usuario. Sin el archivo, ningún proyecto tiene carpeta en esta máquina y
la base va al `destino` de `[global]` de `devkit.toml`.

## Ejemplo

```toml
central = "~/dev/acme-devkit-config"
espejos = ["//wsl.localhost/Ubuntu/home/persona/.claude"]

[organizaciones]
cliente = "~/dev/cliente-devkit-config"

[destinos]
global = "~/.claude"
mi-proyecto = "~/dev/mi-proyecto"
```

## Claves

| Clave | Tipo | Qué es |
| --- | --- | --- |
| `central` | ruta | repositorio de configuración principal de esta máquina; lo escribe `devkit join`. En el texto del sitio se dice «repositorio principal» |
| `espejos` | lista de rutas | otras carpetas globales que reciben la misma base; desde Windows, la `~/.claude` de WSL recibe así las mismas reglas |
| `organizaciones` | tabla nombre → ruta | dónde está cada organización además de la principal; la suma `devkit join`, y su nombre es el que pide `add --organizacion`. No puede repetir el de la principal. Ver [Varias organizaciones](../guias/varias-organizaciones.md) |
| `destinos` | tabla nombre → ruta | carpeta de cada proyecto, que anota `devkit add`; `global` pisa el `destino` de `[global]` |

## Reglas

- Un proyecto sin línea en `[destinos]` se omite en esta máquina.
- `espejos`, `[organizaciones]` y la carpeta de un proyecto solo valen
  aquí; en un `devkit.toml` son un error.
- Un nombre de `[destinos]` que no es `global` ni un proyecto de alguna
  organización de la máquina se informa y se ignora.
- `apply` y `status` recorren los `espejos`; `save` no los lee.
- Una ruta de Windows va con barras `/` (`"C:/dev/mi-proyecto"`) o entre
  comillas simples. Entre comillas dobles, `\` abre una secuencia de
  escape y el archivo no se lee; el error dice la línea y la columna.
- El archivo puede llevar BOM, como el UTF-8 que escribe PowerShell 5.1.

## Orden de búsqueda del repositorio principal

1. La opción `--central`.
2. La variable `DEVKIT_CENTRAL`.
3. La clave `central`.
4. La carpeta actual y sus padres, hasta una cuyo `devkit.toml` tenga
   `[global]`.

Una ruta de los pasos 1 a 3 que no es un repositorio de configuración con
`[global]` es error, y no se sigue buscando.
