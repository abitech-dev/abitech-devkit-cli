"""`devkit pull <proyecto> --pr`: guarda lo editado en una rama nueva y abre su PR.

Trabaja en un worktree sacado de la rama principal del remoto, así no toca la
rama ni los archivos de la copia de la central que se está usando. La rama
lleva también la tabla del proyecto en `devkit.toml` y su huella en el bloqueo.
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


def git(carpeta: Path, *argumentos: str) -> str:
    salida = git_en(carpeta, *argumentos)
    if salida.returncode != 0:
        raise DevkitError(f"git {' '.join(argumentos)}: {salida.stderr.strip()}")
    return salida.stdout.strip()


def rama_principal(repositorio: Path) -> str:
    """`origin/HEAD`, o la que el remoto declara si el clon no la registró."""
    salida = git_en(repositorio, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if salida.returncode == 0:
        return salida.stdout.strip()
    remoto = git_en(repositorio, "ls-remote", "--symref", "origin", "HEAD").stdout
    for linea in remoto.splitlines():
        if linea.startswith("ref: refs/heads/") and linea.endswith("\tHEAD"):
            return "origin/" + linea.removeprefix("ref: refs/heads/").removesuffix("\tHEAD")
    raise DevkitError(f"{repositorio}: origin no dice cuál es su rama principal.")


def abrir_pr(repositorio: Path, rama: str, titulo: str, cuerpo: str) -> str:
    salida = subprocess.run(["gh", "pr", "create", "--head", rama, "--title", titulo, "--body", cuerpo],
                            cwd=repositorio, capture_output=True, text=True, encoding="utf-8", check=False)
    if salida.returncode != 0:
        return f"gh no pudo abrir el PR ({salida.stderr.strip()}); ábralo desde la rama"
    return salida.stdout.strip()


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


def proponer(configuracion: dict[str, Any], etiqueta: str, guardar: Callable[[dict[str, Any]], object]) -> int:
    carpeta = config.carpeta_del_proyecto(configuracion, etiqueta)
    if es_de_wsl(carpeta):
        raise DevkitError("pull --pr no admite una central dentro de WSL; use pull sin --pr.")
    repositorio = Path(git(carpeta, "rev-parse", "--show-toplevel")).resolve()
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
            raise DevkitError(f"{etiqueta}: pull --pr guarda solo dentro de {repositorio.as_posix()}, y esto "
                             f"caería fuera de ella: {', '.join(fuera)}. Use pull sin --pr.")
        guardar(en_copia)
        if llevar_declaracion(carpeta.parent.parent, carpetas[etiqueta].parent.parent, etiqueta):
            biblioteca.escribir_bloqueo(en_copia, etiqueta)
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
        cuerpo = "Guardado con `devkit pull --pr`:\n\n" + "\n".join(f"- `{a}`" for a in archivos)
        enlace = abrir_pr(repositorio, rama, titulo, cuerpo) if shutil.which("gh") else "abra el PR en el remoto"
        print(f"{etiqueta}: {len(archivos)} archivos en la rama {rama}; {enlace}")
        return 0
    finally:
        git_en(repositorio, "worktree", "remove", "--force", str(copia))
        # Una rama con un commit que no llegó al remoto se conserva.
        if subido or not confirmado:
            git_en(repositorio, "branch", "-q", "-D", rama)
