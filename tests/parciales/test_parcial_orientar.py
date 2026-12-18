"""Pruebas parciales de orientar: arma el texto y cita solo lo recuperado."""
from servicio.logica import orientar

ENCONTRADAS = [
    {"fuente": "a.md", "palabras": ("x",), "texto": "Primero."},
    {"fuente": "b.md", "palabras": ("y",), "texto": "Segundo."},
]


def test_une_los_textos_y_cita_sus_fuentes():
    assert orientar("laboral", ENCONTRADAS) == (
        "Primero. Segundo.",
        ["a.md", "b.md"],
    )


def test_solo_cita_lo_que_recibio():
    assert orientar("laboral", ENCONTRADAS[:1])[1] == ["a.md"]


def test_sin_orientacion_y_materia_juridica_deriva_al_abogado():
    texto, fuentes = orientar("laboral", [])
    assert fuentes == []
    assert "abogado" in texto


def test_sin_orientacion_y_materia_otra_dice_que_no_es_juridico():
    assert orientar("otra", []) == (
        "La consulta no parece un caso jurídico.",
        [],
    )


def test_contrato_devuelve_un_texto_no_vacio_y_una_lista_de_textos():
    for materia, encontradas in (
        ("laboral", ENCONTRADAS),
        ("laboral", []),
        ("otra", []),
    ):
        texto, fuentes = orientar(materia, encontradas)
        assert isinstance(texto, str) and texto != ""
        assert isinstance(fuentes, list)
        assert all(isinstance(f, str) for f in fuentes)
        assert len(fuentes) == len(encontradas)
