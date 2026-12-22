import tempfile
import tomllib
import unittest
from pathlib import Path

from test_config import Repositorios

from abitech_devkit import biblioteca, config
from abitech_devkit.adaptadores import claude, validador_claude
from abitech_devkit.errores import DevkitError


def escribir(ruta: Path, texto: str = "x") -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


def como_cargada(configuracion: dict) -> dict:
    """La configuración hecha a mano con lo que `config.cargar` le suma para revisarla."""
    escrito = {clave: valor for clave, valor in configuracion.items()
               if clave not in ("proyectos", "contexto", "carpetas", "sin_destino")}
    proyectos = {etiqueta: {clave: valor for clave, valor in entrada.items() if clave != "destino"}
                 for etiqueta, entrada in configuracion["proyectos"].items()}
    return {**configuracion, "escrito": {**escrito, "proyectos": proyectos}, "raiz": configuracion["contexto"].raiz}


def generales(configuracion: dict) -> list[str]:
    return biblioteca.generales(biblioteca.revisar(configuracion), configuracion["proyectos"])


class Biblioteca(unittest.TestCase):
    """Una biblioteca, unos perfiles y un proyecto en carpetas temporales."""

    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp())
        self.biblioteca = self.raiz / "library"
        self.perfiles = self.raiz / "profiles"
        self.proyecto = self.raiz / "proyecto"
        for regla in ("laravel", "inertia", "vue", "blade", "octane", "skeleton", "ux-ui"):
            escribir(self.biblioteca / f"tech/backend/{regla}.md", regla)
        escribir(self.biblioteca / "practices/branching/trunk-based.md", "trunk")
        escribir(self.biblioteca / "practices/branching/environment-branches.md", "ramas")
        escribir(self.biblioteca / "skills/creating-laravel-endpoints/SKILL.md")
        config.escribir_json(self.perfiles / "laravel-base.json", {"reglas": ["laravel"]})
        config.escribir_json(self.perfiles / "laravel-inertia-vue.json", {
            "extends": ["laravel-base"], "reglas": ["inertia", "vue", "blade"],
            "skills": ["creating-laravel-endpoints"]})
        self.proyecto.mkdir()

    def configuracion(self, **proyecto) -> dict:
        return {"global": {"destino": str(self.raiz / "home"), "rutas": []},
                "proyectos": {"demo": {"destino": str(self.proyecto), "modo": "privado", **proyecto}},
                "contexto": config.Contexto(self.raiz)}


class ResolverEleccionTest(Biblioteca):
    def test_extends_hereda_y_aplica_mas_y_menos(self) -> None:
        configuracion = self.configuracion(extends=["laravel-inertia-vue"], mas=["octane"], menos=["blade"])

        eleccion = biblioteca.eleccion(configuracion, "demo")

        self.assertEqual(["inertia", "laravel", "octane", "vue"], eleccion["reglas"])
        self.assertEqual(["creating-laravel-endpoints"], eleccion["skills"])

    def test_un_ciclo_entre_perfiles_es_un_error(self) -> None:
        config.escribir_json(self.perfiles / "a.json", {"extends": ["b"]})
        config.escribir_json(self.perfiles / "b.json", {"extends": ["a"]})

        with self.assertRaisesRegex(DevkitError, "ciclo"):
            biblioteca.eleccion(self.configuracion(extends=["a"]), "demo")

    def test_sin_perfil_lleva_solo_lo_de_mas(self) -> None:
        configuracion = self.configuracion(mas=["laravel", "vue", "creating-laravel-endpoints"])

        self.assertEqual(["tech/laravel.md", "tech/vue.md", "skills/creating-laravel-endpoints"],
                         biblioteca.piezas_de(configuracion, "demo"))

    def test_el_formato_stack_ya_no_se_acepta(self) -> None:
        errores = biblioteca.revisar(como_cargada(self.configuracion(stack={"reglas": ["laravel"]})))

        self.assertIn("demo: clave desconocida «stack»", errores)

    def test_las_practicas_se_copian_al_proyecto(self) -> None:
        configuracion = self.configuracion(extends=["laravel-base"], practicas=["branching/trunk-based"])

        claude.sincronizar_biblioteca(configuracion, "demo", self.proyecto, "apply")

        self.assertEqual("trunk", (self.proyecto / ".claude/rules/practices/branching/trunk-based.md")
                         .read_text(encoding="utf-8"))

    def test_una_practica_que_ya_no_se_elige_se_quita(self) -> None:
        escribir(self.proyecto / ".claude/rules/practices/branching/environment-branches.md")
        configuracion = self.configuracion(extends=["laravel-base"], practicas=["branching/trunk-based"])

        claude.sincronizar_biblioteca(configuracion, "demo", self.proyecto, "apply")

        self.assertFalse((self.proyecto / ".claude/rules/practices/branching/environment-branches.md").exists())


