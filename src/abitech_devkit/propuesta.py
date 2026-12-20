"""Guarda lo editado en una rama nueva y abre su PR (`devkit save --pr`).

Trabaja en un worktree de la rama principal del remoto. La rama lleva también
la tabla del proyecto, que sale de la copia del central en uso, y la huella de
lo que el proyecto adopta.
"""

import io
import shutil
import subprocess
import tempfile
from collections.abc import Callable
from contextlib import redirect_stdout
from datetime import datetime
from pathlib import Path
from typing import Any

from abitech_devkit import alta, biblioteca, config, fs
from abitech_devkit.errores import DevkitError
from abitech_devkit.fs import escribir_texto, leer_texto
from abitech_devkit.git import es_de_wsl, git_en
from abitech_devkit.texto import contar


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


def abrir_pr(repositorio: Path, rama: str, titulo: str, cuerpo: str) -> str | None:
    """El enlace del PR que abre `gh`, o nada si no pudo abrirlo."""
    salida = subprocess.run(["gh", "pr", "create", "--head", rama, "--title", titulo, "--body", cuerpo],
                            cwd=repositorio, capture_output=True, text=True, encoding="utf-8", check=False)
    return salida.stdout.strip() if salida.returncode == 0 else None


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
    git(repositorio, "fetch", "-q", "origin")
    base = rama_principal(repositorio)
    rama = f"devkit/guardar-{etiqueta}-{datetime.now():%Y%m%d-%H%M%S}"
    copia = Path(tempfile.mkdtemp(prefix="devkit-")) / repositorio.name
    git(repositorio, "worktree", "add", "-q", "-b", rama, str(copia), base)
    confirmado = subido = False
    try:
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
        confirmado = True
        git(copia, "push", "-q", "-u", "origin", rama)
        subido = True
        retirados, distintos = retirar_de_la_central(repositorio, git(copia, "rev-parse", "HEAD"), archivos)
        cuerpo = "Guardado con `devkit save --pr`:\n\n" + "\n".join(f"- `{a}`" for a in archivos)
        subidos = f"{etiqueta}: {contar(len(archivos), 'archivo')} en la rama {rama}"
        enlace = abrir_pr(repositorio, rama, titulo, cuerpo) if shutil.which("gh") else "abra el PR en el remoto"
        if enlace:
            print(f"{subidos}; {enlace}")
        else:
            print(f"{subidos}.")
            print("gh no pudo abrir el PR; abra el PR en el remoto desde esa rama. `gh auth status` dice si "
                  "falta la sesión.")
        if retirados:
            print(f"{repositorio.name} queda sin esos cambios hasta el git pull que trae el PR fusionado.")
        if distintos:
            print(f"{repositorio.name} conserva cambios sin commit en {', '.join(distintos)} que la rama no lleva "
                  "igual; guárdelos o descártelos antes de ese git pull.")
        return 0
    finally:
        git_en(repositorio, "worktree", "remove", "--force", str(copia))
        # Una rama con un commit que no llegó al remoto se conserva.
        if subido or not confirmado:
            git_en(repositorio, "branch", "-q", "-D", rama)
