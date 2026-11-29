"""Suite de pruebas unitarias del cliente modular (Bloque 14).

Todo está mockeado: no usa red, no gasta tokens y corre en milisegundos.
"""
from unittest.mock import patch, Mock

import pytest
import requests

import cliente
from cliente import enviar_peticion, con_reintento, registrar_costo, consultar_modelo


@pytest.fixture(autouse=True)
def reiniciar_costo_total():
    """Evita que el acumulado de una prueba contamine a la siguiente."""
    cliente.costo_total_sesion = 0
    yield


# ---------- enviar_peticion ----------
@pytest.mark.parametrize("codigo", [401, 403])
def test_enviar_peticion_credencial_invalida(codigo):
    with patch("cliente.requests.post", return_value=Mock(status_code=codigo)):
        with pytest.raises(ValueError):
            enviar_peticion({"pregunta": "test"})


def test_enviar_peticion_api_key_invalida_llega_como_400():
    """Caso real de Gemini: clave falsa -> HTTP 400 con API_KEY_INVALID, no 401."""
    falsa = Mock(status_code=400, text='{"error":{"status":"INVALID_ARGUMENT","message":"API key not valid."}}')
    with patch("cliente.requests.post", return_value=falsa):
        with pytest.raises(ValueError):
            enviar_peticion({"pregunta": "test"})


def test_enviar_peticion_otro_400_no_se_confunde_con_credencial():
    falsa = Mock(status_code=400, text='{"error":{"message":"modelo mal escrito"}}')
    falsa.raise_for_status.side_effect = requests.exceptions.HTTPError("400")
    with patch("cliente.requests.post", return_value=falsa):
        with pytest.raises(requests.exceptions.HTTPError):
            enviar_peticion({"pregunta": "test"})


@pytest.mark.parametrize("codigo", [429, 500, 503])
def test_enviar_peticion_limite_de_uso_o_error_servidor(codigo):
    with patch("cliente.requests.post", return_value=Mock(status_code=codigo)):
        with pytest.raises(TimeoutError):
            enviar_peticion({"pregunta": "test"})


@pytest.mark.parametrize("fallo", [requests.exceptions.Timeout, requests.exceptions.ConnectionError])
def test_enviar_peticion_fallo_de_red_es_temporal(fallo):
    with patch("cliente.requests.post", side_effect=fallo()):
        with pytest.raises(TimeoutError):
            enviar_peticion({"pregunta": "test"})


def test_enviar_peticion_exito():
    respuesta_falsa = Mock(status_code=200)
    respuesta_falsa.json.return_value = {"texto": "respuesta simulada"}
    with patch("cliente.requests.post", return_value=respuesta_falsa):
        resultado = enviar_peticion({"pregunta": "test"})
    assert resultado == {"texto": "respuesta simulada"}


# ---------- con_reintento ----------
def test_con_reintento_reintenta_ante_timeout_error():
    estado = {"n": 0}

    def falla_una_vez():
        estado["n"] += 1
        if estado["n"] == 1:
            raise TimeoutError("simulado")
        return "ok"

    with patch("cliente.time.sleep") as mock_sleep:
        assert con_reintento(falla_una_vez) == "ok"
    assert estado["n"] == 2
    mock_sleep.assert_called_once()  # no comparamos el valor: tiene jitter aleatorio


def test_con_reintento_no_reintenta_value_error():
    llamadas = {"n": 0}

    def credencial_mala():
        llamadas["n"] += 1
        raise ValueError("credencial inválida")

    with patch("cliente.time.sleep") as mock_sleep:
        with pytest.raises(ValueError):
            con_reintento(credencial_mala)
    assert llamadas["n"] == 1
    mock_sleep.assert_not_called()


def test_con_reintento_agota_intentos_y_propaga_la_excepcion_original():
    llamadas = {"n": 0}

    def siempre_falla():
        llamadas["n"] += 1
        raise TimeoutError("simulado")

    with patch("cliente.time.sleep"):
        with pytest.raises(TimeoutError, match="simulado"):
            con_reintento(siempre_falla, intentos=3)
    assert llamadas["n"] == 3


def test_con_reintento_backoff_respeta_el_techo():
    esperas = []
    with patch("cliente.time.sleep", side_effect=esperas.append):
        with pytest.raises(TimeoutError):
            con_reintento(Mock(side_effect=TimeoutError()), intentos=6, espera_base=2, espera_maxima=10)
    assert len(esperas) == 5
    assert all(e <= 10 * 1.1 for e in esperas)  # techo + máximo 10% de jitter


# ---------- registrar_costo ----------
def test_registrar_costo_calcula_el_costo_correcto():
    costo = registrar_costo({"usageMetadata": {"totalTokenCount": 1000}})
    assert costo == cliente.COSTO_POR_1000_TOKENS


def test_registrar_costo_acumula():
    registrar_costo({"usageMetadata": {"totalTokenCount": 1000}})
    registrar_costo({"usageMetadata": {"totalTokenCount": 500}})
    assert cliente.costo_total_sesion == pytest.approx(1.5 * cliente.COSTO_POR_1000_TOKENS)


def test_registrar_costo_sin_usage_metadata_no_rompe():
    assert registrar_costo({}) == 0


# ---------- consultar_modelo ----------
def test_consultar_modelo_convierte_error():
    with patch("cliente.con_reintento", side_effect=TimeoutError("simulado")):
        with pytest.raises(RuntimeError):
            consultar_modelo("pregunta de prueba")


def test_consultar_modelo_propaga_value_error_sin_cambios():
    with patch("cliente.con_reintento", side_effect=ValueError("credencial inválida")):
        with pytest.raises(ValueError, match="credencial inválida"):
            consultar_modelo("pregunta de prueba")


def test_consultar_modelo_camino_feliz_devuelve_texto_y_registra_costo():
    respuesta_api = {
        "candidates": [{"content": {"parts": [{"text": "Santiago"}]}}],
        "usageMetadata": {"totalTokenCount": 42},
    }
    with patch("cliente.enviar_peticion", return_value=respuesta_api):
        assert consultar_modelo("¿Capital de Chile?") == "Santiago"
    assert cliente.costo_total_sesion > 0
