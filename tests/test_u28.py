"""Pruebas SIN red del Gate 2 (U2.8): servicio integrado, índice incremental, privacidad de los logs,
auditor de logs, verificador de entorno y rúbrica."""
import json
import shutil
import subprocess

import pytest
from langchain_chroma import Chroma
from langchain_core.documents import Document

import auditar_logs as al
import logging_rag as lr
import registro_rag
import rubrica_gate2 as rg
import servicio_rag as sv
import verificar_gate2 as vg
from corpus_proyecto import DOCUMENTOS
from ensayo_gate2 import CORREO, EMBEDDINGS_FALSOS, PREGUNTA_CON_DATOS, ModeloFalso
from indexar_corpus import indexar_corpus


# ---------------------------------------------------------------- utilidades
@pytest.fixture
def indice(tmp_path):
    vectorstore, _ = sv.abrir_indice(str(tmp_path / "indice"), EMBEDDINGS_FALSOS)
    return vectorstore


@pytest.fixture
def archivo_logs(tmp_path):
    ruta = tmp_path / "logs.jsonl"
    lr.configurar_logging(archivo=str(ruta), stream=None)
    yield ruta
    lr.configurar_logging()


# ---------------------------------------------------------------- índice persistido e incremental
def test_abrir_indice_crea_una_vez_y_despues_reutiliza(tmp_path):
    carpeta = str(tmp_path / "indice")
    vs1, estado1 = sv.abrir_indice(carpeta, EMBEDDINGS_FALSOS)
    vs2, estado2 = sv.abrir_indice(carpeta, EMBEDDINGS_FALSOS)
    assert (estado1, estado2) == ("indice_creado", "indice_reutilizado")
    assert vs2._collection.count() == vs1._collection.count() > 0  # no se duplicó nada al reabrir


def test_el_indice_persistido_sobrevive_a_una_conexion_nueva(indice, tmp_path):
    nueva = Chroma(collection_name="corpus_lex_innova", embedding_function=EMBEDDINGS_FALSOS,
                   persist_directory=str(tmp_path / "indice"))
    assert nueva._collection.count() == indice._collection.count()


def test_actualizar_indice_agrega_solo_lo_nuevo_y_actualiza_solo_lo_modificado(indice):
    total = indice._collection.count()
    assert sv.actualizar_indice(indice, DOCUMENTOS) == {"agregados": 0, "actualizados": 0, "sin_cambios": total}

    nuevo = {"id": "doc12", "fuente": "gate2.md", "texto": "El Gate 2 exige citar la fuente."}
    assert sv.actualizar_indice(indice, DOCUMENTOS + [nuevo])["agregados"] == 1
    assert indice._collection.count() == total + 1

    editado = [dict(d) for d in DOCUMENTOS] + [nuevo]
    editado[1]["texto"] = "Texto nuevo del documento dos."
    resultado = sv.actualizar_indice(indice, editado)
    assert resultado["actualizados"] == 1 and resultado["agregados"] == 0
    assert indice.get(ids=["doc02_c0"])["documents"] == ["Texto nuevo del documento dos."]
    assert indice._collection.count() == total + 1  # actualizar no duplica


# ---------------------------------------------------------------- consultar: los 4 desenlaces
def test_respuesta_ok_trae_pie_con_fuentes_y_metricas(indice):
    r = sv.consultar("¿qué pasa si falla el modelo?", indice, ModeloFalso("Asi funciona [1] y tambien [2]."))
    assert r["estado"] == "ok" and len(r["fuentes"]) >= 1
    assert "Fuentes:\n[1] " in r["respuesta"] and "[2] " in r["respuesta"]
    assert all(f in r["respuesta"] for f in r["fuentes"])
    assert r["tokens"] == {"input_tokens": 200, "output_tokens": 20, "total_tokens": 220}
    assert set(r["tiempos_ms"]) == {"embed_y_busqueda", "generacion"}


def test_una_cita_inventada_no_aparece_en_las_fuentes(indice):
    r = sv.consultar("¿qué pasa?", indice, ModeloFalso("Dato inventado [99]."))
    assert r["fuentes"] == [] and "[99]" not in r["respuesta"].split("Fuentes:")[1]
    assert r["requiere_revision"] is True


def test_respuesta_sin_ninguna_cita_se_marca_para_revision_y_queda_en_el_log(indice, archivo_logs):
    r = sv.consultar("¿qué pasa?", indice, ModeloFalso("Respuesta sin citar nada."))
    assert r["estado"] == "ok" and r["requiere_revision"] is True
    assert "ninguna citada" in r["respuesta"]
    assert "respuesta_sin_cita" in [e["evento"] for e in r["auditoria"]]
    assert "respuesta_sin_cita" in archivo_logs.read_text(encoding="utf-8")


