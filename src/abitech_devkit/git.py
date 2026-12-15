"""Lo que el motor hace en el git de cada proyecto, para cualquier agente."""

import subprocess
from pathlib import Path

from abitech_devkit.fs import disco, escribir_texto

# Identifica el hook que instala el motor; uno sin la marca es del proyecto.
MARCA_DEL_HOOK = "# Instalado por devkit (devkit apply)."
MARCAS_ANTERIORES = ("# Instalado por abitech-devkit-config (sync.py restaurar).",)
# Linux y macOS suelen traer solo `python3`; en Windows, `python3` puede ser
# el atajo de la Microsoft Store que no ejecuta nada.
HOOK_COMMIT_MSG = """#!/bin/sh
{marca}
for python in python python3; do
  command -v "$python" >/dev/null 2>&1 && exec "$python" "{script}" --archivo "$1"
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
    """La ruta de Windows vista desde WSL (`C:/x` → `/mnt/c/x`)."""
    unidad, resto = ruta.as_posix().split(":", 1)
    return f"/mnt/{unidad.lower()}{resto}"


def git_en(proyecto: Path, *argumentos: str) -> subprocess.CompletedProcess:
    # El git de Windows rechaza un repo de WSL por dueño distinto; corre dentro.
    if es_de_wsl(proyecto):
        distro, ruta = partes_de_wsl(proyecto)
        comando = ["wsl.exe", "-d", distro, "git", "-C", ruta, *argumentos]
        return subprocess.run(comando, capture_output=True, text=True, encoding="utf-8", check=False)
    return subprocess.run(["git", *argumentos], cwd=proyecto, capture_output=True, text=True, encoding="utf-8", check=False)


def excluir_de_git(proyecto: Path, patrones: list[str]) -> list[str]:
    """`.git/info/exclude` es local: no se sube ni lo ve nadie."""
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
    """Quita de `.git/info/exclude` lo que `excluir_de_git` puso y ahora se versiona."""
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
    script = ruta_en_wsl(verificador) if es_de_wsl(proyecto) else verificador.as_posix()
    texto = HOOK_COMMIT_MSG.format(marca=MARCA_DEL_HOOK, script=script)
    if disco().existe(hook):
        actual = disco().leer(hook).decode("utf-8", errors="ignore").replace("\r\n", "\n")
        if not any(marca in actual for marca in (MARCA_DEL_HOOK, *MARCAS_ANTERIORES)):
            return "omitido: el proyecto ya tiene commit-msg"
        if actual == texto:
            return "al día"
    escribir_texto(hook, texto)
    if es_de_wsl(proyecto):
        distro, ruta = partes_de_wsl(hook)
        disco().ejecutar(["wsl.exe", "-d", distro, "chmod", "+x", ruta])
    else:
        disco().hacer_ejecutable(hook)
    return "instalado"
