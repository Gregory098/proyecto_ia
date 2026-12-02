"""Pruebas SIN red de la U2.6 (Bloques 29 y 30): dataset, validadores, medición de formato y decisión."""
import json

import pytest
from google.genai import types

import dataset_tuning as ds
import decision as dec
import medir_formato as mf


# ---------------- Bloque 29: dataset ----------------
def test_hay_al_menos_10_ejemplos_y_mas_de_una_categoria():
    assert len(ds.examples) >= 10
    assert len(ds.chequear_balance(ds.ejemplos_raw, "categoria")) >= 2


def test_dataset_real_no_tiene_problemas():
    assert ds.validar_dataset(ds.examples, ds.CLAVES_ESPERADAS) == []
    assert ds.validar_valores(ds.examples) == []


def test_ninguna_categoria_domina_de_forma_extrema():
    cuentas = ds.chequear_balance(ds.ejemplos_raw, "categoria").values()
    assert max(cuentas) / min(cuentas) <= 2


def test_cubre_las_tres_categorias_del_enrutamiento():
    assert set(ds.chequear_balance(ds.ejemplos_raw, "categoria")) == set(ds.CATEGORIAS)


def test_los_outputs_son_json_exactos_con_json_dumps():
    for (_, salida), ej in zip(ds.ejemplos_raw, ds.examples):
        assert ej.output == json.dumps(salida, ensure_ascii=False)


def test_validador_detecta_dataset_roto_igual_que_la_guia():
    rotos = ds.examples + [
        types.TuningExample(text_input="", output='{"categoria": "queja"}'),
        types.TuningExample(text_input=ds.ejemplos_raw[0][0], output="no es json"),
    ]
    problemas = ds.validar_dataset(rotos, ds.CLAVES_ESPERADAS)
    assert len(problemas) == 4
    assert "ejemplo 15: text_input vacio" in problemas
    assert 'ejemplo 15: output no tiene la clave "urgencia"' in problemas
    assert "ejemplo 16: text_input duplicado" in problemas
    assert "ejemplo 16: output no es JSON valido" in problemas


def test_validador_detecta_output_vacio_y_comillas_simples():
    malos = [
        types.TuningExample(text_input="a", output=""),
        types.TuningExample(text_input="b", output="{'categoria': 'queja'}"),
    ]
    problemas = ds.validar_dataset(malos, ds.CLAVES_ESPERADAS)
    assert "ejemplo 0: output vacio" in problemas
    assert "ejemplo 1: output no es JSON valido" in problemas


def test_validar_valores_atrapa_mayusculas_y_valores_inventados():
    malos = [types.TuningExample(text_input="x", output='{"categoria": "Queja", "urgencia": "urgente"}')]
    problemas = ds.validar_valores(malos)
    assert len(problemas) == 2


def test_el_trabajo_de_tuning_se_construye_como_peft_sin_llamar_a_la_api():
    dataset, config = ds.construir_trabajo_tuning(ds.examples)
    assert len(dataset.examples) == len(ds.examples)
    assert config.tuning_mode == types.TuningMode.TUNING_MODE_PEFT_ADAPTER
    assert config.adapter_size == types.AdapterSize.ADAPTER_SIZE_FOUR


# ---------------- Bloque 30: medición de formato ----------------
@pytest.mark.parametrize("texto,motivo", [
    ('```json\n{"categoria": "queja", "urgencia": "alta"}\n```', "envuelto en markdown"),
    ("Claro: es una queja", "no es JSON valido"),
    ('["queja"]', "no es un objeto JSON"),
    ('{"categoria": "queja"}', "claves distintas a las esperadas"),
    ('{"categoria": "queja", "urgencia": "alta", "extra": 1}', "claves distintas a las esperadas"),
    ('{"categoria": "Queja", "urgencia": "alta"}', "valor fuera de la lista permitida"),
    ("", "no es JSON valido"),
])
def test_evaluar_respuesta_rechaza_cada_incumplimiento(texto, motivo):
    r = mf.evaluar_respuesta(texto)
    assert r["cumple"] is False and r["motivo"] == motivo


def test_evaluar_respuesta_acepta_el_formato_correcto():
    r = mf.evaluar_respuesta('{"categoria": "queja", "urgencia": "alta"}')
    assert r == {"cumple": True, "motivo": None, "categoria": "queja"}


def test_la_muestra_son_20_y_no_repite_mensajes_del_dataset():
    assert len(mf.MUESTRA_MEDICION) == 20
    entrenamiento = {t for t, _ in ds.ejemplos_raw}
    assert not entrenamiento & {m for m, _ in mf.MUESTRA_MEDICION}


def test_medir_con_modelo_perfecto_no_reporta_problema():
    esperadas = {m: c for m, c in mf.MUESTRA_MEDICION}

    def invocar(prompt):
        mensaje = prompt.split("Mensaje: ", 1)[1]
        return json.dumps({"categoria": esperadas[mensaje], "urgencia": "media"})

    r = mf.medir(invocar)
    assert r["fallos_formato"] == 0 and r["hay_problema_de_formato"] is False
    assert r["categoria_correcta_entre_validas"] == "20/20"


