import json
import subprocess
import tomllib
import unittest

from test_biblioteca import Biblioteca, como_cargada, escribir

from abitech_devkit import alta, biblioteca, config
from abitech_devkit.adaptadores import claude

BOOST = {"command": "php", "args": ["artisan", "boost:mcp"]}
PROPIO = {"command": "node", "args": ["servidor.js"]}


class ServidoresMcp(Biblioteca):
    def setUp(self) -> None:
        super().setUp()
        config.escribir_json(self.biblioteca / "mcp/laravel-boost.json", BOOST)
        config.escribir_json(self.perfiles / "laravel-con-boost.json",
                             {"extends": ["laravel-base"], "mcp": ["laravel-boost"]})

    def aplicar(self, configuracion: dict) -> None:
        escribir(self.raiz / "projects/demo/CLAUDE.md")
        claude.ejecutar("apply", "demo", configuracion)

    def servidores(self) -> dict:
        return json.loads((self.proyecto / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]

    def git(self, *argumentos: str) -> None:
        subprocess.run(["git", "-C", str(self.proyecto), *argumentos], check=True, capture_output=True)


class EleccionDeServidoresTest(ServidoresMcp):
    def test_el_perfil_elige_el_servidor(self) -> None:
        eleccion = biblioteca.eleccion(self.configuracion(extends=["laravel-con-boost"]), "demo")

        self.assertEqual(["laravel-boost"], eleccion["mcp"])

    def test_mas_suma_un_servidor_y_menos_lo_quita(self) -> None:
        con_el = biblioteca.eleccion(self.configuracion(mas=["laravel-boost"]), "demo")
        sin_el = biblioteca.eleccion(self.configuracion(extends=["laravel-con-boost"], menos=["laravel-boost"]), "demo")

        self.assertEqual(["laravel-boost"], con_el["mcp"])
        self.assertEqual([], con_el["reglas"])
        self.assertEqual([], sin_el["mcp"])

    def test_un_servidor_no_se_copia_a_la_carpeta_del_agente(self) -> None:
        self.aplicar(self.configuracion(mas=["laravel-boost"]))

        self.assertEqual([], list((self.proyecto / ".claude").rglob("laravel-boost*")))


class AplicarServidoresTest(ServidoresMcp):
    def test_apply_escribe_el_servidor_elegido(self) -> None:
        self.aplicar(self.configuracion(extends=["laravel-con-boost"]))

        self.assertEqual({"laravel-boost": BOOST}, self.servidores())

    def test_apply_conserva_los_servidores_propios_del_proyecto(self) -> None:
        config.escribir_json(self.proyecto / ".mcp.json", {"mcpServers": {"propio": PROPIO}})

        self.aplicar(self.configuracion(extends=["laravel-con-boost"]))

        self.assertEqual({"propio": PROPIO, "laravel-boost": BOOST}, self.servidores())

    def test_el_bloqueo_registra_la_huella_del_servidor(self) -> None:
        self.aplicar(self.configuracion(extends=["laravel-con-boost"]))

        bloqueo = tomllib.loads((self.raiz / "devkit.lock").read_text(encoding="utf-8"))
        self.assertIn("mcp/laravel-boost.json", bloqueo["proyectos"]["demo"]["biblioteca"])

    def test_un_servidor_que_deja_de_elegirse_se_quita_y_el_propio_queda(self) -> None:
        config.escribir_json(self.proyecto / ".mcp.json", {"mcpServers": {"propio": PROPIO}})
        self.aplicar(self.configuracion(extends=["laravel-con-boost"]))

        self.aplicar(self.configuracion(extends=["laravel-base"]))

        self.assertEqual({"propio": PROPIO}, self.servidores())

    def test_sin_servidores_que_dejar_borra_el_archivo_que_escribio(self) -> None:
        self.aplicar(self.configuracion(extends=["laravel-con-boost"]))

        self.aplicar(self.configuracion(extends=["laravel-base"]))

        self.assertFalse((self.proyecto / ".mcp.json").exists())

    def test_un_servidor_del_proyecto_con_el_mismo_nombre_no_se_quita_si_nunca_lo_eligio(self) -> None:
        config.escribir_json(self.proyecto / ".mcp.json", {"mcpServers": {"laravel-boost": PROPIO}})

        self.aplicar(self.configuracion(extends=["laravel-base"]))

        self.assertEqual({"laravel-boost": PROPIO}, self.servidores())

    def test_un_proyecto_privado_excluye_el_archivo_de_git(self) -> None:
        self.git("init", "-q")

        self.aplicar(self.configuracion(extends=["laravel-con-boost"]))

        exclusion = (self.proyecto / ".git/info/exclude").read_text(encoding="utf-8")
        self.assertIn("/.mcp.json", exclusion.splitlines())

    def test_un_proyecto_privado_no_toca_un_archivo_versionado(self) -> None:
        self.git("init", "-q")
        config.escribir_json(self.proyecto / ".mcp.json", {"mcpServers": {"propio": PROPIO}})
        self.git("add", ".mcp.json")

        self.aplicar(self.configuracion(extends=["laravel-con-boost"]))

        self.assertEqual({"propio": PROPIO}, self.servidores())

    def test_un_proyecto_compartido_versiona_el_archivo(self) -> None:
        self.git("init", "-q")

        self.aplicar(self.configuracion(modo="compartido", extends=["laravel-con-boost"]))

        self.assertEqual({"laravel-boost": BOOST}, self.servidores())
        exclusion = self.proyecto / ".git/info/exclude"
        self.assertNotIn("/.mcp.json", exclusion.read_text(encoding="utf-8").splitlines())


class EstadoDeServidoresTest(ServidoresMcp):
    def test_status_avisa_del_servidor_sin_aplicar(self) -> None:
        configuracion = self.configuracion(extends=["laravel-con-boost"])

        avisos = claude.sincronizar_mcp(configuracion, "demo", self.proyecto, "status")

        self.assertEqual(["servidor MCP sin aplicar: laravel-boost"], avisos)

    def test_status_avisa_del_servidor_editado_en_el_proyecto(self) -> None:
        configuracion = self.configuracion(extends=["laravel-con-boost"])
        self.aplicar(configuracion)
        config.escribir_json(self.proyecto / ".mcp.json", {"mcpServers": {"laravel-boost": PROPIO}})

        avisos = claude.sincronizar_mcp(configuracion, "demo", self.proyecto, "status")

        self.assertEqual(["servidor MCP distinto: laravel-boost"], avisos)

    def test_status_avisa_del_servidor_que_apply_quitaria(self) -> None:
        self.aplicar(self.configuracion(extends=["laravel-con-boost"]))

        avisos = claude.sincronizar_mcp(self.configuracion(extends=["laravel-base"]), "demo", self.proyecto, "status")

        self.assertEqual(["servidor MCP retirado: laravel-boost"], avisos)

    def test_aplicado_no_hay_diferencias(self) -> None:
        configuracion = self.configuracion(extends=["laravel-con-boost"])
        self.aplicar(configuracion)

        self.assertEqual([], claude.sincronizar_mcp(configuracion, "demo", self.proyecto, "status"))


class RevisarServidoresTest(ServidoresMcp):
    def errores(self, **proyecto: object) -> list[str]:
        return biblioteca.revisar(como_cargada(self.configuracion(**proyecto)))

    def test_mas_acepta_un_servidor_de_la_biblioteca(self) -> None:
        self.assertEqual([], [e for e in self.errores(mas=["laravel-boost"]) if "laravel-boost" in e])

    def test_devkit_add_acepta_un_servidor_en_mas(self) -> None:
        alta.exigir_piezas(config.Contexto(self.raiz), None, ["laravel-boost"])

    def test_un_perfil_con_un_servidor_inexistente_es_un_error(self) -> None:
        config.escribir_json(self.perfiles / "roto.json", {"mcp": ["no-existe"]})

        self.assertIn("perfil roto: «no-existe» no es un servidor MCP de la biblioteca", self.errores())

    def test_un_secreto_literal_es_un_error(self) -> None:
        config.escribir_json(self.biblioteca / "mcp/base.json",
                             {"command": "npx", "args": ["x"], "env": {"DB_PASSWORD": "hunter2"}})

        self.assertIn("biblioteca: mcp/base.json lleva un valor literal en env.DB_PASSWORD; use ${VARIABLE}",
                      self.errores())

    def test_un_secreto_por_variable_se_acepta(self) -> None:
        config.escribir_json(self.biblioteca / "mcp/base.json",
                             {"command": "npx", "args": ["x"], "env": {"DB_PASSWORD": "${DB_PASSWORD}"}})

        self.assertEqual([], [e for e in self.errores() if "mcp/base.json" in e])

    def test_una_url_con_credenciales_es_un_error(self) -> None:
        config.escribir_json(self.biblioteca / "mcp/base.json",
                             {"command": "npx", "args": ["postgres://lector:clave@localhost/app"]})

        self.assertIn("biblioteca: mcp/base.json lleva credenciales en una URL; use ${VARIABLE}", self.errores())

    def test_una_clave_desconocida_es_un_error(self) -> None:
        config.escribir_json(self.biblioteca / "mcp/base.json", {"comand": "npx"})

        self.assertIn("biblioteca: mcp/base.json: clave desconocida «comand»", self.errores())

    def test_el_bloqueo_con_un_servidor_del_central_no_esta_desfasado(self) -> None:
        configuracion = self.configuracion(extends=["laravel-con-boost"])
        self.aplicar(configuracion)

        self.assertEqual([], biblioteca.bloqueos_desfasados(como_cargada(configuracion)))


if __name__ == "__main__":
    unittest.main()
