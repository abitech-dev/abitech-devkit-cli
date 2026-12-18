---
paths:
  - "**/*"
---

# 00. Regla de ejemplo

Esta regla muestra dónde van las reglas comunes de la organización.
Cada archivo de `global/` que nombra `rutas` en `devkit.toml` llega a
`~/.claude/` con `devkit apply global`. El frontmatter `paths` dice con qué
archivos la carga Claude Code. Reemplácela por una regla propia y cambie su
ruta en `rutas`. Lo de un solo proyecto va en `projects/<proyecto>/`.