def test_medir_cuenta_fallos_y_aplica_el_umbral_de_3():
    llamadas = {"n": 0}

    def invocar(prompt):
        llamadas["n"] += 1
        if llamadas["n"] <= 2:
            return "```json\n{}\n```"  # 2 fallos: todavía NO alcanza el umbral
        return '{"categoria": "pregunta", "urgencia": "baja"}'

    r = mf.medir(invocar)
    assert r["fallos_formato"] == 2 and r["hay_problema_de_formato"] is False
    tres = {"n": 0}

    def invocar3(prompt):
        tres["n"] += 1
        return "texto libre" if tres["n"] <= 3 else '{"categoria": "queja", "urgencia": "alta"}'

    r3 = mf.medir(invocar3)
    assert r3["fallos_formato"] == 3 and r3["porcentaje_fallos"] == 15.0
    assert r3["hay_problema_de_formato"] is True
    assert r3["motivos"] == {"no es JSON valido": 3}


def test_una_llamada_caida_NO_cuenta_como_fallo_de_formato():
    def invocar(prompt):
        raise TimeoutError("sin red")

    r = mf.medir(invocar, reintentos=1)
    assert r["errores_llamada"] == 20 and r["respondidas"] == 0
    assert r["fallos_formato"] == 0 and r["hay_problema_de_formato"] is False


def test_un_error_pasajero_se_reintenta_y_la_respuesta_cuenta():
    estado = {"n": 0}

    def invocar(prompt):
        estado["n"] += 1
        if estado["n"] == 1:
            raise RuntimeError("429")  # solo falla el primer intento
        return '{"categoria": "queja", "urgencia": "alta"}'

    r = mf.medir(invocar, reintentos=2)
    assert r["errores_llamada"] == 0 and r["respondidas"] == 20 and r["fallos_formato"] == 0


# ---------------- Bloque 30: método de decisión ----------------
CASO2 = {"informacion_cambia_seguido": False, "problema_de_formato_o_tono": True,
         "dataset_grande_y_de_calidad": True, "presupuesto_limitado_o_iterar_rapido": False,
         "necesita_multiples_variantes": False}
CASO1 = {"informacion_cambia_seguido": True, "problema_de_formato_o_tono": True,
         "dataset_grande_y_de_calidad": False, "presupuesto_limitado_o_iterar_rapido": True,
         "necesita_multiples_variantes": False}


def test_el_empate_se_reporta_completo_como_en_la_guia():
    puntos, ganadoras = dec.recomendar_estrategia(CASO2)
    assert puntos == {"RAG": 0, "Fine-tuning completo": 3, "PEFT": 3}
    assert ganadoras == ["Fine-tuning completo", "PEFT"]


def test_caso_con_ganador_claro():
    puntos, ganadoras = dec.recomendar_estrategia(CASO1)
    assert puntos == {"RAG": 5, "Fine-tuning completo": 1, "PEFT": 3}
    assert ganadoras == ["RAG"]


def test_sensibilidad_del_empate_cambia_en_las_cinco_respuestas():
    _, base = dec.recomendar_estrategia(CASO2)
    lineas = dec.analisis_sensibilidad(CASO2, base)
    assert len(lineas) == 5 and all("[CAMBIA]" in l for l in lineas)


def test_respuestas_se_calculan_de_la_medicion_y_del_dataset():
    medicion = {"hay_problema_de_formato": False, "fallos_formato": 0, "total": 20,
                "porcentaje_fallos": 0.0, "umbral_fallos": 3}
    r, evidencia = dec.construir_respuestas(medicion, num_ejemplos=15)
    assert r["problema_de_formato_o_tono"] is False
    assert r["dataset_grande_y_de_calidad"] is False  # 15 < 200
    assert len(evidencia) == 5
    r200, _ = dec.construir_respuestas(medicion, num_ejemplos=200)
    assert r200["dataset_grande_y_de_calidad"] is True


def test_esqueleto_tiene_las_cuatro_secciones_en_orden_y_marca_el_empate():
    puntos, ganadoras = dec.recomendar_estrategia(CASO2)
    texto = dec.generar_esqueleto_decision("problema X", puntos, ganadoras, ["evidencia 1"])
    posiciones = [texto.index(s) for s in ("## 1. El problema", "## 2. Resultado", "## 3. Tecnica", "## 4. Que necesitarias")]
    assert posiciones == sorted(posiciones)
    assert "**Empate entre: Fine-tuning completo, PEFT**" in texto
    assert "evidencia 1" in texto and "[COMPLETAR" in texto


def test_esqueleto_sin_empate_nombra_la_tecnica():
    puntos, ganadoras = dec.recomendar_estrategia(CASO1)
    texto = dec.generar_esqueleto_decision("p", puntos, ganadoras)
    assert "Empate" not in texto and "por que RAG responde" in texto


def test_decision_se_niega_a_usar_una_medicion_con_llamadas_caidas(tmp_path):
    ruta = tmp_path / "m.json"
    ruta.write_text(json.dumps({"errores_llamada": 1, "hay_problema_de_formato": True}))
    with pytest.raises(SystemExit) as e:
        dec.leer_medicion(str(ruta))
    assert "vuelve a ejecutar" in str(e.value)


def test_leer_medicion_sin_archivo_da_mensaje_claro(tmp_path):
    with pytest.raises(SystemExit) as e:
        dec.leer_medicion(str(tmp_path / "no_existe.json"))
    assert "medir_formato.py" in str(e.value)
