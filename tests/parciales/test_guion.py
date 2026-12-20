import re

import medir_guion as m

TEXTO = m.GUION.read_text(encoding="utf-8")
DICE = int(re.search(r"(\d+)\s+pruebas", TEXTO).group(1))


def test_el_guion_del_proyecto_cumple_las_reglas_baratas():
    for regla in (
        m.secciones_y_tiempo, m.palabras_por_seccion,
        m.identificadores, m.riesgos_mayores, m.diapositivas,
        m.demo_coincide, m.pendientes_y_secretos,
    ):
        ok, evidencia = regla(TEXTO)
        assert ok, evidencia


def test_una_seccion_que_no_cabe_en_su_tiempo_falla():
    largo = TEXTO.replace(
        "## 2. Arquitectura",
        "Otra frase de relleno. " * 12 + "\n\n## 2. Arquitectura",
    )
    ok, evidencia = m.palabras_por_seccion(largo)
    assert not ok
    assert "problema" in evidencia


def test_un_tiempo_que_no_suma_ocho_falla():
    ok, evidencia = m.secciones_y_tiempo(
        TEXTO.replace("## 2. Arquitectura (2 min)",
                      "## 2. Arquitectura (3 min)")
    )
    assert not ok
    assert "9" in evidencia


def test_una_seccion_ausente_falla():
    ok, evidencia = m.secciones_y_tiempo(
        TEXTO.replace("## 5. Cierre (1 min)", "## Cierre")
    )
    assert not ok
    assert "cierre" in evidencia


def test_un_identificador_que_no_existe_falla():
    ok, evidencia = m.identificadores(TEXTO + "\nVer D-99.\n")
    assert not ok
    assert "D-99 no existe" in evidencia


def test_el_caso_0001_no_se_confunde_con_un_identificador():
    assert m.citados("CASO-0001, MP-09 y PASO-7") == set()


def test_la_parte_de_riesgos_sin_identificadores_falla():
    sin_ids = re.sub(r"\b(R|LIM)-\d{2}\b", "ese", TEXTO)
    ok, evidencia = m.identificadores(sin_ids)
    assert not ok
    assert "riesgos no cita" in evidencia


def test_no_nombrar_el_riesgo_mayor_falla():
    mayor = max(m.riesgos.residual(r) for r in m.riesgos.RIESGOS)
    debido = next(
        r["id"] for r in m.riesgos.RIESGOS
        if m.riesgos.residual(r) == mayor
    )
    cambiado = m.cuerpo_de(TEXTO, "riesgos").replace(debido, "R-02")
    ok, evidencia = m.riesgos_mayores(
        "## 3. Riesgos y límites (2 min)\n" + cambiado
    )
    assert not ok
    assert debido in evidencia


def test_una_cifra_vieja_falla(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE + 1)
    ok, evidencia = m.cifras(TEXTO)
    assert not ok
    assert f"dice {DICE} pruebas y hay {DICE + 1}" in evidencia


def test_las_cifras_vigentes_pasan(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE)
    ok, evidencia = m.cifras(TEXTO)
    assert ok, evidencia


def test_un_guion_sin_cifras_no_pasa_en_vacio():
    ok, _ = m.cifras("Un guion sin numeros.")
    assert not ok


def test_una_tecnologia_que_no_existe_falla(monkeypatch):
    monkeypatch.setattr(m, "TECNOLOGIAS", ("TecnologiaInventada",))
    ok, evidencia = m.tecnologias(TEXTO + "\nUsamos TecnologiaInventada.\n")
    assert not ok
    assert "TecnologiaInventada" in evidencia


def test_un_guion_sin_tecnologias_no_pasa_en_vacio():
    ok, _ = m.tecnologias("Nada que ver.")
    assert not ok


def test_demasiadas_diapositivas_fallan():
    extra = "".join(
        f"| {n} | Demo | Otra |\n" for n in range(7, 10)
    )
    ok, evidencia = m.diapositivas(TEXTO.rstrip("\n") + "\n" + extra)
    assert not ok
    assert "maximo" in evidencia


def test_un_guion_sin_diapositivas_falla():
    ok, _ = m.diapositivas(TEXTO.split("## Diapositivas")[0])
    assert not ok


def test_un_paso_que_no_coincide_falla():
    ok, evidencia = m.demo_coincide(
        TEXTO.replace("PASO-3 Consultar el caso", "PASO-3 Otro titulo")
    )
    assert not ok
    assert "PASO-3" in evidencia


def test_un_paso_de_menos_falla():
    ok, evidencia = m.demo_coincide(
        TEXTO.replace("- PASO-7 Una orden escondida no manda\n", "")
    )
    assert not ok
    assert "6 pasos" in evidencia


def test_una_demo_sin_pasos_falla():
    ok, _ = m.demo_coincide("## 4. Demo (2 min)\nnada\n")
    assert not ok


def test_una_marca_de_pendiente_falla():
    ok, evidencia = m.pendientes_y_secretos(TEXTO + "\n[COMPLETAR]\n")
    assert not ok
    assert "pendiente" in evidencia


def test_una_clave_en_el_guion_falla():
    clave = "AIza" + "a" * 35
    ok, evidencia = m.pendientes_y_secretos(TEXTO + "\n" + clave + "\n")
    assert not ok
    assert clave not in evidencia