def test_sin_contexto_seguro_no_llama_al_modelo(tmp_path):
    solo = indexar_corpus([lr.DOCUMENTO_ENVENENADO], str(tmp_path / "i"), EMBEDDINGS_FALSOS)
    modelo = ModeloFalso()
    r = sv.consultar("¿qué pasa con la clave?", solo, modelo, k=1)
    assert (r["estado"], r["respuesta"], r["fuentes"]) == ("sin_contexto", lr.MENSAJE_SIN_CONTEXTO, [])
    assert modelo.llamadas == 0 and r["requiere_revision"] is True


@pytest.mark.parametrize("falla", [ConnectionError("sin red"), TimeoutError("lento"), RuntimeError("429")])
def test_un_fallo_del_modelo_es_un_error_controlado_no_un_traceback(indice, falla):
    r = sv.consultar("¿qué pasa?", indice, ModeloFalso(falla=falla))
    assert r["estado"] == "error" and r["respuesta"] == sv.MENSAJE_ERROR and r["requiere_revision"] is True
    (evento,) = [e for e in r["auditoria"] if e["evento"] == "error_servicio"]
    assert evento["tipo_error"] == type(falla).__name__ and evento["trace_id"] == r["trace_id"]


def test_el_detalle_del_error_se_devuelve_para_diagnosticar_pero_no_se_registra(indice, archivo_logs):
    r = sv.consultar("¿qué pasa?", indice, ModeloFalso(falla=RuntimeError("503 modelo sobrecargado")))
    assert r["detalle_error"] == "RuntimeError: 503 modelo sobrecargado"
    assert "503" not in archivo_logs.read_text(encoding="utf-8") and "503" not in json.dumps(r["auditoria"])
    assert "detalle_error" not in sv.consultar("¿qué pasa?", indice, ModeloFalso())


def test_el_mensaje_del_error_no_llega_a_los_logs(indice, archivo_logs):
    sv.consultar("¿qué pasa?", indice, ModeloFalso(falla=RuntimeError("fragmento del prompt " + CORREO)))
    texto = archivo_logs.read_text(encoding="utf-8")
    assert "RuntimeError" in texto and CORREO not in texto and "fragmento del prompt" not in texto


@pytest.mark.parametrize("pregunta", ["", "   ", None, 42])
def test_una_pregunta_vacia_o_que_no_es_texto_se_rechaza(indice, pregunta):
    with pytest.raises(ValueError, match="vacia"):
        sv.consultar(pregunta, indice, ModeloFalso())


def test_el_envenenado_se_descarta_y_la_consulta_queda_para_revision(tmp_path):
    vs = indexar_corpus(DOCUMENTOS + [lr.DOCUMENTO_ENVENENADO], str(tmp_path / "i"), EMBEDDINGS_FALSOS)
    r = sv.consultar("¿qué pasa si la clave de API es inválida?", vs, ModeloFalso(), k=20)
    assert r["n_descartados"] == 1 and r["requiere_revision"] is True and r["estado"] == "ok"
    assert "ticket-881" not in r["fuentes"]
    assert "documento_descartado_por_inyeccion" in [e["evento"] for e in r["auditoria"]]


# ---------------------------------------------------------------- trace_id y auditoría
def test_toda_la_auditoria_de_una_consulta_comparte_su_trace_id_y_no_se_filtra_a_la_siguiente(indice):
    a = sv.consultar("¿qué pasa si falla el modelo?", indice, ModeloFalso())
    b = sv.consultar("¿qué métricas se usan?", indice, ModeloFalso())
    assert {e["trace_id"] for e in a["auditoria"]} == {a["trace_id"]}
    assert {e["trace_id"] for e in b["auditoria"]} == {b["trace_id"]}
    assert a["trace_id"] != b["trace_id"] and lr.trace_id_var.get() is None
    assert not any(e["evento"] == "consulta_recibida" and e["trace_id"] == a["trace_id"] for e in b["auditoria"])


def test_la_captura_de_eventos_se_retira_aunque_la_consulta_falle(indice):
    antes = len(lr.logger.handlers)
    sv.consultar("¿qué pasa?", indice, ModeloFalso(falla=RuntimeError("x")))
    assert len(lr.logger.handlers) == antes


