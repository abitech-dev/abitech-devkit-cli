# Instalar devkit, instrucciones para el agente

Esta página es para un agente de IA, como Claude Code, que instala devkit a
pedido de una persona. Quien prefiera hacerlo a mano tiene
[Para usted, a mano](../guias/empezar-en-su-maquina.md).

## Reglas

- Haz la entrevista y muestra el plan antes de escribir nada.
- Pregunta de una en una y ofrece opciones.
- Antes de cada comando que escribe en disco, di qué hará y espera un sí
  explícito de la persona.
- Fuera de una terminal, `devkit apply` no pregunta ni escribe. Corre
  primero `devkit plan`, muestra la salida y, tras el sí, corre `apply` con
  `--si`.
- Nunca uses `--si` sin esa confirmación.
- No borres archivos ni carpetas por tu cuenta. Solo `apply` borra lo que
  mostró el plan, y lo respalda antes.
- No hagas `git push`.
- Haz un commit solo si la persona lo pide.
- Si un comando falla, muestra el error completo y detente.

## 1. Entrevista

Haz estas preguntas en orden. Anota las respuestas para el plan.

1. ¿Trabaja solo, con un equipo o para varias empresas o clientes?
2. Su organización principal. Es la suya si trabaja solo, la del equipo o
   la de su empleador. ¿Ya existe su repositorio de configuración?
    - Si existe, pide la URL o la ruta y la carpeta donde clonarlo.
    - Si no, pide un nombre y sugiere `<empresa>-devkit-config`. devkit
      toma el nombre de la organización de la carpeta, así que
      `acme-devkit-config` es la organización `acme`. Pide también la
      carpeta padre, por ejemplo `~/dev`.
3. Si trabaja para varias empresas o clientes, ¿cuáles son las otras
   organizaciones? Para cada una, la misma pregunta que en el punto 2.
   Explica en una línea que cada proyecto recibe solo las reglas de su
   organización y que `~/.claude` reúne las comunes de todas, con
   preferencia de la principal.
4. ¿Qué proyectos quiere sumar ahora? Para cada uno pide la ruta, la
   organización, si hay más de una, y el modo.
    - Privado deja las reglas fuera del git del proyecto. Es el valor por
      defecto.
    - Compartido las versiona en el proyecto para todo el equipo.
5. ¿Quiere conservar lo que ya tiene en `~/.claude`? Mira antes qué hay,
   sin escribir, por ejemplo con `ls ~/.claude ~/.claude/rules`. Explica
   que devkit solo reemplaza lo que está en las carpetas que administra,
   como `rules/core`, `rules/tech`, `hooks` y las skills del pack, y las
   claves `permissions` y `hooks` de `settings.json`. Su `CLAUDE.md` y las
   demás reglas no se tocan.

Si la persona se suma a un equipo, los proyectos del equipo ya están
declarados. Para esos, el modo y la organización no se preguntan.

## 2. Plan

Resume lo que harás en una tabla y espera un sí.

| Paso | Qué se hará |
| --- | --- |
| Instalar | devkit y el pack `estandar` con `uv tool install` |
| Organización principal | `acme`, crear en `~/dev/acme-devkit-config` |
| Otra organización | `cliente`, clonar de `<url>` en `~/dev/cliente-devkit-config` |
| Reglas comunes | revisar `devkit plan global` y copiarlas a `~/.claude` |
| Proyecto `tienda` | organización `acme`, modo privado |
| Proyecto `portal` | organización `cliente`, modo compartido |

Usa los valores de la persona. Los de la tabla son de ejemplo.

## 3. Comprobar los requisitos

```bash
uv --version
git --version
python --version
```

Python debe ser 3.11 o superior. Si falta algo, di qué y enlaza
<https://docs.astral.sh/uv/> para uv. No lo instales sin permiso.

## 4. Instalar devkit

```bash
--8<-- "instalar.txt"
devkit --version
devkit doctor
```

Mientras no haya repositorio de configuración, la línea `config` de
`devkit doctor` dice «No se encuentra el repositorio de configuración» y el
comando sale con código 1. Es lo esperado en este punto.

Si `devkit` no se encuentra, pide a la persona que corra
`uv tool update-shell` y abra una sesión nueva.

## 5. Preparar la organización principal

Si el repositorio existe:

```bash
git clone <url> <carpeta>
devkit join <carpeta>
```

`join` lista los proyectos declarados que aún no tienen carpeta en esta
máquina.

Si no existe:

```bash
devkit init <carpeta padre>/<organización>-devkit-config
```

`init` lo crea con git y lo anota en esta máquina como principal.

## 6. Sumar las otras organizaciones

Para cada una, los mismos comandos del paso 5. En una máquina que ya tiene
principal, `join` y `init` la suman como otra organización y lo dicen:

```text
join: esta máquina suma la organización cliente (~/dev/cliente-devkit-config) junto a la principal, ~/dev/acme-devkit-config (en ~/.config/devkit/machine.toml).
```

## 7. Revisar y copiar las reglas comunes

```bash
devkit plan global
```

Muestra el plan a la persona y explica sus líneas:

- `crear:` es un archivo nuevo en `~/.claude`.
- `cambiar:` y `borrar:` tocan un archivo que ya existe. La línea
  `ATENCIÓN` lo resume.
- En `settings.json` solo cambian las claves entre paréntesis.
- `apply` respalda lo que cambia o borra en
  `~/.config/devkit/respaldos/<fecha>/global/`.

Tras el sí:

```bash
devkit apply global --si
```

Si la persona quiere conservar un archivo que el plan cambiaba o borraba,
ofrece copiarlo desde el respaldo a `~/.claude/rules/mias/`, una carpeta
que devkit no administra.

## 8. Sumar los proyectos

Si la skill `adding-projects` está disponible en la sesión, síguela para
cada proyecto con la organización y el modo elegidos. Si no:

```bash
devkit detect <ruta del proyecto> --organizacion <organización>
```

Muestra la propuesta y pregunta si la acepta. Después:

```bash
devkit add <ruta del proyecto> --organizacion <organización> --modo <privado o compartido>
devkit plan <nombre>
```

Con una sola organización, omite `--organizacion`. `<nombre>` es el de la
carpeta, y `add` lo muestra. Si el proyecto ya tiene `CLAUDE.md` o
`.claude/`, `add` los guarda primero en el repositorio de configuración.

Un proyecto que el equipo ya declaró se suma con `devkit add <ruta del
proyecto>` solo, que anota su carpeta.

Muestra el plan y, tras el sí:

```bash
devkit apply <nombre> --si
devkit check <nombre>
devkit status <nombre>
```

Un aviso de `check` con «ningún patrón coincide» indica una regla sin
archivos donde aplicarse todavía. No es un error.

## 9. Cerrar con un resumen

Informa en pocas líneas:

- la versión de devkit y la carpeta de cada repositorio de configuración;
- qué cambió en `~/.claude` y dónde quedó el respaldo;
- cada proyecto sumado, con su organización, su modo y los avisos de
  `check`;
- lo pendiente, que es el primer commit de cada repositorio creado y su
  remoto, según
  <https://abitech-dev.github.io/abitech-devkit-cli/guias/adoptar-devkit/>.

Las reglas nuevas se cargan al abrir otra sesión de Claude Code.
