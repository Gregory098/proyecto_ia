import ensayo_demo as e


def respuesta_buena(paso):
    return paso["estado"], " ".join(paso["contiene"]), 0.1


def test_cada_paso_trae_lo_necesario():
    ids = [p["id"] for p in e.PASOS]
    assert ids == [f"PASO-{n}" for n in range(1, len(ids) + 1)]
    for p in e.PASOS:
        assert p["titulo"] and p["dices"] and p["contiene"]
        assert p["peticion"]["metodo"] in ("GET", "POST")


def test_un_paso_con_la_respuesta_esperada_pasa():
    paso = e.PASOS[0]
    ok, _ = e.evaluar(paso, *respuesta_buena(paso))
    assert ok


def test_un_estado_distinto_falla():
    paso = e.PASOS[0]
    ok, evidencia = e.evaluar(paso, 500, "x", 0.1)
    assert not ok
    assert "500" in evidencia


def test_un_texto_ausente_falla():
    paso = e.PASOS[0]
    ok, evidencia = e.evaluar(paso, paso["estado"], "nada", 0.1)
    assert not ok
    assert "no contiene" in evidencia


def test_una_respuesta_lenta_falla():
    paso = e.PASOS[0]
    estado, texto, _ = respuesta_buena(paso)
    ok, evidencia = e.evaluar(paso, estado, texto, 3.0)
    assert not ok
    assert "tardo" in evidencia


def test_si_el_servicio_no_arranca_ningun_paso_pasa_en_vacio():
    resultados, _, _, _ = e.ensayar(False)
    assert len(resultados) == len(e.PASOS)
    assert not any(ok for _, _, ok, _ in resultados)


def test_hablar_mas_de_la_cuenta_no_cabe():
    ok, _ = e.tiempo(habla=70, servicio=0.0)
    assert not ok
    ok, _ = e.tiempo(habla=40, servicio=0.0)
    assert ok


def test_el_teclado_cuenta_en_el_tiempo():
    manos = len(e.PASOS) * e.SEGUNDOS_POR_PASO
    ok, evidencia = e.tiempo(habla=0, servicio=0.0)
    assert ok
    assert f"{manos} s de teclado" in evidencia


def test_la_fecha_no_cambia_la_huella():
    a = [[200, '{"fecha":"2026-01-01T10:00:00+00:00"}']]
    b = [[200, '{"fecha":"2027-05-05T08:30:00+00:00"}']]
    assert e.documento(a) == e.documento(b)


def test_una_respuesta_distinta_cambia_la_huella():
    a = [[200, '{"estado":"ok"}']] * len(e.PASOS)
    b = [[200, '{"estado":"otro"}']] * len(e.PASOS)
    assert e.huella(a) != e.huella(b)
    assert e.documento(a) != e.documento(b)


def test_el_documento_trae_cada_paso():
    registros = [[200, "{}"]] * len(e.PASOS)
    texto = e.documento(registros)
    for p in e.PASOS:
        assert f"## {p['id']} {p['titulo']}" in texto
