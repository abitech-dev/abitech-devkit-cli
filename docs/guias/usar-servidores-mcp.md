# Usar servidores MCP

Para quien quiere que Claude Code consulte la base, los registros o la
aplicación de un proyecto sin copiar comandos. Al terminar, el proyecto
tendrá en `.mcp.json` los servidores que eligió su repositorio de
configuración, y cada integrante del equipo los recibirá con `apply`.

Requiere un proyecto ya sumado, según
[Para usted, a mano](empezar-en-su-maquina.md). Solo Claude Code lee
`.mcp.json`; el adaptador `agents-md` no recibe servidores.

## Qué escribe devkit

| Caso | Qué hace `apply` |
| --- | --- |
| Servidor elegido | lo escribe en `mcpServers` de `.mcp.json` |
| Servidor que el proyecto agregó por su cuenta | lo deja como está |
| Servidor que devkit escribió y ya no se elige | lo quita; si no queda ninguno, borra el archivo |
| Proyecto privado | excluye `/.mcp.json` de git en `.git/info/exclude` |
| Proyecto privado con `.mcp.json` versionado | no lo toca y avisa |
| Proyecto compartido | escribe el archivo para que se versione |

`devkit.lock` recuerda qué servidores escribió devkit, así que uno con el
mismo nombre que el proyecto creó a mano no se quita.

<div class="dk-etapa" markdown>

## Elegir un servidor

Al terminar este paso, `devkit plan` mostrará que va a crear `.mcp.json`.

El pack trae `laravel-boost`, que necesita `laravel/boost` instalado en el
proyecto (`composer require laravel/boost --dev`). En la tabla del
proyecto de su `devkit.toml`, sume el servidor a `mas`:

```toml title="devkit.toml (fragmento)" hl_lines="4"
[proyectos.mi-app]
modo = "privado"
extends = ["laravel-inertia-vue"]
mas = ["laravel-boost"]
```

```bash
devkit plan mi-app
```

Entre los cambios debería ver:

```text
  cambiar: .git/info/exclude
  crear: .mcp.json
```

</div>

<div class="dk-etapa" markdown>

## Aplicar y aprobar

Al terminar este paso, Claude Code verá el servidor en el proyecto.

```bash
devkit apply mi-app
```

El resumen lo informa:

```text
mi-app: 1 archivo aplicado; biblioteca copiada (9 cambios); servidores MCP (1 cambio); …
```

Compruébelo desde la carpeta del proyecto:

```bash
claude mcp get laravel-boost
```

Debería ver:

```text
laravel-boost:
  Scope: Project config (shared via .mcp.json)
  Status: ⏸ Pending approval (run `claude` here and approve when asked)
```

Claude Code pide aprobar cada servidor del proyecto la primera vez que se
abre una sesión en esa carpeta.

</div>

<div class="dk-etapa" markdown>

## Definir un servidor propio

Al terminar este paso, su organización tendrá un servidor que cualquier
proyecto puede elegir.

Cree `library/mcp/<nombre>.json` en su repositorio de configuración con la
forma de una entrada de `mcpServers`. Un servidor del central con el mismo
nombre que uno del pack lo reemplaza.

```json title="library/mcp/base-de-lectura.json"
{
  "command": "npx",
  "args": ["-y", "@modelcontextprotocol/server-postgres", "${DATABASE_URL_LECTURA}"]
}
```

Los secretos van como `${VARIABLE}`, que Claude Code toma del entorno de
cada persona. `devkit check` rechaza una clave de `env` o `headers` con
nombre de secreto y valor escrito, y una URL con usuario y clave.

```bash
devkit check
```

Luego elíjalo con `mas = ["base-de-lectura"]` o en la lista `mcp` de un
perfil, según [devkit.toml](../referencia/devkit-toml.md#perfiles).

</div>

## Problemas frecuentes

| Síntoma | Qué hacer |
| --- | --- |
| `status` dice `servidor MCP distinto` | alguien editó el servidor en `.mcp.json`; `apply` lo devuelve a la versión de la biblioteca. El cambio que deba quedar va a `library/mcp/` |
| `status` dice `servidor MCP retirado` | el servidor ya no se elige; `apply` lo quita |
| `ATENCIÓN: .mcp.json está versionado en un proyecto privado` | el equipo del proyecto ya versiona ese archivo; páselo a modo compartido o deje el servidor fuera de devkit |
| El servidor no conecta en la sesión | su comando no arranca en esa máquina, como `php artisan boost:mcp` sin `laravel/boost` instalado; pruébelo a mano en la carpeta del proyecto |
