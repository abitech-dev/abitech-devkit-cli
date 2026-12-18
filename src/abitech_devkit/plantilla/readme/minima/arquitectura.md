1. Las reglas comunes se guardan en `global/` y las de cada proyecto en
   `projects/<proyecto>/`. Cambian por PR.
2. `devkit apply` las copia a la carpeta global del agente y a la del
   proyecto. `paquetes` en `devkit.toml` suma, si los nombra, los packs de
   reglas instalados.
