"""Propone en una rama nueva con su PR lo que `save --pr` guarda en la
configuración y lo que `apply --pr` aplica a un proyecto compartido.

Trabaja en un worktree de la rama principal del remoto. La rama de `save`
lleva también la tabla del proyecto, que sale de la copia del central en uso,
y la huella de lo que el proyecto adopta.
"""

import io
import itertools
import os
import re
import shutil
import subprocess
import tempfile
from collections.abc import Callable, Iterator
from contextlib import contextmanager, redirect_stdout, suppress
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from abitech_devkit import alta, biblioteca, config, fs, maquina
from abitech_devkit.errores import DevkitError
from abitech_devkit.fs import escribir_texto, leer_texto
from abitech_devkit.git import es_de_wsl, git_en, partes_de_wsl
from abitech_devkit.texto import contar

# Es el mismo criterio de `select_github_account.py` del pack; una prueba
# del pack ata los dos.
REMOTO = re.compile(r"^(?:[\w+.-]+://)?(?:[^@/]+@)?(?P<host>[^:/]+)(?::\d+)?[:/](?P<dueno>[^/]+)/(?P<nombre>[^/]+?)"
                    r"(?:\.git)?/?$")
NOMBRE_DE_CUENTA = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
TITULO_DE_APLICAR = "chore(devkit): aplicar la configuración"


def git(carpeta: Path, *argumentos: str) -> str:
    salida = git_en(carpeta, *argumentos)
    if salida.returncode != 0:
        raise DevkitError(f"git {' '.join(argumentos)}: {salida.stderr.strip()}")
    return salida.stdout.strip()


