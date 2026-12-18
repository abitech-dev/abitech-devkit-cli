"""Rutas del repositorio central y de los packs, y lectura de `devkit.toml`.

Cada carpeta de contenido se busca en el central y luego en los packs, en
su orden. Un proyecto ve solo las capas de su organización; la base global
suma el `global` de cada organización entre el central y los packs.
"""

import copy
import json
import os
import re
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, cast

from abitech_devkit import maquina as maquina_local
from abitech_devkit import paquetes
from abitech_devkit.errores import DevkitError, datos_de_json, datos_de_toml
from abitech_devkit.fs import archivos, disco, escribir_texto, leer_texto

LISTAS_DE_LA_BASE = ("rutas", "rutas_personales", "plugins_personales")
# Lo que pesan las reglas al tocar una muestra; pasarlo es error (core/08).
TOPE_DE_TOKENS = 20_000
CONFIGURACION = "devkit.toml"
# La 0.7.0 es la última que lo lee y lo convierte con `migrate`.
FORMATO_RETIRADO = "devkit.json"
CLAVE_SIMPLE = re.compile(r"^[A-Za-z0-9_-]+$")
# Una lista más larga que esto va un elemento por línea.
ANCHO_DE_LISTA = 60


@dataclass(frozen=True)
class Contexto:
    """El central, las organizaciones y los packs de los que se lee el contenido.

    `agents/` guarda lo propio de cada agente (ajustes, subagentes).
    """

    raiz: Path
    organizaciones: tuple["Contexto", ...] = ()
    paquetes: tuple[Path, ...] = ()

    @property
    def biblioteca(self) -> Path:
        return self.raiz / "library"

    def capas(self, carpeta: str) -> list[Path]:
        """Carpeta de contenido del central y de cada pack, de mayor a menor prioridad.

        Cada organización sumada va tras la anterior; fuera de `global`, solo sus packs.
        """
        propias = [self.raiz / carpeta, *(paquete / carpeta for paquete in self.paquetes)]
        sumadas = [capa for organizacion in self.organizaciones
                   for capa in (organizacion.capas(carpeta) if carpeta == "global"
                                else [paquete / carpeta for paquete in organizacion.paquetes])]
        return list(dict.fromkeys(propias + sumadas))

    def ubicar(self, carpeta: str, relativa: str) -> Path:
        """La primera capa que tiene `relativa`; si ninguna, la del central."""
        todas = self.capas(carpeta)
        return next((capa for capa in todas if disco().existe(capa / relativa)), todas[0])

    def repartir(self, carpeta: str, ruta: str) -> dict[str, Path]:
        """Cada archivo de `ruta` con la primera capa que lo tiene."""
        duenos: dict[str, Path] = {}
        for capa in self.capas(carpeta):
            for relativa in archivos(capa, [ruta]):
                duenos.setdefault(relativa, capa)
        return duenos

    def trasladado(self, repositorio: Path, copia: Path) -> "Contexto":
        """El mismo contexto con lo que vive en `repositorio` leído desde su `copia`."""
        def en_copia(raiz: Path) -> Path:
            return copia / raiz.relative_to(repositorio) if raiz.is_relative_to(repositorio) else raiz
        return replace(self, raiz=en_copia(self.raiz),
                       organizaciones=tuple(o.trasladado(repositorio, copia) for o in self.organizaciones),
                       paquetes=tuple(map(en_copia, self.paquetes)))


def leer_repositorio(repositorio: Path) -> dict[str, Any] | None:
    """`devkit.toml` del repositorio tal como está escrito, o nada si no lo tiene."""
    if disco().existe(repositorio / CONFIGURACION):
        return leer_toml(repositorio / CONFIGURACION)
    if disco().existe(repositorio / FORMATO_RETIRADO):
        raise DevkitError(f"{repositorio / FORMATO_RETIRADO}: devkit ya no lee este formato. "
                          f"Conviértalo a {CONFIGURACION} con `uvx abitechdev-devkit==0.7.0 migrate`.")
    return None


def de_una_organizacion(raiz: Path, escrito: dict[str, Any]) -> dict[str, Any]:
    """La configuración de una organización sola, como la ve su CI con `--central .`.

    Sin `[global]` no aporta base; `check` lo informa como error.
    """
    datos = copy.deepcopy(sin_rutas_de_maquina(escrito))
    proyectos = datos.pop("proyectos", {})
    datos.setdefault("global", {"rutas": []})
    datos["contexto"] = Contexto(raiz, (), tuple(paquetes.raices(datos.get("paquetes", []))))
    return {**datos, "projects": proyectos, "escrito": escrito, "raiz": raiz,
            "carpetas": {etiqueta: raiz / "projects" / etiqueta for etiqueta in proyectos}}


