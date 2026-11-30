import pytest

from modelo_langchain import crear_modelo


def test_crear_modelo_sin_clave_da_error_claro(monkeypatch):
    monkeypatch.setattr("modelo_langchain.load_dotenv", lambda: None)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        crear_modelo()


def test_crear_modelo_con_clave_usa_el_modelo_del_entorno(monkeypatch):
    monkeypatch.setattr("modelo_langchain.load_dotenv", lambda: None)
    monkeypatch.setenv("GEMINI_API_KEY", "clave-falsa")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    assert "gemini-3.5-flash-lite" in crear_modelo().model
