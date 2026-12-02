"""Pruebas sin red: modelo falso que 'decide' llamar herramientas, como lo haría Gemini."""
import json

import pytest
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from agente_con_herramientas import (
    HERRAMIENTAS,
    cerrar_sesion,
    construir_agente_con_memoria,
    construir_ejecutor,
    consultar_agente,
    historiales,
    obtener_historial,
)
import trazas
from trazas import marcar_repeticiones_sospechosas, registrar_traza


class ModeloFalso(BaseChatModel):
    """Modelo de juguete: devuelve, uno por uno, los mensajes de un guion (como si Gemini decidiera
    llamar herramientas). bind_tools no hace nada: el 'razonamiento' ES el guion."""

    messages: Any

    @property
    def _llm_type(self) -> str:
        return "modelo-falso"

    def _generate(self, mensajes, stop=None, run_manager=None, **kwargs):
        return ChatResult(generations=[ChatGeneration(message=next(self.messages))])

    def bind_tools(self, tools, **kwargs):
        return self


def llamada(nombre, **args):
    return AIMessage(content="", tool_calls=[{"name": nombre, "args": args, "id": f"id_{nombre}"}])


def modelo_guionado(*mensajes):
    return ModeloFalso(messages=iter(mensajes))


@pytest.fixture(autouse=True)
def limpiar(tmp_path, monkeypatch):
    historiales.clear()
    monkeypatch.setattr(trazas, "ARCHIVO_TRAZAS", str(tmp_path / "t.jsonl"))
    monkeypatch.setattr("agente_con_herramientas.registrar_traza",
                        lambda s, e, r: registrar_traza(s, e, r, str(tmp_path / "t.jsonl")))
    yield


# ---------- Bloque 21: elección de herramienta, verificada con intermediate_steps ----------
def test_agente_elige_buscar_procedimiento_para_pregunta_de_plazo():
    modelo = modelo_guionado(llamada("buscar_procedimiento", tema="despido"), AIMessage(content="Son 60 días hábiles."))
    r = construir_ejecutor(modelo).invoke({"entrada": "¿plazo por despido?", "chat_history": []})
    assert [a.tool for a, _ in r["intermediate_steps"]] == ["buscar_procedimiento"]
    assert "60 días hábiles" in r["intermediate_steps"][0][1]


def test_agente_elige_calculadora_para_pregunta_de_dinero():
    modelo = modelo_guionado(
        llamada("calcular_indemnizacion_anios_servicio", anios_servicio=4, remuneracion_mensual=800000),
        AIMessage(content="Unos $3.200.000."),
    )
    r = construir_ejecutor(modelo).invoke({"entrada": "¿cuánto me corresponde?", "chat_history": []})
    assert r["intermediate_steps"][0][0].tool == "calcular_indemnizacion_anios_servicio"
    assert "3,200,000" in r["intermediate_steps"][0][1]


def test_agente_no_usa_herramienta_para_pregunta_general():
    modelo = modelo_guionado(AIMessage(content="Puedes escribir a contacto@firma.cl"))
    r = construir_ejecutor(modelo).invoke({"entrada": "¿cómo los contacto?", "chat_history": []})
    assert r["intermediate_steps"] == []


def test_agente_encadena_dos_herramientas_en_orden():
    modelo = modelo_guionado(
        llamada("buscar_procedimiento", tema="despido"),
        llamada("calcular_indemnizacion_anios_servicio", anios_servicio=2, remuneracion_mensual=500000),
        AIMessage(content="Listo."),
    )
    r = construir_ejecutor(modelo).invoke({"entrada": "plazo y monto", "chat_history": []})
    assert [a.tool for a, _ in r["intermediate_steps"]] == [
        "buscar_procedimiento", "calcular_indemnizacion_anios_servicio"]


# ---------- Bloque 22: herramientas ----------
def test_buscar_procedimiento_tema_desconocido_devuelve_texto_no_excepcion():
    from herramientas_agente import buscar_procedimiento
    assert "No hay información" in buscar_procedimiento.invoke({"tema": "astronomía"})


