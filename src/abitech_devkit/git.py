"""Lo que el motor hace en el git de cada proyecto, para cualquier agente."""

import os
import subprocess
from pathlib import Path

from abitech_devkit.fs import disco, escribir_texto, mismo_contenido

# Sin red, `status` y el aviso de inicio no deben esperar más.
SEGUNDOS_DE_ESPERA_DEL_REMOTO = 5
# Identifica el hook que instala el motor; uno sin la marca es del proyecto.
MARCA_DEL_HOOK = "# Instalado por devkit (devkit apply)."
# El verificador se copia junto al hook; reinstalar devkit con otro Python
# cambia la ruta del pack y no debe romper los commits.
COPIA_DEL_VERIFICADOR = "devkit-commit-msg.py"
# Linux y macOS suelen traer solo `python3`; en Windows, `python3` puede ser
# el atajo de la Microsoft Store que no ejecuta nada.
HOOK_COMMIT_MSG = f"""#!/bin/sh
{{marca}}
script="$(dirname "$0")/{COPIA_DEL_VERIFICADOR}"
for python in python python3; do
  command -v "$python" >/dev/null 2>&1 && exec "$python" "$script" --archivo "$1"
done
echo "commit-msg: falta Python para revisar el mensaje." >&2
exit 1
"""


def es_de_wsl(ruta: Path) -> bool:
    return ruta.as_posix().lower().startswith(("//wsl.localhost/", "//wsl$/"))


def partes_de_wsl(ruta: Path) -> tuple[str, str]:
    """La distribución y la ruta Linux de `//wsl.localhost/<distro>/<ruta>`."""
    partes = ruta.as_posix().split("/")
    return partes[3], "/" + "/".join(partes[4:])


def ruta_en_wsl(ruta: Path) -> str:
    """La ruta de Windows vista desde WSL, como `/mnt/c/x` para `C:/x`."""
    unidad, resto = ruta.as_posix().split(":", 1)
    return f"/mnt/{unidad.lower()}{resto}"


def git_en(proyecto: Path, *argumentos: str, espera: float | None = None) -> subprocess.CompletedProcess[str]:
    # El git de Windows rechaza un repo de WSL por dueño distinto; corre dentro.
    # Sin --exec, el shell de la distro leería los paréntesis y los % de git.
    if es_de_wsl(proyecto):
        distro, ruta = partes_de_wsl(proyecto)
        comando, carpeta = ["wsl.exe", "-d", distro, "--exec", "git", "-C", ruta, *argumentos], None
    else:
        comando, carpeta = ["git", *argumentos], proyecto
    # Sin terminal, git no debe quedarse esperando una clave.
    entorno = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    return subprocess.run(comando, cwd=carpeta, capture_output=True, text=True, encoding="utf-8", check=False,
                          stdin=subprocess.DEVNULL, env=entorno, timeout=espera)


def esta_atrasado(repositorio: Path) -> bool | None:
    """Si `origin` tiene commits sin traer; None sin remoto o sin red."""
    try:
        remoto = git_en(repositorio, "ls-remote", "origin", "HEAD", espera=SEGUNDOS_DE_ESPERA_DEL_REMOTO)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if remoto.returncode != 0 or not remoto.stdout.strip():
        return None
    commit = remoto.stdout.split()[0]
    return git_en(repositorio, "merge-base", "--is-ancestor", commit, "HEAD").returncode != 0


def excluir_de_git(proyecto: Path, patrones: list[str]) -> list[str]:
    """`.git/info/exclude` es local, así que no se sube ni lo ve nadie."""
    salida = git_en(proyecto, "rev-parse", "--git-path", "info/exclude")
    if salida.returncode != 0:
        return []
    exclusion = (proyecto / salida.stdout.strip()).resolve()
    previo = disco().leer(exclusion) if disco().existe(exclusion) else b""
    nuevas = [f"/{r}" for r in patrones if f"/{r}" not in previo.decode("utf-8").splitlines()]
    if nuevas:
        disco().escribir(exclusion, previo + ("\n".join(nuevas) + "\n").encode("utf-8"))
    return nuevas


def incluir_en_git(proyecto: Path, patrones: list[str]) -> list[str]:
    """Quita de `.git/info/exclude` lo de `excluir_de_git` que pasa a versionarse."""
    salida = git_en(proyecto, "rev-parse", "--git-path", "info/exclude")
    if salida.returncode != 0:
        return []
    exclusion = (proyecto / salida.stdout.strip()).resolve()
    if not disco().existe(exclusion):
        return []
    lineas = disco().leer(exclusion).decode("utf-8").splitlines()
    quitadas = [f"/{r}" for r in patrones if f"/{r}" in lineas]
    if quitadas:
        quedan = [linea for linea in lineas if linea not in quitadas]
        disco().escribir(exclusion, ("\n".join(quedan) + "\n").encode("utf-8"))
    return quitadas


def ignorados(proyecto: Path, rutas: list[str]) -> list[str]:
    """Las rutas que el `.gitignore` del proyecto deja fuera del repositorio."""
    if not rutas:
        return []
    salida = git_en(proyecto, "check-ignore", "--no-index", "--", *rutas)
    return [linea for linea in salida.stdout.splitlines() if linea]


def versionados(proyecto: Path, rutas: list[str]) -> list[str]:
    salida = git_en(proyecto, "ls-files", "--", *rutas)
    return salida.stdout.split() if salida.returncode == 0 else []


def instalar_commit_msg(proyecto: Path, verificador: Path) -> str:
    """Hook local que revisa cada mensaje de commit, haga quien haga el commit."""
    if git_en(proyecto, "rev-parse", "--git-dir").returncode != 0:
        return "omitido: no es un repositorio git"
    if git_en(proyecto, "config", "--get", "core.hooksPath").stdout.strip():
        return "omitido: usa core.hooksPath"
    hook = (proyecto / git_en(proyecto, "rev-parse", "--git-path", "hooks/commit-msg").stdout.strip()).resolve()
    copia = hook.with_name(COPIA_DEL_VERIFICADOR)
    texto = HOOK_COMMIT_MSG.format(marca=MARCA_DEL_HOOK)
    copia_al_dia = disco().existe(copia) and mismo_contenido(copia, verificador)
    if disco().existe(hook):
        actual = disco().leer(hook).decode("utf-8", errors="ignore").replace("\r\n", "\n")
        if MARCA_DEL_HOOK not in actual:
            return "omitido: el proyecto ya tiene commit-msg"
        if actual == texto and copia_al_dia:
            return "al día"
    if not copia_al_dia:
        disco().copiar(verificador, copia)
    escribir_texto(hook, texto)
    if es_de_wsl(proyecto):
        distro, ruta = partes_de_wsl(hook)
        disco().ejecutar(["wsl.exe", "-d", distro, "--exec", "chmod", "+x", ruta])
    else:
        disco().hacer_ejecutable(hook)
    return "instalado"
