<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagramas/flujo-dark.svg">
  <img alt="devkit toma las reglas de este repositorio y del pack estandar, las copia a la carpeta global y al proyecto, y el agente de IA las lee al abrir" src="docs/diagramas/flujo.svg">
</picture>

1. Las reglas de cada proyecto se guardan aquí y cambian por PR.
2. `devkit apply` las junta con las reglas comunes del
   [pack estandar](https://github.com/abitech-dev/abitech-devkit-cli) y las
   copia a la carpeta global del agente y a la del proyecto.