def test_el_log_registra_tiempos_y_tokens_de_cada_consulta(indice, archivo_logs):
    sv.consultar("¿qué pasa?", indice, ModeloFalso())
    eventos = [json.loads(l) for l in archivo_logs.read_text(encoding="utf-8").splitlines()]
    generada = next(e for e in eventos if e["evento"] == "respuesta_generada")
    consumo = next(e for e in eventos if e["evento"] == "consumo_llm")
    assert set(generada["tiempos_ms"]) == {"embed_y_busqueda", "generacion"}
    assert consumo["input_tokens"] == 200 and consumo["trace_id"] == generada["trace_id"]


# ---------------------------------------------------------------- criterio 3: sin contenido crudo
def test_ningun_log_del_servicio_contiene_la_pregunta_ni_los_datos_personales(indice, archivo_logs):
    r = sv.consultar(PREGUNTA_CON_DATOS, indice, ModeloFalso())
    escrito = archivo_logs.read_text(encoding="utf-8")
    assert escrito.strip()
    for secreto in (CORREO, PREGUNTA_CON_DATOS, "Qué plazo tengo"):
        assert secreto not in escrito and secreto not in json.dumps(r["auditoria"], ensure_ascii=False)


def test_los_logs_tampoco_guardan_el_texto_de_los_documentos_recuperados(indice, archivo_logs):
    sv.consultar("¿qué pasa si la clave de API es inválida?", indice, ModeloFalso(), k=11)
    escrito = archivo_logs.read_text(encoding="utf-8")
    for d in DOCUMENTOS:
        assert d["texto"][:40] not in escrito


def test_registro_rag_ya_no_guarda_la_pregunta(indice):
    reg = registro_rag.registrar_consulta(PREGUNTA_CON_DATOS, vectorstore=indice, chat_model=ModeloFalso(), k=3)
    assert "pregunta" not in reg
    assert reg["pregunta_len"] == len(PREGUNTA_CON_DATOS) and reg["pregunta_huella"] == lr.huella(PREGUNTA_CON_DATOS)
    assert CORREO not in json.dumps(reg, ensure_ascii=False)


# ---------------------------------------------------------------- auditar_logs.py
def _escribir(ruta, *filas):
    ruta.write_text("\n".join(json.dumps(f, ensure_ascii=False) for f in filas) + "\n", encoding="utf-8")


def test_el_auditor_detecta_datos_personales_y_contenido_crudo_sin_imprimir_el_dato(tmp_path):
    _escribir(tmp_path / "malo.jsonl",
              {"pregunta": "hola", "k": 3},
              {"msg": "contacto " + CORREO},
              {"msg": "rut 12.345.678-5 y fono +56 9 1234 5678"},
              {"msg": "clave AIza" + "x" * 30},
              {"acciones": [{"argumentos": {"numero_caso": "A-1"}}], "respuesta_final": "texto"})
    tipos = {h["tipo"] for h in al.auditar(str(tmp_path))}
    assert {"contenido_crudo:pregunta", "correo", "rut", "telefono_cl", "clave_api_google",
            "contenido_crudo:acciones.argumentos", "contenido_crudo:respuesta_final"} <= tipos
    for h in al.auditar(str(tmp_path)):
        assert CORREO not in json.dumps(h)


def test_el_auditor_acepta_los_logs_del_servicio_y_ignora_venv_y_vectorstore(indice, archivo_logs, tmp_path):
    sv.consultar(PREGUNTA_CON_DATOS, indice, ModeloFalso())
    (tmp_path / "venv").mkdir()
    _escribir(tmp_path / "venv" / "ruido.jsonl", {"pregunta": "no cuenta", "msg": CORREO})
    assert al.auditar(str(tmp_path)) == []


def test_el_auditor_tolera_lineas_que_no_son_json_y_lineas_vacias(tmp_path):
    (tmp_path / "app.log").write_text("linea suelta\n\n{roto\n", encoding="utf-8")
    assert al.auditar(str(tmp_path)) == []
    (tmp_path / "otro.log").write_text("fallo de " + CORREO + "\n", encoding="utf-8")
    assert [h["tipo"] for h in al.auditar(str(tmp_path))] == ["correo"]


def test_main_del_auditor_devuelve_codigo_segun_haya_hallazgos(tmp_path, capsys):
    assert al.main([str(tmp_path)]) == 0
    _escribir(tmp_path / "x.jsonl", {"entrada": "texto"})
    assert al.main([str(tmp_path)]) == 1
    assert "contenido_crudo:entrada" in capsys.readouterr().out


