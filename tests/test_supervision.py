import supervision
from supervision import derivar_a_abogado, registro_aprobaciones


def limpiar():
    registro_aprobaciones.clear()


def test_derivacion_aprobada_se_ejecuta_y_se_registra(monkeypatch):
    limpiar()
    monkeypatch.setattr(supervision, "esperar_aprobacion", lambda m: True)
    texto = derivar_a_abogado.invoke({"numero_caso": "C1", "materia": "laboral"})
    assert "derivado" in texto
    assert registro_aprobaciones[-1]["aprobado"] is True


def test_derivacion_rechazada_no_se_ejecuta_y_se_registra(monkeypatch):
    limpiar()
    monkeypatch.setattr(supervision, "esperar_aprobacion", lambda m: False)
    texto = derivar_a_abogado.invoke({"numero_caso": "C1", "materia": "laboral"})
    assert "no aprobada" in texto.lower()
    assert registro_aprobaciones[-1]["aprobado"] is False
    assert registro_aprobaciones[-1]["argumentos"] == {"numero_caso": "C1", "materia": "laboral"}


def _stdin_falso(monkeypatch, listo, linea=""):
    monkeypatch.setattr(supervision.select, "select", lambda r, w, x, t: (r if listo else [], [], []))
    class F:
        def readline(self): return linea
    monkeypatch.setattr(supervision.sys, "stdin", F())


def test_esperar_aprobacion_acepta_s_en_cualquier_formato(monkeypatch):
    _stdin_falso(monkeypatch, True, "  S \n")
    assert supervision.esperar_aprobacion("¿?") is True


def test_esperar_aprobacion_rechaza_n_y_cualquier_otra_cosa(monkeypatch):
    for texto in ["n\n", "si\n", "\n"]:
        _stdin_falso(monkeypatch, True, texto)
        assert supervision.esperar_aprobacion("¿?") is False


def test_esperar_aprobacion_sin_respuesta_a_tiempo_es_false(monkeypatch):
    _stdin_falso(monkeypatch, False)
    assert supervision.esperar_aprobacion("¿?", tiempo_limite_segundos=1) is False