class RevisarConfiguracionTest(Biblioteca):
    def test_un_nombre_que_no_existe_en_la_biblioteca_es_error(self) -> None:
        errores = biblioteca.revisar(como_cargada(self.configuracion(extends=["laravel-base"], mas=["angular"])))

        self.assertIn("demo: «angular» no es una regla, una skill ni un servidor MCP de la biblioteca", errores)

    def test_una_clave_desconocida_es_error(self) -> None:
        errores = biblioteca.revisar(como_cargada(self.configuracion(extends=["laravel-base"], perfil="react")))

        self.assertIn("demo: clave desconocida «perfil»", errores)

    def test_falta_una_regla_que_otra_requiere(self) -> None:
        config.escribir_json(self.biblioteca / "catalog.json", {"tech/ux-ui": {"requiere": ["tech/skeleton"]}})

        errores = biblioteca.revisar(como_cargada(self.configuracion(extends=["laravel-base"], mas=["ux-ui"])))

        self.assertIn("demo: tech/ux-ui requiere tech/skeleton", errores)

    def test_dos_practicas_que_chocan(self) -> None:
        config.escribir_json(self.biblioteca / "catalog.json", {"practices/branching/trunk-based": {
            "choca_con": ["practices/branching/environment-branches"]}})
        configuracion = self.configuracion(
            extends=["laravel-base"], practicas=["branching/trunk-based", "branching/environment-branches"])

        errores = biblioteca.revisar(como_cargada(configuracion))

        self.assertIn("demo: practices/branching/trunk-based choca con "
                      "practices/branching/environment-branches", errores)

    def test_un_proyecto_correcto_no_da_errores(self) -> None:
        self.assertEqual([], biblioteca.revisar(como_cargada(self.configuracion(extends=["laravel-inertia-vue"]))))

    def test_una_ruta_personal_fuera_de_rutas_es_un_error(self) -> None:
        configuracion = self.configuracion(extends=["laravel-base"])
        configuracion["global"]["rutas_personales"] = ["skills/tareas-internas"]

        errores = biblioteca.revisar(como_cargada(configuracion))

        self.assertIn("global: la ruta personal «skills/tareas-internas» no está en rutas", errores)

    def test_un_perfil_no_nombra_piezas_que_no_existen(self) -> None:
        config.escribir_json(self.perfiles / "roto.json", {"reglas": ["laravel", "angular"], "skills": ["nada"]})

        errores = biblioteca.revisar(como_cargada(self.configuracion(extends=["laravel-base"])))

        self.assertIn("perfil roto: «angular» no es una regla de la biblioteca", errores)
        self.assertIn("perfil roto: «nada» no es una skill de la biblioteca", errores)

    def test_el_catalogo_no_nombra_piezas_que_no_existen(self) -> None:
        config.escribir_json(self.biblioteca / "catalog.json", {
            "practices/branching/trunk-based": {"choca_con": ["practices/branching/git-flow"]},
            "tech/react": {}})

        errores = biblioteca.revisar(como_cargada(self.configuracion(extends=["laravel-base"])))

        self.assertIn("catálogo: practices/branching/git-flow no existe", errores)
        self.assertIn("catálogo: tech/react no existe", errores)


    def test_un_proyecto_con_nombre_reservado_es_un_error_general(self) -> None:
        for nombre in ("global", "todo"):
            with self.subTest(nombre=nombre):
                configuracion = self.configuracion(extends=["laravel-base"])
                configuracion["proyectos"] = {nombre: configuracion["proyectos"]["demo"]}

                errores = generales(como_cargada(configuracion))

                self.assertIn(f"proyecto «{nombre}»: el nombre está reservado para los objetivos "
                              "de los verbos (global, todo y .)", errores)

    def test_un_proyecto_con_nombre_fuera_del_patron_es_un_error(self) -> None:
        configuracion = self.configuracion(extends=["laravel-base"])
        configuracion["proyectos"] = {"api.v2": configuracion["proyectos"]["demo"]}

        self.assertIn("proyecto «api.v2»: el nombre solo admite letras, números, guion y guion bajo, "
                      "sin empezar por guion", generales(como_cargada(configuracion)))


class CasosDeLaBibliotecaTest(Biblioteca):
    def test_junta_solo_los_casos_de_lo_que_eligio(self) -> None:
        config.escribir_json(self.biblioteca / "practices/branching/trunk-based.cases.json",
                           [{"regla": "practices/branching/trunk-based", "nombre": "sin staging"}])
        config.escribir_json(self.biblioteca / "tech/backend/vue.cases.json",
                           [{"regla": "tech/vue", "nombre": "composition api"}])

        casos = biblioteca.casos_de_la_biblioteca(self.configuracion(mas=["laravel"], practicas=["branching/trunk-based"]),
                                            "demo")

        self.assertEqual(["sin staging"], [c["nombre"] for c in casos])


