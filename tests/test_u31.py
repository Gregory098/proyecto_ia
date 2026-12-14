"""Pruebas de los verificadores de la Ficha de Diseno Funcional (U3.1).

Cada prueba fija un resultado que el documento de la unidad promete (por
ejemplo, "71.0 h pedidas, 10.0 h de presupuesto") o un defecto que el
verificador debe detectar. Se ejecutan sin red y sin clave de API.
"""
import re
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import crear_ficha  # noqa: E402
import diagrama  # noqa: E402
import ficha_datos  # noqa: E402
import presupuesto_alcance as pa  # noqa: E402
import verificar_ficha  # noqa: E402
import verificar_ficha_completa as vfc  # noqa: E402

FICHA = RAIZ / "docs" / "ficha_diseno_funcional.md"
REVISION = RAIZ / "docs" / "revision_alcance.md"


@pytest.fixture
def en_raiz(monkeypatch):
    monkeypatch.chdir(RAIZ)


def _f(id_, horas, capa, tipo, novedad, real):
    return {"id": id_, "horas": horas, "capa": capa, "nombre": id_,
            "tipo": tipo, "novedad": novedad, "sistema_real": real}


# Lista de la leccion "Como acotar un proyecto ambicioso" (71 h pedidas)
LISTA_LECCION = [
    _f("RF-01", 2, "api", "imprescindible", True, False),
    _f("RF-02", 2, "rag", "imprescindible", False, False),
    _f("RF-03", 2, "contenedor", "imprescindible", True, False),
    _f("RF-04", 10, "otra", "imprescindible", True, True),
    _f("RF-05", 2, "otra", "deseable", False, False),
    _f("RF-06", 3, "otra", "deseable", False, False),
    _f("RF-07", 8, "otra", "deseable", True, True),
    _f("RF-08", 12, "otra", "deseable", True, False),
    _f("RF-09", 6, "otra", "deseable", True, False),
    _f("RF-10", 4, "otra", "deseable", False, False),
]


# ---------------------------------------------------------------- presupuesto
def test_presupuesto_neto_es_10_horas():
    assert pa.presupuesto() == 10.0


def test_la_leccion_pide_71_horas_y_el_mvp_cabe_en_10(monkeypatch):
    monkeypatch.setattr(pa, "HORAS_DISPONIBLES", 20)
    pedido = sum(pa.horas_reales(f) for f in LISTA_LECCION)
    dentro, fuera, usado = pa.recortar(LISTA_LECCION)
    assert pedido == 71.0
    assert usado == 10.0
    assert [f["id"] for f in dentro] == ["RF-02", "RF-01", "RF-03", "RF-05"]
    motivos = {f["id"]: m for f, m in fuera}
    assert motivos["RF-04"] == "requiere datos o sistemas reales"
    assert motivos["RF-07"] == "requiere datos o sistemas reales"
    assert motivos["RF-06"] == "no cabe en el presupuesto"


def test_sin_contenedor_avisa_capa_sin_cubrir(capsys):
    sin = [f for f in LISTA_LECCION if f["id"] != "RF-03"]
    pa.informe(sin)
    salida = capsys.readouterr().out
    assert "Pedido: 68.0 h" in salida
    assert "capas obligatorias sin cubrir: contenedor" in salida


def test_con_15_horas_el_contenedor_no_cabe(monkeypatch, capsys):
    monkeypatch.setattr(pa, "HORAS_DISPONIBLES", 15)
    pa.informe(LISTA_LECCION)
    salida = capsys.readouterr().out
    assert "Presupuesto: 7.5 h (9.5 veces lo disponible)" in salida
    assert "RF-03 RF-03 -> no cabe en el presupuesto" in salida
    assert "capas obligatorias sin cubrir: contenedor" in salida


def test_un_sistema_real_se_descarta_aunque_sea_imprescindible():
    dentro, fuera, _ = pa.recortar(LISTA_LECCION)
    assert "RF-04" not in [f["id"] for f in dentro]


def test_lista_de_lex_innova_cubre_las_tres_capas(capsys):
    dentro, _, usado = pa.recortar(pa.funcionalidades)
    assert usado == 10.0
    assert {f["capa"] for f in dentro} >= pa.CAPAS_OBLIGATORIAS
    pa.informe(pa.funcionalidades)
    assert "Las tres capas obligatorias estan cubiertas." in capsys.readouterr().out


