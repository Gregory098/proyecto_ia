from pathlib import Path

import rubrica_gate3 as r
import verificar_gate3 as g


def perfectos():
    return {f: (1, 1) for f in g.FUENTES}


def test_los_pesos_suman_cien():
    assert sum(c["peso"] for c in r.CRITERIOS) == 100


def test_son_ocho_criterios_y_cuatro_no_compensables():
    assert len(r.CRITERIOS) == 8
    assert len(r.NO_COMPENSABLES) == 4


def test_el_umbral_es_el_de_la_escala_con_60_de_exigencia():
    assert r.UMBRAL == 60
    assert g.nota(60) == 4.0
    assert g.nota(100) == 7.0
    assert round(g.nota(80), 1) == 5.5


def test_toda_fuente_de_la_rubrica_tiene_un_comando_y_viceversa():
    de_la_rubrica = set()
    for c in r.CRITERIOS + r.NO_COMPENSABLES:
        de_la_rubrica |= set(c["fuentes"])
    assert de_la_rubrica == set(g.FUENTES)


def test_cada_comando_apunta_a_un_archivo_que_existe():
    for nombre, (orden, _) in g.FUENTES.items():
        archivos = [a for a in orden if a.endswith(".py") and a != g.PY]
        assert archivos or "-m" in orden, nombre
        for a in archivos:
            assert Path(a).is_file(), f"{nombre}: falta {a}"


def test_los_entregables_de_la_rubrica_existen():
    assert g.entregables_que_faltan() == []


def test_con_todo_cumplido_el_puntaje_es_cien():
    puntaje = sum(p for _, p, _ in g.puntuar(perfectos()))
    assert puntaje == 100


def test_una_fuente_a_medias_resta_solo_su_parte():
    resultados = perfectos()
    resultados["readme"] = (4, 8)
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 5 * (0.5 + 1) / 2
    assert por_id["C1"] == 10


def test_un_criterio_sin_evidencia_vale_cero():
    resultados = {f: v for f, v in perfectos().items()
                  if f not in ("readme", "transferencia")}
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 0


def test_un_secreto_expuesto_no_se_compensa_con_el_resto():
    resultados = perfectos()
    resultados["secretos"] = (4, 5)
    fallan = g.no_compensables_que_fallan(resultados)
    assert [nc["id"] for nc, _ in fallan] == ["NC-4"]
    assert g.decidir(95.0, fallan, [])[0] == "NO APRUEBA"


def test_un_servicio_roto_no_se_compensa_con_el_resto():
    resultados = perfectos()
    resultados["servicio"] = (5, 6)
    fallan = g.no_compensables_que_fallan(resultados)
    assert [nc["id"] for nc, _ in fallan] == ["NC-2"]
    assert g.decidir(97.0, fallan, [])[0] == "NO APRUEBA"


def test_sin_evidencia_de_un_no_compensable_tambien_falla():
    resultados = perfectos()
    del resultados["secretos"]
    fallan = g.no_compensables_que_fallan(resultados)
    assert "sin evidencia" in fallan[0][1]
    # lo que solo confirma el evaluador no lo decide ningun programa
    assert "NC-3" not in [nc["id"] for nc, _ in fallan]
    assert [i for i, _ in g.confirma_el_evaluador()] == ["NC-3", "NC-4"]


def test_llegar_al_umbral_no_basta_si_algo_no_se_compensa():
    fallan = [(r.NO_COMPENSABLES[0], "falla frio")]
    assert g.decidir(65.0, fallan, [])[0] == "NO APRUEBA"


def test_bajo_el_umbral_no_aprueba():
    veredicto, motivo = g.decidir(59.9, [], [])
    assert veredicto == "NO APRUEBA"
    assert "60" in motivo


def test_sin_docker_nunca_aprueba_del_todo():
    assert g.decidir(100.0, [], ["stack"])[0] == "PROVISIONAL"
    assert g.decidir(100.0, [], [])[0] == "APRUEBA"


def test_pytest_se_lee_como_pasadas_y_total():
    salida = "1 failed, 336 passed, 4 warnings in 8.65s"
    assert g.leer_cifras(salida, 1, es_pytest=True) == (336, 337)


def test_un_verificador_se_lee_por_su_cuenta():
    salida = "PASA A\n\n7 de 8 comprobaciones cumplidas\n"
    assert g.leer_cifras(salida, 1) == (7, 8)


def test_si_el_codigo_falla_aunque_la_cuenta_cumpla_resta_uno():
    salida = "8 de 8 comprobaciones cumplidas\n"
    cumplidas, total = g.leer_cifras(salida, 1)
    assert cumplidas != total


def test_sin_cuenta_manda_el_codigo_de_salida():
    assert g.leer_cifras("sin cuenta", 0) == (1, 1)
    assert g.leer_cifras("sin cuenta", 1) == (0, 1)


def test_la_primera_causa_junta_las_lineas_con_sangria():
    salida = "PASA A\nFALLA GUION-5 cifras -> dice 1\n      y hay 2\nfin"
    assert g.primera_causa(salida, 1) == "GUION-5 cifras -> dice 1 y hay 2"


def test_el_informe_dice_lo_que_no_demuestra():
    filas = g.puntuar(perfectos())
    puntaje = sum(p for _, p, _ in filas)
    texto = g.informe(
        "sin Docker", perfectos(), filas, puntaje, [],
        ("PROVISIONAL", "x"),
    )
    assert "Lo que este informe no demuestra" in texto
    assert "TRA-2" in texto
    assert "Huella de la evidencia" in texto
    assert "NC-3" in texto