def test_buscar_procedimiento_normaliza_mayusculas():
    from herramientas_agente import buscar_procedimiento
    assert "60 días" in buscar_procedimiento.invoke({"tema": "  DESPIDO  "})


def test_indemnizacion_respeta_el_tope_de_anios():
    from herramientas_agente import calcular_indemnizacion
    texto = calcular_indemnizacion.invoke({"anios_servicio": 20, "remuneracion_mensual": 1000000})
    assert "11 año(s)" in texto and "11,000,000" in texto


def test_indemnizacion_rechaza_tipos_invalidos_antes_de_ejecutar():
    from pydantic import ValidationError
    from herramientas_agente import calcular_indemnizacion
    with pytest.raises(ValidationError):
        calcular_indemnizacion.invoke({"anios_servicio": "tal vez", "remuneracion_mensual": 1000})
    with pytest.raises(ValidationError):
        calcular_indemnizacion.invoke({"anios_servicio": 3, "remuneracion_mensual": -5})


def test_las_herramientas_devuelven_siempre_str():
    from herramientas_agente import buscar_procedimiento, calcular_indemnizacion
    assert isinstance(buscar_procedimiento.invoke({"tema": "x"}), str)
    assert isinstance(calcular_indemnizacion.invoke({"anios_servicio": 1, "remuneracion_mensual": 1}), str)


def test_nombres_de_herramientas_son_unicos_y_descriptivos():
    nombres = [h.name for h in HERRAMIENTAS]
    assert len(nombres) == len(set(nombres))
    assert all(h.description for h in HERRAMIENTAS)


# ---------- Bloque 22: memoria ----------
def test_segunda_consulta_recibe_el_historial_de_la_primera():
    modelo = modelo_guionado(AIMessage(content="Respuesta 1"), AIMessage(content="Respuesta 2"))
    agente = construir_agente_con_memoria(construir_ejecutor(modelo))
    consultar_agente(agente, "s1", "Mi sueldo es 800000")
    consultar_agente(agente, "s1", "¿y con 6 años?")
    mensajes = obtener_historial("s1").messages
    assert len(mensajes) == 4
    assert "800000" in mensajes[0].content


def test_dos_sesiones_no_comparten_historial():
    modelo = modelo_guionado(AIMessage(content="a"), AIMessage(content="b"))
    agente = construir_agente_con_memoria(construir_ejecutor(modelo))
    consultar_agente(agente, "cliente_1", "Pregunto por el envío AR12345")
    consultar_agente(agente, "cliente_2", "¿De qué te pregunté?")
    assert len(obtener_historial("cliente_1").messages) == 2
    assert len(obtener_historial("cliente_2").messages) == 2
    assert "AR12345" not in " ".join(m.content for m in obtener_historial("cliente_2").messages)


def test_cerrar_sesion_borra_historial_y_es_idempotente():
    obtener_historial("x").add_user_message("hola")
    cerrar_sesion("x")
    cerrar_sesion("x")  # segunda vez: no falla
    assert "x" not in historiales


def test_consultar_agente_no_propaga_excepciones():
    class Roto:
        def invoke(self, *a, **k):
            raise ConnectionError("sin red")
    r = consultar_agente(Roto(), "s", "hola")
    assert "No pudimos procesar" in r["output"]


