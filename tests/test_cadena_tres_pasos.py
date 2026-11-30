from unittest.mock import MagicMock

from langchain_core.messages import AIMessage

from cadena_tres_pasos import construir_cadena


def test_cadena_ejecuta_los_tres_pasos_en_orden():
    modelo = MagicMock()
    modelo.side_effect = [
        AIMessage(content="- despido sin carta\n- 4 años de antigüedad"),
        AIMessage(content="Materia: laboral. Falta: fecha exacta del despido."),
        AIMessage(content="- Materia: laboral\n- Orientación preliminar, no constituye asesoría jurídica."),
    ]
    resultado = construir_cadena(modelo).invoke({"relato": "me despidieron"})
    assert modelo.call_count == 3
    assert "laboral" in resultado


def test_salida_de_un_paso_llega_como_entrada_del_siguiente():
    modelo = MagicMock()
    modelo.side_effect = [
        AIMessage(content="HECHOS_UNICOS"),
        AIMessage(content="ANALISIS_UNICO"),
        AIMessage(content="FICHA"),
    ]
    construir_cadena(modelo).invoke({"relato": "x"})
    texto_paso2 = modelo.call_args_list[1].args[0].to_string()
    texto_paso3 = modelo.call_args_list[2].args[0].to_string()
    assert "HECHOS_UNICOS" in texto_paso2
    assert "ANALISIS_UNICO" in texto_paso3


def test_resultado_final_es_texto_no_mensaje():
    modelo = MagicMock()
    modelo.side_effect = [AIMessage(content="a"), AIMessage(content="b"), AIMessage(content="c")]
    assert isinstance(construir_cadena(modelo).invoke({"relato": "x"}), str)