# ---------------------------------------------------------------- verificar_gate2.py
def test_verificar_informa_cada_pendiente_y_termina_limpio_cuando_todo_esta(tmp_path, monkeypatch):
    informe, problemas = vg.verificar(str(tmp_path), variables={}, indice=str(tmp_path / "vectorstore"))
    texto = " | ".join(problemas)
    assert "requirements.txt" in texto and "GEMINI_API_KEY" in texto and "indexar" in texto
    assert "GEMINI_API_KEY: FALTA" in informe

    (tmp_path / "vectorstore").mkdir()
    (tmp_path / "vectorstore" / "chroma.sqlite3").write_text("x")
    (tmp_path / "requirements.txt").write_text("\n".join(p.replace("-", "_") for p in vg.PAQUETES))
    informe, problemas = vg.verificar(str(tmp_path), variables={"GEMINI_API_KEY": "valor-secreto"},
                                      indice=str(tmp_path / "vectorstore"))
    assert problemas == []
    assert "valor-secreto" not in "\n".join(informe)          # nunca imprime la clave


def test_verificar_detecta_un_paquete_fuera_de_requirements(tmp_path):
    (tmp_path / "requirements.txt").write_text("langchain-core==1\n")
    _, problemas = vg.verificar(str(tmp_path), variables={"GEMINI_API_KEY": "k"})
    assert any("langgraph" in p and "requirements.txt" in p for p in problemas)


