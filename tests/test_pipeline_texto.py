import pytest
from pipeline_texto import limpiar_texto, tokenizar, procesar_texto, vectorizar


def test_procesar_texto_normaliza_mayusculas_y_puntuacion():
    assert procesar_texto("El Cielo, es AZUL!") == ["el", "cielo", "es", "azul"]


def test_procesar_texto_solo_puntuacion_devuelve_lista_vacia():
    assert procesar_texto("¡¡¡...!!!") == []


def test_limpiar_texto_conserva_tildes_y_enie():
    assert limpiar_texto("¡Niño, canción!") == "niño canción"


def test_limpiar_texto_conserva_numeros():
    assert procesar_texto("Tiene 3 gatos.") == ["tiene", "3", "gatos"]


def test_limpiar_texto_colapsa_espacios_y_saltos_de_linea():
    assert limpiar_texto("  hola \n\n   mundo  ") == "hola mundo"


def test_limpiar_texto_elimina_emojis_como_puntuacion():
    assert procesar_texto("genial 😀") == ["genial"]


@pytest.mark.parametrize("valor", [None, 42, ["texto"]])
def test_limpiar_texto_rechaza_tipos_que_no_son_texto(valor):
    with pytest.raises(TypeError):
        limpiar_texto(valor)


def test_tokenizar_texto_vacio():
    assert tokenizar("") == []


def test_vectorizar_cuenta_repeticiones():
    assert vectorizar(["el", "gato", "el"]) == {"el": 2, "gato": 1}
