"""Pruebas parciales de las funciones de la prueba de transferencia."""
import registrar_transferencia as reg
import transferencia as t
import verificar_transferencia as v


def test_una_pasada_cumple_si_llega_a_tiempo_y_sin_preguntas():
    ok = {"numero": 1, "minutos": 19, "preguntas_al_autor": 0,
          "llego_a_respuesta": True}
    assert reg.cumple(ok)


def test_una_pasada_con_preguntas_no_cumple():
    mal = {"numero": 1, "minutos": 10, "preguntas_al_autor": 1,
           "llego_a_respuesta": True}
    assert not reg.cumple(mal)


def test_la_huella_cambia_si_cambia_una_observacion(monkeypatch):
    antes = reg.huella()
    monkeypatch.setattr(t, "OBSERVACIONES", [{"id": "T-01"}])
    assert reg.huella() != antes


def test_sin_pasadas_la_meta_no_pasa_en_vacio(monkeypatch):
    monkeypatch.setattr(t, "PASADAS", [])
    ok, _ = v.meta_cumplida()
    assert not ok


def test_una_observacion_de_producto_exige_su_limitacion(monkeypatch):
    obs = [{"id": "T-01", "causa": "producto", "estado": "declarada"}]
    monkeypatch.setattr(t, "OBSERVACIONES", obs)
    ok, evidencia = v.productos_declarados()
    assert not ok
    assert "T-01" in evidencia