def cargar(central: Path, maquina: dict[str, Any] | None = None) -> dict[str, Any]:
    """Configuración con los proyectos de cada organización y rutas de esta máquina.

    La base global reúne las de todas; cada proyecto se resuelve con la suya.
    """
    maquina, central = maquina or {}, central.resolve()
    escrito = leer_repositorio(central)
    if escrito is None:
        raise DevkitError(f"{central} no tiene {CONFIGURACION}.")
    principal = de_una_organizacion(central, escrito)
    rutas = organizaciones(maquina)
    nombre_principal = next((n for n, r in rutas.items() if r == central), maquina_local.nombre_de_organizacion(central))
    cargadas, presentes = {nombre_principal: principal}, []
    for nombre, raiz in rutas.items():
        if raiz == central:
            continue
        if nombre == nombre_principal:
            raise DevkitError(f"La organización «{nombre}» de machine.toml se llama como la principal, {central}. "
                              "Cambie su nombre en [organizaciones].")
        datos = leer_repositorio(raiz)
        if datos is None:
            print(f"organización {nombre}: no está en {raiz}; se omite.")
            continue
        cargadas[nombre] = de_una_organizacion(raiz, datos)
        if "global" in datos:
            presentes.append(cargadas[nombre]["contexto"])
    configuracion = {**principal, "global": copy.deepcopy(principal["global"]), "projects": {}, "carpetas": {}}
    for nombre, organizacion in cargadas.items():
        for etiqueta, entrada in organizacion["projects"].items():
            if etiqueta in configuracion["projects"]:
                raise DevkitError(f"Proyecto repetido: {etiqueta} (organización {nombre})")
            configuracion["projects"][etiqueta] = entrada
            configuracion["carpetas"][etiqueta] = organizacion["carpetas"][etiqueta]
        if organizacion is not principal and "global" in organizacion["escrito"]:
            sumar_base(configuracion["global"], organizacion["global"])
    configuracion["contexto"] = replace(principal["contexto"], organizaciones=tuple(presentes))
    configuracion["por_organizacion"] = cargadas
    configuracion["sin_destino"] = maquina_local.aplicar(configuracion, maquina, proyectos_de_la_maquina(maquina))
    for organizacion in cargadas.values():
        organizacion["global"] = {**organizacion["global"], **{
            clave: configuracion["global"][clave] for clave in ("destino", "espejos") if clave in configuracion["global"]}}
        organizacion["sin_destino"] = [e for e in configuracion["sin_destino"] if e in organizacion["projects"]]
    return configuracion


def proyectos_de_la_maquina(maquina: dict[str, Any]) -> set[str]:
    """Los proyectos de cada repositorio que anota la máquina, se haya cargado o no."""
    central = [maquina_local.expandir(maquina["central"])] if maquina.get("central") else []
    nombres: set[str] = set()
    for raiz in (*central, *organizaciones(maquina).values()):
        if datos := leer_repositorio(raiz):
            nombres |= set(datos.get("proyectos", {}))
    return nombres


def organizacion_de(configuracion: dict[str, Any], etiqueta: str) -> dict[str, Any]:
    """La configuración de la organización del proyecto, que resuelve su destino.

    Para `global` es la que reúne las de todas.
    """
    for organizacion in configuracion.get("por_organizacion", {}).values():
        if etiqueta in organizacion["projects"]:
            return cast(dict[str, Any], organizacion)
    return configuracion


def cargadas(configuracion: dict[str, Any]) -> list[dict[str, Any]]:
    """La configuración de cada organización, la principal primero."""
    return list(configuracion.get("por_organizacion", {}).values()) or [configuracion]


def rutas_de_maquina(escrito: dict[str, Any], archivo: Path) -> list[str]:
    """Lo de un `devkit.toml` versionado que es de una sola máquina."""
    claves = ["global.espejos"] if "espejos" in escrito.get("global", {}) else []
    claves += ["organizaciones"] if "organizaciones" in escrito else []
    claves += [f"proyectos.{etiqueta}.destino" for etiqueta, entrada in escrito.get("proyectos", {}).items()
               if isinstance(entrada, dict) and "destino" in entrada]
    return [f"{archivo}: {clave} es de una máquina; va en machine.toml" for clave in claves]


