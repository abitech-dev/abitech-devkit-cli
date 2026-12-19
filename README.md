<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-oscuro.svg">
    <img alt="DevKit CLI" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/imagenes/logo-claro.svg" height="80">
  </picture>
</p>

<h1 align="center">DevKit CLI</h1>

<p align="center">Sincroniza reglas, skills y hooks de agentes de IA entre un repositorio de configuración y cada proyecto</p>

<p align="center">
  <a href="https://pypi.org/project/abitechdev-devkit/"><img alt="Versión publicada" src="https://img.shields.io/pypi/v/abitechdev-devkit?style=flat&color=1c6ccc&label=versi%C3%B3n"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/actions/workflows/ci.yml"><img alt="Integración continua" src="https://img.shields.io/github/actions/workflow/status/abitech-dev/abitech-devkit-cli/ci.yml?branch=main&style=flat&label=integraci%C3%B3n%20continua"></a>
  <img alt="Python 3.11 a 3.14" src="https://img.shields.io/badge/python-3.11%20a%203.14-3776ab?style=flat&logo=python&logoColor=white">
  <a href="https://scorecard.dev/viewer/?uri=github.com/abitech-dev/abitech-devkit-cli"><img alt="OpenSSF Scorecard" src="https://img.shields.io/ossf-scorecard/github.com/abitech-dev/abitech-devkit-cli?style=flat&label=openssf%20scorecard"></a>
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/LICENSE"><img alt="Licencia Apache 2.0" src="https://img.shields.io/badge/licencia-Apache%202.0-2ea043?style=flat"></a>
</p>

<p align="center">
  <a href="#inicio-rápido">Inicio rápido</a> &nbsp;|&nbsp;
  <a href="#uso">Uso</a> &nbsp;|&nbsp;
  <a href="#documentación">Documentación</a> &nbsp;|&nbsp;
  <a href="https://github.com/abitech-dev/abitech-devkit-cli/blob/main/README.en.md">English</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/diagramas/flujo-dark.svg">
  <img alt="devkit copia del repositorio de configuración a la carpeta global de cada agente y a cada proyecto, y trae de vuelta lo editado allí" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/diagramas/flujo.svg">
</picture>

Un agente de IA solo carga lo que está en su carpeta, así que una regla
enlazada desde fuera nunca llega. `devkit` copia a cada destino, la carpeta
global del agente y cada proyecto, lo que le corresponde, y trae de vuelta lo
que se editó allí.

## Qué resuelve

<table>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/destinos-dark.svg"><img alt="Destinos" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/destinos.svg" width="28"></picture><br><strong>Una fuente, varios destinos</strong><br>La carpeta global de cada agente y cada proyecto reciben solo lo suyo.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/ida-y-vuelta-dark.svg"><img alt="Ida y vuelta" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/ida-y-vuelta.svg" width="28"></picture><br><strong>Ida y vuelta</strong><br><code>save</code> guarda lo editado en un proyecto y <code>status</code> muestra la diferencia antes.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/organizaciones-dark.svg"><img alt="Organizaciones" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/organizaciones.svg" width="28"></picture><br><strong>Una configuración por organización</strong><br>Cada organización guarda la suya en un repositorio propio.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/privado-dark.svg"><img alt="Privado o compartido" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/privado.svg" width="28"></picture><br><strong>Privado o compartido</strong><br>Un proyecto privado queda fuera de su git; uno compartido se versiona.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/costo-dark.svg"><img alt="Costo de contexto" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/costo.svg" width="28"></picture><br><strong>Costo de contexto</strong><br><code>check</code> valida las reglas y mide los tokens que carga cada archivo.
    </td>
    <td width="50%" valign="top">
      <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/agentes-dark.svg"><img alt="Agentes" src="https://raw.githubusercontent.com/abitech-dev/abitech-devkit-cli/main/docs/iconos/agentes.svg" width="28"></picture><br><strong>Claude Code y AGENTS.md</strong><br>Un adaptador por formato; Codex, Cursor, Copilot y otros leen el <code>AGENTS.md</code> y las skills de <code>.agents/</code>.
    </td>
  </tr>
</table>

## Resultados medidos

Cada cifra tiene un dueño. El motor reparte desde una sola fuente 172
copias de 41 reglas de la biblioteca entre 24 proyectos, y `apply` deja
listo un proyecto en unos 2 s. El pack trae reglas con casos que cambian la
respuesta del agente:

| Respuestas que siguen la convención de la regla | Con la regla | Sin la regla |
| --- | --- | --- |
| `claude-haiku-5-5`, 60 casos, 600 sesiones | **98 %** | 5 % |
| `claude-sonnet-5-5`, un caso por regla, 252 sesiones | **94 %** | 18 % |

Claude Code carga las reglas por ruta, y `check` vigila ese presupuesto de
contexto. Son unos 8k tokens fijos y unos 16k al tocar un archivo, con un
tope de 31k.

