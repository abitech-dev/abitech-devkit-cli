"""Instala en VS Code los perfiles de perfiles.json con la CLI `code`.

    devkit-vscode
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

CATALOGO = Path(__file__).resolve().parent / "perfiles.json"


def extensiones_del_perfil(configuracion: dict, perfil: str | None) -> list[str]:
    propias = configuracion["perfiles"][perfil]["extensiones"] if perfil else []
    return list(dict.fromkeys(configuracion["base"]["extensiones"] + propias))


def ajustes_del_perfil(configuracion: dict, perfil: str | None) -> dict:
    propios = configuracion["perfiles"][perfil]["ajustes"] if perfil else {}
    # Al abrir una carpeta de WSL, VS Code instala allí las mismas extensiones.
    remotas = {"remote.defaultExtensionsIfInstalledLocally": extensiones_del_perfil(configuracion, perfil)}
    return {**configuracion["base"]["ajustes"], **propios, **remotas}


def carpeta_de_usuario() -> Path:
    if sys.platform == "win32":
        return Path(os.environ["APPDATA"]) / "Code" / "User"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "Code" / "User"
    return Path.home() / ".config" / "Code" / "User"


def ubicacion_del_perfil(usuario: Path, perfil: str) -> str | None:
    storage = json.loads((usuario / "globalStorage" / "storage.json").read_text(encoding="utf-8"))
    return next((p["location"] for p in storage.get("userDataProfiles", []) if p["name"] == perfil), None)


def crear_perfil(usuario: Path, perfil: str) -> None:
    # La CLI crea un perfil solo al abrir una ventana con él.
    # Esa ventana queda abierta.
    code("--profile", perfil, "--new-window")
    for _ in range(30):
        if ubicacion_del_perfil(usuario, perfil):
            return
        time.sleep(1)
    sys.exit(f"VS Code no creó el perfil {perfil}.")


def carpeta_del_perfil(usuario: Path, perfil: str | None) -> Path:
    return usuario if perfil is None else usuario / "profiles" / ubicacion_del_perfil(usuario, perfil)


def code(*argumentos: str) -> subprocess.CompletedProcess:
    ejecutable = shutil.which("code") or sys.exit("Falta la CLI `code` en el PATH.")
    return subprocess.run([ejecutable, *argumentos], capture_output=True, text=True, encoding="utf-8", check=False)


def escribir_json(ruta: Path, datos: dict | list) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, indent=4, ensure_ascii=False) + "\n", encoding="utf-8")


def instalar_perfil(configuracion: dict, perfil: str | None) -> bool:
    """Devuelve False si alguna extensión no quedó instalada."""
    usuario = carpeta_de_usuario()
    if perfil and not ubicacion_del_perfil(usuario, perfil):
        crear_perfil(usuario, perfil)
    seleccion = ["--profile", perfil] if perfil else []
    extensiones = extensiones_del_perfil(configuracion, perfil)
    salida = code(*seleccion, *[a for e in extensiones for a in ("--install-extension", e)])
    instaladas = set(code(*seleccion, "--list-extensions").stdout.lower().split())
    faltan = [e for e in extensiones if e.lower() not in instaladas]
    sobran = sorted(instaladas - {e.lower() for e in extensiones})

    carpeta = carpeta_del_perfil(usuario, perfil)
    escribir_json(carpeta / "settings.json", ajustes_del_perfil(configuracion, perfil))
    escribir_json(carpeta / "keybindings.json", configuracion["base"]["atajos"])

    print(f"{perfil or 'Default'}: {len(extensiones) - len(faltan)}/{len(extensiones)} extensiones")
    if faltan:
        print(f"  faltan: {', '.join(faltan)}\n  {salida.stderr.strip()[-400:]}")
    if sobran:
        print(f"  sobran (dependencias o instaladas a mano): {', '.join(sobran)}")
    return not faltan


def main(argv: list[str] | None = None) -> int:
    argparse.ArgumentParser(
        prog="devkit-vscode",
        description="Crea los perfiles de VS Code de perfiles.json, instala sus extensiones "
                    "y escribe sus ajustes y atajos.",
    ).parse_args(argv)
    configuracion = json.loads(CATALOGO.read_text(encoding="utf-8"))
    resultados = [instalar_perfil(configuracion, p) for p in (None, *configuracion["perfiles"])]
    return 0 if all(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