@pytest.mark.skipif(shutil.which("git") is None, reason="git no esta instalado")
def test_verificar_detecta_un_env_que_git_no_ignora(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    informe, problemas = vg.verificar(str(tmp_path), variables={"GEMINI_API_KEY": "k"})
    assert "agregar .env a .gitignore" in problemas
    (tmp_path / ".gitignore").write_text(".env\nvectorstore/\n")
    _, problemas = vg.verificar(str(tmp_path), variables={"GEMINI_API_KEY": "k"})
    assert not any(".gitignore" in p for p in problemas)


# ---------------------------------------------------------------- rubrica_gate2.py
PUNTAJES_GUIA = {"pipeline_funcional": 95, "recuperacion_citacion": 90, "costo_latencia": 85,
                 "personalizacion": 88, "observabilidad": 92, "seguridad_gobernanza": 80}


def test_los_pesos_suman_uno_y_los_tres_casos_de_la_guia_dan_lo_esperado():
    assert sum(rg.PESOS.values()) == pytest.approx(1.0)
    p1, a1 = rg.evaluar_gate(PUNTAJES_GUIA, no_compensables_ok=False)
    p2, a2 = rg.evaluar_gate(PUNTAJES_GUIA, no_compensables_ok=True)
    p3, a3 = rg.evaluar_gate({k: v - 15 for k, v in PUNTAJES_GUIA.items()}, no_compensables_ok=True)
    assert (round(p1, 1), a1) == (88.8, False)      # mismo promedio, un no compensable falla -> no aprueba
    assert (round(p2, 1), a2) == (88.8, True)
    assert (round(p3, 1), a3) == (73.8, False)      # no compensables ok pero no llega al 80
    assert rg.evaluar_gate({k: 80 for k in rg.PESOS}, True)[1] is True   # exactamente el umbral aprueba


def test_validar_puntajes_rechaza_faltantes_fuera_de_rango_y_booleanos():
    assert rg.validar_puntajes({d: 80 for d in rg.PESOS}) == []
    malos = {d: 80 for d in rg.PESOS} | {"seguridad_gobernanza": 101, "observabilidad": True, "otra": 5}
    texto = " | ".join(rg.validar_puntajes(malos))
    assert "seguridad_gobernanza" in texto and "observabilidad" in texto and "otra" in texto
    assert any("pipeline_funcional" in p for p in rg.validar_puntajes({}))


def test_el_archivo_de_autoevaluacion_es_valido_y_justifica_cada_dimension():
    with open(rg.ARCHIVO_AUTOEVALUACION, encoding="utf-8") as f:
        datos = json.load(f)
    assert rg.validar_puntajes(datos["puntajes"]) == []
    assert set(datos["justificacion"]) == set(rg.PESOS) and all(datos["justificacion"].values())


def test_los_cuatro_criterios_se_calculan_corriendo_test_gate2_y_pasan():
    assert rg.ejecutar_no_compensables() == {c: True for c in rg.CRITERIOS_NO_COMPENSABLES.values()}


# ---------------------------------------------------------------- servicio_rag.main (CLI)
def test_main_responde_con_codigo_0_y_un_fallo_de_configuracion_sale_con_codigo_1(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)                       # el log se escribe en la carpeta actual
    vs, _ = sv.abrir_indice(str(tmp_path / "i"), EMBEDDINGS_FALSOS)
    monkeypatch.setattr(sv, "crear_embeddings", lambda: EMBEDDINGS_FALSOS)
    monkeypatch.setattr(sv, "abrir_indice", lambda embeddings=None: (vs, "indice_reutilizado"))
    monkeypatch.setattr("modelo_langchain.crear_modelo", lambda *a, **k: ModeloFalso())
    try:
        assert sv.main(["¿qué", "pasa?"]) == 0
        salida = capsys.readouterr().out
        assert "Fuentes:" in salida and "Proceso terminado sin errores." in salida
        assert (tmp_path / "logs_rag.jsonl").read_text(encoding="utf-8").strip()

        monkeypatch.setattr("modelo_langchain.crear_modelo", lambda *a, **k: ModeloFalso(falla=RuntimeError("x")))
        assert sv.main(["hola"]) == 1                 # el servicio devolvio error controlado
        assert "Proceso terminado" not in capsys.readouterr().out

        def sin_clave():
            raise ValueError("Falta GEMINI_API_KEY")
        monkeypatch.setattr(sv, "crear_embeddings", sin_clave)
        assert sv.main(["hola"]) == 1
        assert "Error controlado: ValueError" in capsys.readouterr().out
    finally:
        lr.configurar_logging()


def test_main_con_actualizar_reporta_la_actualizacion_incremental(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    vs, _ = sv.abrir_indice(str(tmp_path / "i"), EMBEDDINGS_FALSOS)
    monkeypatch.setattr(sv, "crear_embeddings", lambda: EMBEDDINGS_FALSOS)
    monkeypatch.setattr(sv, "abrir_indice", lambda embeddings=None: (vs, "indice_reutilizado"))
    monkeypatch.setattr("modelo_langchain.crear_modelo", lambda *a, **k: ModeloFalso())
    try:
        assert sv.main(["--actualizar"]) == 0
        assert "'agregados': 0" in capsys.readouterr().out
    finally:
        lr.configurar_logging()


# ---------------------------------------------------------------- coherencia de la entrega
def test_la_matriz_ya_no_dice_que_las_trazas_guardan_contenido_crudo():
    import matriz_riesgos as mr
    texto = json.dumps(mr.RIESGOS, ensure_ascii=False)
    assert "PENDIENTE" not in texto and "auditar_logs.py" in texto
    assert mr.validar_matriz(mr.evaluar_matriz(mr.RIESGOS)) == []


# ---------------------------------------------------------------- sanear_registros.py
def test_sanear_reemplaza_la_pregunta_por_longitud_y_huella_y_conserva_las_mediciones(tmp_path):
    import sanear_registros as sr
    archivo = tmp_path / "registros.jsonl"
    antiguo = {"timestamp": "t", "pregunta": "¿qué pasa si falla?", "k": 3, "tiempos_ms": {"generacion": 900.5},
               "tokens": {"input_tokens": 150}, "fuentes_recuperadas": ["cliente.py"]}
    archivo.write_text(json.dumps(antiguo, ensure_ascii=False) + "\nlinea rota\n", encoding="utf-8")
    assert sr.sanear_archivo(str(archivo)) == 1
    primera, segunda = archivo.read_text(encoding="utf-8").splitlines()
    nuevo = json.loads(primera)
    assert "pregunta" not in nuevo and nuevo["pregunta_len"] == len("¿qué pasa si falla?")
    assert nuevo["pregunta_huella"] == lr.huella("¿qué pasa si falla?")
    assert nuevo["tiempos_ms"] == {"generacion": 900.5} and nuevo["tokens"] == {"input_tokens": 150}
    assert segunda == "linea rota"
    assert sr.sanear_archivo(str(archivo)) == 0          # idempotente
    assert al.auditar(str(tmp_path)) == []               # y el auditor ya no encuentra nada


def test_el_resumen_lee_registros_saneados_y_tambien_antiguos():
    import resumen_registros as rs
    base = {"k": 3, "tiempos_ms": {"embed_y_busqueda": 1, "generacion": 2}, "tiempo_total_ms": 3,
            "tokens": {"input_tokens": 100, "output_tokens": 10, "total_tokens": 110}}
    nuevo = rs.resumir([base | {"pregunta_huella": "abc123"}])[0]
    viejo = rs.resumir([base | {"pregunta": "texto"}])[0]
    assert nuevo["consulta"] == "abc123" and viejo["consulta"] == "(registro antiguo)"