def sin_rutas_de_maquina(escrito: dict[str, Any]) -> dict[str, Any]:
    """`devkit.toml` sin lo que solo vale en `machine.toml`."""
    limpio = {clave: valor for clave, valor in escrito.items() if clave != "organizaciones"}
    if isinstance(limpio.get("global"), dict):
        limpio["global"] = {c: v for c, v in limpio["global"].items() if c != "espejos"}
    if isinstance(limpio.get("proyectos"), dict):
        limpio["proyectos"] = {etiqueta: {c: v for c, v in entrada.items() if c != "destino"}
                               if isinstance(entrada, dict) else entrada
                               for etiqueta, entrada in limpio["proyectos"].items()}
    return limpio


def sumar_base(propia: dict[str, Any], de_la_organizacion: dict[str, Any]) -> None:
    """Lo que la base de una organización suma a la del central; así el central
    no nombra una pieza que solo trae una organización."""
    for clave in LISTAS_DE_LA_BASE:
        suma = propia.get(clave, []) + de_la_organizacion.get(clave, [])
        if suma:
            propia[clave] = list(dict.fromkeys(suma))


def organizaciones(maquina: dict[str, Any]) -> dict[str, Path]:
    """La carpeta de cada organización que anota `machine.toml`."""
    return {nombre: maquina_local.expandir(ruta) for nombre, ruta in maquina.get("organizaciones", {}).items()}


def carpeta_del_proyecto(configuracion: dict[str, Any], etiqueta: str) -> Path:
    """El repositorio de la organización que guarda el proyecto."""
    carpetas = configuracion.get("carpetas", {})
    return cast(Path, carpetas[etiqueta] if etiqueta in carpetas else configuracion["contexto"].raiz / "projects" / etiqueta)


def expandir(ruta: str) -> Path:
    return Path(os.path.expanduser(ruta)).resolve()


def leer_json(ruta: Path) -> dict[str, Any]:
    return cast(dict[str, Any], datos_de_json(leer_texto(ruta), ruta)) if disco().existe(ruta) else {}


def escribir_json(ruta: Path, datos: dict[str, Any]) -> None:
    escribir_texto(ruta, json.dumps(datos, indent=2, ensure_ascii=False) + "\n")


def leer_toml(ruta: Path) -> dict[str, Any]:
    return datos_de_toml(leer_texto(ruta), ruta) if disco().existe(ruta) else {}


def clave_toml(clave: str) -> str:
    return clave if CLAVE_SIMPLE.match(clave) else json.dumps(clave, ensure_ascii=False)


def valor_toml(valor: object) -> str:
    # Las secuencias de escape de JSON valen también en una cadena básica de TOML.
    if isinstance(valor, bool):
        return "true" if valor else "false"
    if isinstance(valor, (int, str)):
        return json.dumps(valor, ensure_ascii=False)
    if isinstance(valor, list):
        elementos = [valor_toml(v) for v in valor]
        corta = "[" + ", ".join(elementos) + "]"
        if len(corta) <= ANCHO_DE_LISTA:
            return corta
        return "[\n" + "".join(f"    {e},\n" for e in elementos) + "]"
    raise TypeError(f"valor sin forma en TOML: {valor!r}")


def a_toml(datos: dict[str, Any], ruta: tuple[str, ...] = ()) -> str:
    """El texto TOML de `datos`, con una tabla por cada diccionario anidado."""
    valores = [(c, v) for c, v in datos.items() if not isinstance(v, dict)]
    tablas = [(c, v) for c, v in datos.items() if isinstance(v, dict)]
    partes = []
    if ruta and (valores or not tablas):
        partes.append(f"[{'.'.join(clave_toml(c) for c in ruta)}]\n")
    partes += [f"{clave_toml(c)} = {valor_toml(v)}\n" for c, v in valores]
    bloques = ["".join(partes)] if partes else []
    bloques += [a_toml(v, (*ruta, c)) for c, v in tablas]
    return "\n".join(b for b in bloques if b)


def escribir_toml(ruta: Path, datos: dict[str, Any], cabecera: str) -> None:
    escribir_texto(ruta, f"{cabecera}\n\n{a_toml(datos)}")
