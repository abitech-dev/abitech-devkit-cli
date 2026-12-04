"""Lo que el motor hace en el git de cada proyecto, para cualquier agente."""

import subprocess
from pathlib import Path

# Identifica el hook que instala el motor; uno sin la marca es del proyecto.
MARCA_DEL_HOOK = "# Instalado por devkit (devkit apply)."
MARCAS_ANTERIORES = ("# Instalado por abitech-devkit-config (sync.py restaurar).",)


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
        return subprocess.run(comando, capture_output=True, text=True, encoding="utf-8")
    return subprocess.run(["git", *argumentos], cwd=proyecto, capture_output=True, text=True, encoding="utf-8")


def excluir_de_git(proyecto: Path, patrones: list[str]) -> list[str]:
    """`.git/info/exclude` es local: no se sube ni lo ve nadie."""
    salida = git_en(proyecto, "rev-parse", "--git-path", "info/exclude")
    if salida.returncode != 0:
        return []
    exclusion = (proyecto / salida.stdout.strip()).resolve()
    exclusion.parent.mkdir(parents=True, exist_ok=True)
    actuales = exclusion.read_text(encoding="utf-8").splitlines() if exclusion.exists() else []
    nuevas = [f"/{r}" for r in patrones if f"/{r}" not in actuales]
    if nuevas:
        with exclusion.open("a", encoding="utf-8", newline="\n") as archivo:
            archivo.write("\n".join(nuevas) + "\n")
    return nuevas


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
    texto = f'#!/bin/sh\n{MARCA_DEL_HOOK}\nexec python "{script}" --archivo "$1"\n'
    if hook.exists():
        actual = hook.read_text(encoding="utf-8", errors="ignore")
        if not any(marca in actual for marca in (MARCA_DEL_HOOK, *MARCAS_ANTERIORES)):
            return "omitido: el proyecto ya tiene commit-msg"
        if actual == texto:
            return "al día"
    hook.parent.mkdir(parents=True, exist_ok=True)
    hook.write_text(texto, encoding="utf-8", newline="\n")
    if es_de_wsl(proyecto):
        distro, ruta = partes_de_wsl(hook)
        subprocess.run(["wsl.exe", "-d", distro, "chmod", "+x", ruta], capture_output=True)
    return "instalado"