# -------------------------------------------------------------- crear_ficha
def test_crear_ficha_no_sobrescribe(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    crear_ficha.main()
    assert (tmp_path / crear_ficha.RUTA).exists()
    with pytest.raises(SystemExit) as error:
        crear_ficha.main()
    assert "no se sobrescribe" in str(error.value)


def test_el_esqueleto_falla_con_tres_errores(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    errores, _ = verificar_ficha.verificar(crear_ficha.ESQUELETO)
    assert errores == [
        "la seccion 1 todavia tiene marcas [COMPLETAR]",
        "la seccion 2 todavia tiene marcas [COMPLETAR]",
        "la seccion 3 todavia tiene marcas [COMPLETAR]",
    ]


# ------------------------------------------------------ la ficha de verdad
def test_la_ficha_real_pasa_el_verificador_completo(en_raiz):
    resultado = subprocess.run(
        [sys.executable, "verificar_ficha_completa.py"],
        capture_output=True, text=True, cwd=RAIZ,
    )
    assert resultado.returncode == 0, resultado.stdout
    assert "Ficha verificada: las cinco secciones son coherentes" in resultado.stdout
    assert "AVISO" not in resultado.stdout


def test_el_problema_no_nombra_la_solucion(en_raiz):
    errores, avisos = verificar_ficha.verificar(FICHA.read_text(encoding="utf-8"))
    assert errores == []
    assert avisos == []


def test_las_horas_de_los_hitos_no_pasan_del_tope(en_raiz):
    ficha = ficha_datos.cargar(str(FICHA))
    total = sum(h["horas"] for h in ficha["hitos"])
    assert total <= ficha["disponibles"] - ficha["margen"]


def test_el_plan_coincide_con_el_presupuesto(en_raiz):
    """H1 a H4 deben sumar lo que el script de presupuesto deja dentro."""
    ficha = ficha_datos.cargar(str(FICHA))
    construccion = sum(h["horas"] for h in ficha["hitos"] if h["id"] != "H5")
    _, _, usado = pa.recortar(pa.funcionalidades)
    assert construccion == usado
    reserva = ficha["disponibles"] * pa.RESERVA_PRUEBAS_DOCS
    h5 = next(h for h in ficha["hitos"] if h["id"] == "H5")
    assert h5["horas"] == reserva


def test_los_nombres_de_la_seccion_3_coinciden_con_el_diagrama(en_raiz):
    seccion3 = verificar_ficha.leer_secciones(
        FICHA.read_text(encoding="utf-8"))[3][1]
    rotulos = " ".join(diagrama.ETIQUETAS.values())

    def como_palabra(nombre, texto):
        # "Chroma" no vale si el rotulo dice "ChromaDB": el nombre es identico
        return re.search(rf"(?<!\w){re.escape(nombre)}(?!\w)", texto)

    for nombre in [*diagrama.ETIQUETAS, "LangChain"]:
        assert como_palabra(nombre, seccion3), f"{nombre} no esta en la seccion 3"
        assert como_palabra(nombre, rotulos), f"{nombre} no esta en el diagrama"
    assert (RAIZ / "docs" / "diagrama_arquitectura.png").exists()


def test_la_seccion_3_describe_la_arquitectura_real(en_raiz):
    seccion3 = verificar_ficha.leer_secciones(
        FICHA.read_text(encoding="utf-8"))[3][1]
    assert "vectorstore/" in seccion3
    assert "indice/" not in seccion3
    assert "manual_politicas.pdf" not in seccion3


# ------------------------------------------- defectos que se deben detectar
def _ficha_con_defectos():
    texto = FICHA.read_text(encoding="utf-8")
    lineas = [
        l for l in texto.splitlines()
        if not l.startswith(("- CA-05", "- CA-11"))   # RF-03 sin criterio
    ]
    texto = "\n".join(lineas) + "\n"
    texto = texto.replace("- H5 (6 h)", "- H5 (8 h)")        # pasa del tope
    texto = texto.replace("Se comprueba con: CA-05, CA-11.",
                          "Se comprueba con: pruebas manuales.")
    texto = texto.replace("Se comprueba con: CA-06, CA-07, CA-09.",
                          "Se comprueba con: CA-06, CA-07.")  # CA-09 huerfano
    return texto


def test_detecta_los_cuatro_defectos_de_la_ficha_de_practica(tmp_path):
    ruta = tmp_path / "ficha.md"
    ruta.write_text(_ficha_con_defectos(), encoding="utf-8")
    ficha = ficha_datos.cargar(str(ruta))
    errores, _ = vfc.verificar_criterios(ficha)
    errores += vfc.verificar_plan(ficha)
    assert "RF-03 no tiene criterio de aceptacion" in errores
    assert "los hitos suman 18.0 h y el tope es 16.0 h" in errores
    assert "H4 no tiene criterio de aceptacion" in errores
    assert "CA-09 no lo comprueba ningun hito" in errores


def test_un_rnf_sin_numero_es_error():
    texto = (FICHA.read_text(encoding="utf-8")
             .replace("en menos de 8 segundos en al menos 9 de cada 10",
                      "rapido en la mayoria de los"))
    errores, _ = verificar_ficha.verificar(texto)
    assert "RNF-01 no tiene ningun numero: no se puede comprobar" in errores


def test_un_rf_en_dos_cajones_es_error(en_raiz):
    texto = FICHA.read_text(encoding="utf-8").replace(
        "Deseable: RF-04, RF-05", "Deseable: RF-04, RF-05, RF-01")
    errores, _ = verificar_ficha.verificar(texto)
    assert "RF-01 debe estar en exactamente un cajon (esta en 2)" in errores


def test_mas_de_cinco_imprescindibles_es_error(en_raiz):
    texto = FICHA.read_text(encoding="utf-8").replace(
        "Imprescindible: RF-01, RF-02, RF-03",
        "Imprescindible: RF-01, RF-02, RF-03, RF-04, RF-05, RF-06")
    errores, _ = verificar_ficha.verificar(texto)
    assert any("imprescindibles" in e for e in errores)


def test_nombrar_la_solucion_en_el_problema_es_solo_aviso(en_raiz):
    texto = FICHA.read_text(encoding="utf-8").replace(
        "Las personas y las empresas que enfrentan un problema jurídico",
        "Las personas y las empresas que necesitan un chatbot para un problema jurídico")
    errores, avisos = verificar_ficha.verificar(texto)
    assert errores == []
    assert "el problema menciona la solucion ('chatbot')" in avisos


# ------------------------------------------------------ registro de revision
REVISION_VALIDA = """# Revisión del alcance
Revisor: Alguien (autorrevisión)
Fecha: 2026-12-09

- Hallazgo 1 (criterio 4): algo.
  Decisión: aceptado. Cambio: algo.

- Hallazgo 2: otra cosa.
  Decisión: rechazado. Motivo: porque si.
"""


def test_revision_valida(tmp_path):
    ruta = tmp_path / "r.md"
    ruta.write_text(REVISION_VALIDA, encoding="utf-8")
    assert vfc.verificar_revision(str(ruta)) == []


@pytest.mark.parametrize("cambio", [
    ("  Decisión: aceptado", " Decisión: aceptado"),        # un espacio
    ("  Decisión: aceptado", "    Decisión: aceptado"),     # cuatro espacios
    ("  Decisión: aceptado", "\tDecisión: aceptado"),        # tabulador
    ("  Decisión: aceptado", "  Decision: aceptado"),        # sin tilde
    ("  Decisión: aceptado", "  Decisión: Aceptado"),        # mayuscula
])
def test_revision_con_formato_incorrecto_falla(tmp_path, cambio):
    ruta = tmp_path / "r.md"
    ruta.write_text(REVISION_VALIDA.replace(*cambio), encoding="utf-8")
    assert vfc.verificar_revision(str(ruta)) == [
        "cada hallazgo necesita su linea 'Decisión:'"
    ]


def test_revision_con_un_solo_hallazgo_falla(tmp_path):
    ruta = tmp_path / "r.md"
    ruta.write_text(
        "# R\n- Hallazgo 1: x.\n  Decisión: aplazado. Luego.\n",
        encoding="utf-8")
    assert vfc.verificar_revision(str(ruta)) == ["hay 1 hallazgos y se piden 2"]


def test_falta_el_registro_de_revision(tmp_path):
    errores = vfc.verificar_revision(str(tmp_path / "no_existe.md"))
    assert errores and errores[0].startswith("falta ")


def test_el_registro_real_es_valido(en_raiz):
    assert vfc.verificar_revision(str(REVISION)) == []
