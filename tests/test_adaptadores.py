import sys
import unittest
from importlib.metadata import EntryPoint
from types import ModuleType
from unittest import mock

from abitech_devkit import adaptadores
from abitech_devkit.errores import DevkitError

GRUPO = "devkit.adaptadores"


def adaptador(nombre: str, **atributos) -> EntryPoint:
    """Un plugin falso registrado como módulo importable."""
    modulo = ModuleType(f"falso_{nombre}")
    contrato = {"NOMBRE": nombre, "API_VERSION": adaptadores.API_VERSION,
                "CAPACIDADES": frozenset({"skills"}), "ejecutar": lambda *_: False}
    for clave, valor in {**contrato, **atributos}.items():
        if valor is not None:
            setattr(modulo, clave, valor)
    sys.modules[modulo.__name__] = modulo
    return EntryPoint(name=nombre, value=modulo.__name__, group=GRUPO)


class DescubrimientoTest(unittest.TestCase):
    def registrar(self, *puntos: EntryPoint) -> None:
        parche = mock.patch.object(adaptadores, "entry_points", return_value=list(puntos))
        parche.start()
        self.addCleanup(parche.stop)

    def test_el_paquete_registra_claude_y_agents_md(self) -> None:
        self.assertEqual(["agents-md", "claude"], adaptadores.instalados())

    def test_un_plugin_instalado_se_usa_por_su_nombre(self) -> None:
        self.registrar(adaptador("cursor"))

        self.assertEqual("cursor", adaptadores.modulo("cursor").NOMBRE)
        self.assertEqual(["cursor"], adaptadores.instalados())

    def test_rechaza_un_plugin_de_otra_version_del_contrato(self) -> None:
        self.registrar(adaptador("cursor", API_VERSION=1))

        with self.assertRaises(DevkitError) as error:
            adaptadores.modulo("cursor")

        self.assertIn("cursor cumple la versión 1 del contrato y este devkit admite la 2", str(error.exception))

    def test_rechaza_un_plugin_sin_capacidades(self) -> None:
        self.registrar(adaptador("cursor", CAPACIDADES=None))

        with self.assertRaisesRegex(DevkitError, "cursor no declara CAPACIDADES"):
            adaptadores.modulo("cursor")

    def test_rechaza_una_capacidad_que_el_motor_no_conoce(self) -> None:
        self.registrar(adaptador("cursor", CAPACIDADES=frozenset({"telepatia"})))

        with self.assertRaisesRegex(DevkitError, "cursor declara capacidades desconocidas: telepatia"):
            adaptadores.modulo("cursor")

    def test_rechaza_un_nombre_que_no_coincide_con_el_registro(self) -> None:
        self.registrar(EntryPoint(name="cursor", value=adaptador("otro").value, group=GRUPO))

        with self.assertRaisesRegex(DevkitError, "cursor se registra con NOMBRE «otro»"):
            adaptadores.modulo("cursor")

    def test_dos_paquetes_con_el_mismo_adaptador_chocan(self) -> None:
        self.registrar(adaptador("cursor"), adaptador("cursor"))

        with self.assertRaisesRegex(DevkitError, "registran el adaptador cursor"):
            adaptadores.instalados()

    def test_un_agente_sin_adaptador_lista_los_instalados(self) -> None:
        with self.assertRaises(DevkitError) as error:
            adaptadores.modulo("cursor")

        self.assertIn("cursor", str(error.exception))
        self.assertIn("instalados: agents-md, claude", str(error.exception))

    def test_retira_lo_de_un_plugin_instalado_que_el_destino_no_usa(self) -> None:
        self.registrar(adaptador("claude"), adaptador("cursor"))
        configuracion = {"global": {"agentes": ["claude"]}, "proyectos": {}}

        self.assertEqual(["cursor"], adaptadores.inactivos(configuracion, "global"))


if __name__ == "__main__":
    unittest.main()