# ---------- Bloque 23: trazas ----------
def test_registrar_traza_guarda_accion_y_respuesta(tmp_path):
    modelo = modelo_guionado(llamada("buscar_procedimiento", tema="despido"), AIMessage(content="ok"))
    r = construir_ejecutor(modelo).invoke({"entrada": "plazo", "chat_history": []})
    archivo = tmp_path / "t2.jsonl"
    registrar_traza("s9", "plazo", r, str(archivo))
    linea = json.loads(archivo.read_text(encoding="utf-8").splitlines()[0])
    assert linea["session_id"] == "s9"
    assert linea["acciones"][0]["herramienta"] == "buscar_procedimiento"
    # Gate 2: la traza guarda longitud y huella, NUNCA el texto (ni la pregunta ni la respuesta)
    assert linea["entrada_len"] == len("plazo") and linea["respuesta_final_len"] == len("ok")
    assert "entrada" not in linea and "respuesta_final" not in linea
    assert "argumentos" not in linea["acciones"][0] and "observacion" not in linea["acciones"][0]


def test_registrar_traza_sin_intermediate_steps_no_falla(tmp_path):
    archivo = tmp_path / "t3.jsonl"
    registrar_traza("s", "hola", {"output": "ok"}, str(archivo))
    assert json.loads(archivo.read_text(encoding="utf-8"))["acciones"] == []


def test_marcar_repeticiones_detecta_misma_herramienta_seguida(tmp_path):
    archivo = tmp_path / "t4.jsonl"
    def acc(h): return {"herramienta": h, "argumentos": {}, "observacion": ""}
    filas = [
        {"session_id": "ok", "acciones": [acc("a"), acc("b"), acc("a")]},
        {"session_id": "rep", "acciones": [acc("a"), acc("a")]},
    ]
    archivo.write_text("\n".join(json.dumps(f) for f in filas) + "\n", encoding="utf-8")
    assert marcar_repeticiones_sospechosas(str(archivo)) == ["Revisar: rep usó 'a' dos veces seguidas"]


def test_marcar_repeticiones_con_archivo_inexistente_no_falla(tmp_path):
    assert marcar_repeticiones_sospechosas(str(tmp_path / "no_existe.jsonl")) == []


# ---------- Bloque 23: riesgo alto dentro del agente + documento coherente con el código ----------
def test_agente_con_derivacion_rechazada_no_ejecuta_la_accion(monkeypatch):
    import supervision
    supervision.registro_aprobaciones.clear()
    monkeypatch.setattr(supervision, "esperar_aprobacion", lambda m: False)
    modelo = modelo_guionado(
        llamada("derivar_a_abogado", numero_caso="C7", materia="laboral"),
        AIMessage(content="No se pudo derivar."),
    )
    r = construir_ejecutor(modelo).invoke({"entrada": "deriva mi caso", "chat_history": []})
    assert "no aprobada" in r["intermediate_steps"][0][1].lower()
    assert supervision.registro_aprobaciones[-1]["aprobado"] is False


def test_documento_de_limites_menciona_todas_las_herramientas_del_agente():
    from pathlib import Path
    doc = (Path(__file__).parent.parent / "docs" / "limites_autonomia_agente.md").read_text(encoding="utf-8")
    for herramienta in HERRAMIENTAS:
        assert herramienta.name in doc, f"{herramienta.name} falta en el documento de límites"


# ---------- Regresión: Gemini devuelve el contenido como lista de bloques ----------
def test_texto_de_convierte_lista_de_bloques_a_str():
    from agente_con_herramientas import texto_de
    assert texto_de([{"type": "text", "text": "Hola "}, {"type": "text", "text": "mundo"}]) == "Hola mundo"
    assert texto_de("ya es texto") == "ya es texto"


def test_memoria_funciona_cuando_el_modelo_responde_con_bloques():
    bloques = lambda t: AIMessage(content=[{"type": "text", "text": t, "index": 0, "extras": {"signature": "x"}}])
    modelo = modelo_guionado(bloques("Respuesta 1"), bloques("Respuesta 2"))
    agente = construir_agente_con_memoria(construir_ejecutor(modelo))
    r1 = consultar_agente(agente, "s", "pregunta 1")
    r2 = consultar_agente(agente, "s", "pregunta 2")
    assert r1["output"] == "Respuesta 1" and r2["output"] == "Respuesta 2"
    assert len(obtener_historial("s").messages) == 4