Medido en Claude Code el 2026-12-19, con casos de 42 de las 48 reglas de la
biblioteca. El commit, el método, los límites y cómo reproducirlo figuran en
[Resultados medidos](https://abitech-dev.github.io/abitech-devkit-cli/explicacion/resultados/).

## Inicio rápido

Una organización nueva crea su repositorio de configuración, con las
reglas comunes del pack `estandar`:

```bash
uv tool install abitechdev-devkit --with abitechdev-devkit-pack
devkit init ~/dev/acme-devkit-config
devkit apply global
```

Quien se suma a una organización que ya lo tiene clona su repositorio:

```bash
git clone <url del repositorio> acme-devkit-config
uv tool install abitechdev-devkit --with-requirements acme-devkit-config/requirements.txt
devkit join acme-devkit-config
devkit apply global
```

El recorrido completo figura en el [tutorial](https://abitech-dev.github.io/abitech-devkit-cli/tutoriales/primera-organizacion/),
y cómo llevarlo a un equipo, en la [guía de adopción](https://abitech-dev.github.io/abitech-devkit-cli/guias/adoptar-devkit/).

## Uso

El ciclo de trabajo, sobre un proyecto o sobre todos:

```bash
devkit status          # qué difiere en cada destino
devkit plan mi-app     # qué escribiría apply
devkit apply mi-app    # copia la versión guardada
devkit save mi-app     # guarda lo editado en el repositorio
```

| Verbo | Para qué |
| --- | --- |
| `status` | diferencias entre el repositorio de configuración y cada destino |
| `plan` | lo que `apply` crearía, cambiaría o borraría |
| `apply` | aplica el plan, tras confirmar o con `--si` |
| `save` | guarda en el repositorio lo editado en el destino, tras confirmar o con `--si` |
| `check` | valida las reglas y mide su costo de contexto |
| `test` | corre los casos de comportamiento de las reglas |
| `doctor` | revisa versiones y rutas de la máquina |
| `init` | crea el repositorio de configuración de una organización |
| `join` | anota en la máquina el repositorio de una organización |
| `detect` | propone las reglas de un proyecto según su stack |
| `add` | declara un proyecto y anota su carpeta en la máquina |

Los cinco primeros actúan sobre `global`, un proyecto o `todo`, que es el valor por
defecto; `test` pide un proyecto y `doctor` no lleva objetivo. El detalle figura en la [referencia de comandos](https://abitech-dev.github.io/abitech-devkit-cli/referencia/comandos/).

### Configuración

| Archivo | Dónde vive | Qué guarda |
| --- | --- | --- |
| [`devkit.toml`](https://abitech-dev.github.io/abitech-devkit-cli/referencia/devkit-toml/) | cada repositorio de configuración | qué lleva cada destino |
| `devkit.lock` | junto a `devkit.toml` | la huella de cada pieza adoptada |
| [`machine.toml`](https://abitech-dev.github.io/abitech-devkit-cli/referencia/machine-toml/) | `~/.config/devkit/` | las rutas de esta máquina, fuera de git |

<details>
<summary>Ejemplo de <code>machine.toml</code></summary>

```toml
central = "~/dev/devkit-config"
espejos = ["//wsl.localhost/Ubuntu/home/persona/.claude"]

[organizaciones]
acme = "~/dev/acme-devkit-config"

[destinos]
mi-proyecto = "~/dev/mi-proyecto"
```

</details>

### Packs

Un pack trae la base, la biblioteca y los perfiles como paquete de
Python, y el repositorio de configuración lo activa con `paquetes = ["<pack>"]`.
El pack `estandar`, en español, figura en
[packages/pack](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.md);
cómo crear uno, en la [guía](https://abitech-dev.github.io/abitech-devkit-cli/guias/crear-un-pack/).

## Compatibilidad

| Python | Sistemas | Agentes |
| --- | --- | --- |
| 3.11 a 3.14 | Linux, Windows y macOS | Claude Code y los agentes que leen `AGENTS.md` |

Otro agente se suma con un paquete que registre su adaptador en el grupo de
*entry points* `devkit.adaptadores`. El motor rechaza un adaptador de otra
versión del contrato con un mensaje que nombra el paquete.

## Documentación

| Quiero… | Documento |
| --- | --- |
| Aprender a usarlo, con tutorial, guías y referencia | [Sitio de documentación](https://abitech-dev.github.io/abitech-devkit-cli/) |
| Llevarlo a mi equipo u organización | [Adoptar devkit](https://abitech-dev.github.io/abitech-devkit-cli/guias/adoptar-devkit/) |
| Usar la base y la biblioteca en español | [packages/pack](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/packages/pack/README.md) |
| Saber por qué se publica así | [ADR 0002](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/docs/decisiones/0002-publicar-en-pypi.md) |
| Ver los cambios por versión | [CHANGELOG.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CHANGELOG.md) |

## Contribuir

Los pasos y lo que revisa la integración continua figuran en
[CONTRIBUTING.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CONTRIBUTING.md). Para reportar una vulnerabilidad, siga
[SECURITY.md](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/SECURITY.md). Quien participa acepta el
[código de conducta](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/CODE_OF_CONDUCT.md).

## Licencia

Copyright © 2026 ABItech Perú. Licencia Apache 2.0, cuyo texto figura en
[LICENSE](https://github.com/abitech-dev/abitech-devkit-cli/blob/main/LICENSE).