class EleccionVisibleYBloqueoTest(Biblioteca):
    def aplicar(self, configuracion: dict) -> None:
        escribir(self.raiz / "projects/demo/CLAUDE.md")
        claude.ejecutar("apply", "demo", configuracion)

    def test_genera_la_eleccion_para_la_ia(self) -> None:
        configuracion = self.configuracion(extends=["laravel-inertia-vue"], practicas=["branching/trunk-based"])

        self.aplicar(configuracion)

        texto = (self.proyecto / ".claude/rules/project/choices.md").read_text(encoding="utf-8")
        self.assertIn("branching/trunk-based", texto)
        self.assertNotIn("laravel-inertia-vue", texto)

    def test_la_eleccion_no_nombra_lo_que_no_viaja_con_el_proyecto(self) -> None:
        self.aplicar(self.configuracion(practicas=["branching/trunk-based"]))

        texto = (self.proyecto / ".claude/rules/project/choices.md").read_text(encoding="utf-8")
        for ajeno in ("devkit.toml", "abitech-devkit-config"):
            self.assertNotIn(ajeno, texto)

    def test_la_eleccion_generada_pasa_el_validador_sin_avisos(self) -> None:
        escribir(self.biblioteca / "practices/environments/local-uat-prod.md", "ambientes")
        escribir(self.biblioteca / "practices/release/tag.md", "etiqueta")
        practicas = ["branching/trunk-based", "environments/local-uat-prod", "release/tag"]
        self.aplicar(self.configuracion(practicas=practicas))

        informe = validador_claude.validar_proyecto(self.proyecto, {}, home=self.raiz / "home")

        self.assertEqual([], [aviso for aviso in informe.avisos if "choices.md" in aviso])
        texto = (self.proyecto / ".claude/rules/project/choices.md").read_text(encoding="utf-8")
        self.assertEqual([], [linea for linea in texto.splitlines() if len(linea) > 80])

    def test_un_perfil_sin_practicas_no_genera_eleccion(self) -> None:
        escribir(self.proyecto / ".claude/rules/project/choices.md", "vieja")

        self.aplicar(self.configuracion(extends=["laravel-inertia-vue"]))

        self.assertFalse((self.proyecto / ".claude/rules/project/choices.md").exists())

    def test_la_eleccion_no_repite_las_reglas_que_ya_cargan(self) -> None:
        self.aplicar(self.configuracion(mas=["laravel"], practicas=["branching/trunk-based"]))

        texto = (self.proyecto / ".claude/rules/project/choices.md").read_text(encoding="utf-8")
        self.assertIn("branching/trunk-based", texto)
        self.assertNotIn("laravel", texto)
        self.assertNotIn("Perfiles", texto)

    def test_sin_practicas_no_genera_eleccion(self) -> None:
        self.aplicar(self.configuracion(mas=["laravel"]))

        self.assertFalse((self.proyecto / ".claude/rules/project/choices.md").exists())

    def test_la_eleccion_generada_no_vuelve_al_repositorio(self) -> None:
        configuracion = self.configuracion(extends=["laravel-base"])
        self.aplicar(configuracion)

        claude.ejecutar("save", "demo", configuracion)

        self.assertFalse((self.raiz / "projects/demo/.claude/rules/project/choices.md").exists())

    def test_estado_avisa_que_la_biblioteca_cambio_desde_que_se_adopto(self) -> None:
        configuracion = self.configuracion(extends=["laravel-base"])
        self.aplicar(configuracion)
        bloqueo = tomllib.loads((self.raiz / "devkit.lock").read_text(encoding="utf-8"))
        self.assertIn("tech/laravel.md", bloqueo["proyectos"]["demo"]["biblioteca"])
        escribir(self.biblioteca / "tech/backend/laravel.md", "versión nueva")

        avisos = claude.sincronizar_biblioteca(configuracion, "demo", self.proyecto, "status")

        self.assertIn("biblioteca más nueva que lo adoptado: rules/tech/laravel.md", avisos)


class BloqueoTest(Repositorios):
    def test_lee_la_huella_del_bloqueo_de_la_organizacion(self) -> None:
        configuracion = self.cargar()

        self.assertEqual(self.organizacion.resolve() / "devkit.lock", biblioteca.ruta_del_bloqueo(configuracion, "ajeno"))
        self.assertEqual({"tech/octane.md": "b2"}, biblioteca.adoptado(configuracion, "ajeno"))

    def test_apply_escribe_la_huella_en_el_bloqueo_de_la_organizacion(self) -> None:
        configuracion = self.cargar()
        (self.central / "library/tech/backend").mkdir(parents=True)
        (self.central / "library/tech/backend/octane.md").write_text("octane", encoding="utf-8")

        biblioteca.escribir_bloqueo(configuracion, "ajeno")

        bloqueo = tomllib.loads((self.organizacion / "devkit.lock").read_text(encoding="utf-8"))
        self.assertEqual(["tech/octane.md"], list(bloqueo["proyectos"]["ajeno"]["biblioteca"]))
        self.assertTrue((self.organizacion / "devkit.lock").read_text(encoding="utf-8").startswith("#"))


if __name__ == "__main__":
    unittest.main()