def rama_principal(repositorio: Path) -> str:
    """`origin/HEAD` o, si el clon no la registró, la primera rama de origin
    entre la HEAD del remoto, main, master y la que sigue la rama actual."""
    salida = git_en(repositorio, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if salida.returncode == 0:
        return salida.stdout.strip()
    refs = git_en(repositorio, "for-each-ref", "--format=%(refname)", "refs/remotes/origin/").stdout.split()
    ramas = [ref.removeprefix("refs/remotes/") for ref in refs if ref != "refs/remotes/origin/HEAD"]
    candidatas = []
    # Un remoto creado con `git init --bare` puede declarar una HEAD sin commits.
    for linea in git_en(repositorio, "ls-remote", "--symref", "origin", "HEAD").stdout.splitlines():
        if linea.startswith("ref: refs/heads/") and linea.endswith("\tHEAD"):
            candidatas.append("origin/" + linea.removeprefix("ref: refs/heads/").removesuffix("\tHEAD"))
    candidatas += ["origin/main", "origin/master"]
    candidatas.append(git_en(repositorio, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}").stdout.strip())
    elegida = next((rama for rama in candidatas if rama in ramas), None)
    if elegida:
        return elegida
    if not ramas:
        raise DevkitError(f"{repositorio}: origin no tiene ramas. Suba la principal con `git -C "
                          f"{repositorio.as_posix()} push -u origin main` y vuelva a correr save --pr.")
    nombres = [rama.removeprefix("origin/") for rama in ramas]
    rama = nombres[0] if len(nombres) == 1 else "<rama>"
    otras = "" if len(nombres) == 1 else f", donde <rama> es una de {', '.join(nombres)}"
    raise DevkitError(f"{repositorio}: no se sabe cuál es la rama principal de origin. Fíjela con "
                      f"`git -C {repositorio.as_posix()} remote set-head origin {rama}`{otras}.")


def cuentas_candidatas(remoto: str) -> list[str]:
    """Las cuentas de `gh` que pueden abrir el PR, la del alias SSH
    (`github-<cuenta>`) primero y luego el dueño del remoto."""
    coincide = REMOTO.match(remoto.strip())
    if not coincide:
        return []
    host, dueno = coincide["host"], coincide["dueno"]
    if host == "github.com":
        posibles = [dueno]
    elif host.startswith("github-"):
        posibles = [host.removeprefix("github-"), dueno]
    else:
        return []
    return [c for i, c in enumerate(posibles) if NOMBRE_DE_CUENTA.match(c) and c not in posibles[:i]]


def entorno_de_gh(remoto: str) -> dict[str, str] | None:
    """El entorno con el token de la cuenta del remoto; sin ella, `gh` usa la activa."""
    if os.environ.get("GH_TOKEN"):
        return None
    for cuenta in cuentas_candidatas(remoto):
        salida = subprocess.run(["gh", "auth", "token", "-u", cuenta], capture_output=True, text=True,
                                encoding="utf-8", check=False)
        if salida.returncode == 0 and salida.stdout.strip():
            return {**os.environ, "GH_TOKEN": salida.stdout.strip()}
    return None


def abrir_pr(repositorio: Path, rama: str, titulo: str, cuerpo: str) -> str | None:
    """El enlace del PR que abre `gh`, o nada si no pudo abrirlo."""
    remoto = git_en(repositorio, "remote", "get-url", "origin").stdout.strip()
    coincide = REMOTO.match(remoto)
    # `--repo` evita que `gh` lea el git de una carpeta de WSL desde Windows.
    destino = ["--repo", f"{coincide['dueno']}/{coincide['nombre']}"] if cuentas_candidatas(remoto) and coincide else []
    salida = subprocess.run(["gh", "pr", "create", *destino, "--head", rama, "--title", titulo, "--body", cuerpo],
                            cwd=None if es_de_wsl(repositorio) else repositorio, env=entorno_de_gh(remoto),
                            capture_output=True, text=True, encoding="utf-8", check=False)
    return salida.stdout.strip() if salida.returncode == 0 else None


def anunciar(repositorio: Path, rama: str, titulo: str, cuerpo: str, subidos: str) -> None:
    """Abre el PR y dice dónde quedó la rama, o cómo abrirlo a mano."""
    enlace = abrir_pr(repositorio, rama, titulo, cuerpo) if shutil.which("gh") else "abra el PR en el remoto"
    if enlace:
        print(f"{subidos}; {enlace}")
        return
    print(f"{subidos}.")
    print("gh no pudo abrir el PR; abra el PR en el remoto desde esa rama. `gh auth status` dice si "
          "falta la sesión.")


@dataclass
class Rama:
    nombre: str
    base: str
    copia: Path
    confirmado: bool = False
    subido: bool = False


def para_git(repositorio: Path, ruta: Path) -> str:
    """La ruta como la entiende el git del repositorio, la de Linux si es de WSL."""
    return partes_de_wsl(ruta)[1] if es_de_wsl(repositorio) else str(ruta)


def carpeta_temporal(repositorio: Path, nombre: str) -> Path:
    if es_de_wsl(repositorio):
        distro = partes_de_wsl(repositorio)[0]
        return Path(f"//wsl.localhost/{distro}/tmp/{nombre.replace('/', '-')}") / repositorio.name
    return Path(tempfile.mkdtemp(prefix="devkit-")) / repositorio.name


def nombre_libre(repositorio: Path, nombre: str) -> str:
    """El nombre, o con `-2`, `-3`… si ya lo usa una rama local o de origin."""
    usadas = set(git(repositorio, "for-each-ref", "--format=%(refname:lstrip=2)", "refs/heads",
                     "refs/remotes/origin").splitlines())
    usadas |= {rama.removeprefix("origin/") for rama in usadas}
    candidatos = itertools.chain([nombre], (f"{nombre}-{n}" for n in itertools.count(2)))
    return next(c for c in candidatos if c not in usadas)


@contextmanager
def rama_nueva(repositorio: Path, nombre: str) -> Iterator[Rama]:
    """Un worktree en una rama nueva sacada de la principal del remoto; al
    salir se borra, y la rama también salvo que tenga un commit sin subir."""
    if git_en(repositorio, "remote", "get-url", "origin").returncode != 0:
        raise DevkitError(f"{repositorio}: no tiene el remoto origin, así que no hay dónde abrir el PR. "
                          f"Agréguelo con `git -C {para_git(repositorio, repositorio)} remote add origin <url>` "
                          "y suba la rama principal.")
    git(repositorio, "fetch", "-q", "origin")
    base = rama_principal(repositorio)
    nombre = nombre_libre(repositorio, nombre)
    copia = carpeta_temporal(repositorio, nombre)
    git(repositorio, "worktree", "add", "-q", "-b", nombre, para_git(repositorio, copia), base)
    rama = Rama(nombre, base, copia)
    try:
        yield rama
    finally:
        git_en(repositorio, "worktree", "remove", "--force", para_git(repositorio, copia))
        # `worktree remove` deja la carpeta que lo contenía.
        with suppress(OSError):
            copia.parent.rmdir()
        if rama.subido or not rama.confirmado:
            git_en(repositorio, "branch", "-q", "-D", nombre)


def dentro(ruta: Path, carpeta: Path) -> bool:
    return carpeta.resolve() in ruta.resolve().parents


def llevar_declaracion(origen: Path, copia: Path, etiqueta: str) -> bool:
    """Pone en la copia la tabla del proyecto de `origen`, si difiere.
    Devuelve si la puso."""
    local = leer_texto(origen / config.CONFIGURACION)
    lugar = alta.tabla_del_proyecto(local, etiqueta)
    if lugar is None:
        return False
    tabla, archivo = local[lugar[0]:lugar[1]], copia / config.CONFIGURACION
    texto = leer_texto(archivo)
    en_la_rama = alta.tabla_del_proyecto(texto, etiqueta)
    if en_la_rama is None:
        texto = texto.rstrip("\n") + "\n\n" + tabla + "\n"
    elif texto[en_la_rama[0]:en_la_rama[1]] == tabla:
        return False
    else:
        texto = texto[:en_la_rama[0]] + tabla + texto[en_la_rama[1]:]
    escribir_texto(archivo, texto)
    return True


def piezas_guardadas(configuracion: dict[str, Any], etiqueta: str, copia: Path, cambiados: str) -> list[str]:
    """Las piezas del proyecto con algún archivo entre `cambiados`, rutas
    relativas a `copia` una por línea."""
    rutas = {(copia / linea).resolve() for linea in cambiados.splitlines()}
    mapa = biblioteca.indice(configuracion["contexto"])
    return [pieza for pieza in biblioteca.piezas_de(configuracion, etiqueta, mapa)
            if any(archivo.resolve() in rutas for archivo in biblioteca.de_la_pieza(mapa, [pieza]).values())]


def retirar_de_la_central(repositorio: Path, commit: str, archivos: list[str]) -> tuple[list[str], list[str]]:
    """Devuelve al último commit cada archivo de la copia en uso igual al de la
    rama, así el `git pull` tras fusionar no se detiene. Devuelve los retirados
    y los distintos."""
    retirados, distintos = [], []
    for archivo in archivos:
        if not git(repositorio, "status", "--porcelain", "--", archivo):
            continue
        ruta = repositorio / archivo
        en_la_rama = git_en(repositorio, "rev-parse", "-q", "--verify", f"{commit}:{archivo}").stdout.strip()
        local = git_en(repositorio, "hash-object", "--", archivo).stdout.strip() if ruta.is_file() else ""
        if local != en_la_rama:
            distintos.append(archivo)
            continue
        retirados.append(archivo)
        if git_en(repositorio, "cat-file", "-e", f"HEAD:{archivo}").returncode == 0:
            git(repositorio, "checkout", "-q", "HEAD", "--", archivo)
        else:
            ruta.unlink()
            for carpeta in ruta.parents:
                if carpeta == repositorio or any(carpeta.iterdir()):
                    break
                carpeta.rmdir()
    return retirados, distintos


def proponer(configuracion: dict[str, Any], etiqueta: str, guardar: Callable[[dict[str, Any]], object]) -> int:
    carpeta = config.carpeta_del_proyecto(configuracion, etiqueta)
    if es_de_wsl(carpeta):
        raise DevkitError("save --pr no admite un repositorio de configuración dentro de WSL; use save sin --pr.")
    # La carpeta del proyecto no existe si `add` no halló plantilla.
    repositorio = Path(git(configuracion["contexto"].raiz, "rev-parse", "--show-toplevel")).resolve()
    with rama_nueva(repositorio, f"devkit/guardar-{etiqueta}-{datetime.now():%Y%m%d-%H%M%S}") as nueva:
        rama, base, copia = nueva.nombre, nueva.base, nueva.copia
        carpetas = {**configuracion["carpetas"], etiqueta: copia / carpeta.resolve().relative_to(repositorio)}
        en_copia = {**configuracion, "carpetas": carpetas,
                    "contexto": configuracion["contexto"].trasladado(repositorio, copia)}
        with fs.simulado() as simulado, redirect_stdout(io.StringIO()):
            guardar(en_copia)
        fuera = [ruta.as_posix() for _, ruta in simulado.cambios() if not dentro(ruta, copia)]
        if fuera:
            raise DevkitError(f"{etiqueta}: save --pr guarda solo dentro de {repositorio.as_posix()}, y esto "
                             f"caería fuera de ella: {', '.join(fuera)}. Use save sin --pr.")
        guardar(en_copia)
        declarada = llevar_declaracion(carpeta.parent.parent, carpetas[etiqueta].parent.parent, etiqueta)
        git(copia, "add", "-A")
        if declarada:
            biblioteca.escribir_bloqueo(en_copia, etiqueta)
        elif guardadas := piezas_guardadas(en_copia, etiqueta, copia,
                                             git(copia, "diff", "--cached", "--name-only")):
            biblioteca.escribir_bloqueo(en_copia, etiqueta, guardadas)
        git(copia, "add", "-A")
        archivos = git(copia, "diff", "--cached", "--name-only").splitlines()
        if not archivos:
            print(f"{etiqueta}: ya está guardado en {base}; no hay nada que proponer.")
            return 0
        titulo = f"chore({etiqueta}): guardar cambios"
        git(copia, "commit", "-q", "-m", titulo)
        nueva.confirmado = True
        git(copia, "push", "-q", "-u", "origin", rama)
        nueva.subido = True
        retirados, distintos = retirar_de_la_central(repositorio, git(copia, "rev-parse", "HEAD"), archivos)
        cuerpo = "Guardado con `devkit save --pr`:\n\n" + "\n".join(f"- `{a}`" for a in archivos)
        anunciar(repositorio, rama, titulo, cuerpo, f"{etiqueta}: {contar(len(archivos), 'archivo')} en la rama {rama}")
        if retirados:
            print(f"{repositorio.name} queda sin esos cambios hasta el git pull que trae el PR fusionado.")
        if distintos:
            print(f"{repositorio.name} conserva cambios sin commit en {', '.join(distintos)} que la rama no lleva "
                  "igual; guárdelos o descártelos antes de ese git pull.")
        return 0


def rama_que_propone(copia: Path, arbol: str) -> str | None:
    """La rama de `apply --pr` en origin con ese mismo árbol, si la hay."""
    ramas = git(copia, "for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/devkit/aplicar-*")
    return next((rama.removeprefix("origin/") for rama in ramas.splitlines()
                 if git(copia, "rev-parse", f"{rama}^{{tree}}") == arbol), None)


def proponer_aplicacion(configuracion: dict[str, Any], etiqueta: str,
                        aplicar: Callable[[dict[str, Any]], object]) -> int:
    """Aplica la configuración a un proyecto compartido en una rama nueva de
    su repositorio y abre su PR; la carpeta de trabajo no cambia."""
    entrada = configuracion["proyectos"][etiqueta]
    if entrada["modo"] != "compartido":
        raise DevkitError(f"{etiqueta}: apply --pr propone en el git del proyecto, y uno privado no versiona "
                          "sus reglas. Use apply sin --pr.")
    repositorio = maquina.expandir(entrada["destino"])
    with rama_nueva(repositorio, f"devkit/aplicar-{datetime.now():%Y%m%d-%H%M%S}") as nueva:
        proyectos = {**configuracion["proyectos"], etiqueta: {**entrada, "destino": str(nueva.copia)}}
        # Sin `por_organizacion`, ningún verbo vuelve al destino real del proyecto.
        en_copia = {clave: valor for clave, valor in configuracion.items() if clave != "por_organizacion"}
        with redirect_stdout(io.StringIO()):
            aplicar({**en_copia, "proyectos": proyectos})
        git(nueva.copia, "add", "-A")
        archivos = git(nueva.copia, "diff", "--cached", "--name-only").splitlines()
        if not archivos:
            print(f"{etiqueta}: {nueva.base.removeprefix('origin/')} ya tiene la configuración; "
                  "no hay nada que proponer.")
            return 0
        if pendiente := rama_que_propone(nueva.copia, git(nueva.copia, "write-tree")):
            print(f"{etiqueta}: la rama {pendiente} ya propone lo mismo; fusione su PR.")
            return 0
        git(nueva.copia, "commit", "-q", "-m", TITULO_DE_APLICAR)
        nueva.confirmado = True
        git(nueva.copia, "push", "-q", "-u", "origin", nueva.nombre)
        nueva.subido = True
        cuerpo = "Aplicado con `devkit apply --pr`:\n\n" + "\n".join(f"- `{a}`" for a in archivos)
        anunciar(repositorio, nueva.nombre, TITULO_DE_APLICAR, cuerpo,
                 f"{etiqueta}: {contar(len(archivos), 'archivo')} en la rama {nueva.nombre}")
        return 0
