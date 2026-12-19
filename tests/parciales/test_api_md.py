"""Pruebas parciales del generador de la referencia de la API."""
import generar_api_md as g


def test_curl_de_un_get():
    ej = {"metodo": "GET", "ruta": "/salud"}
    assert g.curl(ej) == "curl -s http://127.0.0.1:8000/salud"


def test_curl_de_un_post_lleva_cabecera_y_cuerpo():
    ej = {"metodo": "POST", "ruta": "/casos", "json": {"a": "é"}}
    orden = g.curl(ej)
    assert "Content-Type: application/json" in orden
    assert "'{\"a\": \"é\"}'" in orden


def test_regla_resume_longitud_formato_y_valores():
    assert g.regla({"minLength": 10, "maxLength": 5000}) == "10 a 5000 caracteres"
    assert "CASO" in g.regla({"pattern": "^CASO-\\d{4}$"})
    assert g.regla({"enum": ["persona", "empresa"]}) == "uno de: persona, empresa"
    assert g.regla({}) == "sin restriccion"


def test_los_casos_se_documentan_bajo_su_plantilla():
    assert g.ruta_de("/casos/CASO-0001") == "/casos/{caso_id}"
    assert g.ruta_de("/casos") == "/casos"
    assert g.ruta_de("/salud") == "/salud"


def test_comprobar_detecta_un_documento_viejo(tmp_path, monkeypatch):
    viejo = tmp_path / "api.md"
    viejo.write_text("# otra cosa", encoding="utf-8")
    monkeypatch.setattr(g, "SALIDA", viejo)
    assert g.main(["--comprobar"]) == 1


def test_comprobar_acepta_el_documento_nuevo(tmp_path, monkeypatch):
    nuevo = tmp_path / "api.md"
    monkeypatch.setattr(g, "SALIDA", nuevo)
    assert g.main([]) == 0
    assert g.main(["--comprobar"]) == 0


def test_todas_las_operaciones_tienen_ejemplos():
    assert g.sin_ejemplos(g.app.openapi()) == []


def test_una_operacion_sin_ejemplos_se_nombra(monkeypatch):
    monkeypatch.setattr(g, "EJEMPLOS", g.EJEMPLOS[:1])
    faltan = g.sin_ejemplos(g.app.openapi())
    assert "POST /casos" in faltan


def test_la_fecha_del_registro_no_hace_inestable_el_documento():
    assert g.documento() == g.documento()
