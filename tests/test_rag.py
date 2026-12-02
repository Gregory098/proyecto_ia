"""Pruebas sin red ni clave: embeddings falsos (DeterministicFakeEmbedding) y modelo falso."""
import json
import os

import pytest
from langchain_core.documents import Document
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult

import corpus_proyecto
import evaluacion_recuperacion as ev
import indexar_corpus as ix
import preflight
import rag_comun
import recuperacion
import registro_rag
import resumen_registros as rs

EMB = DeterministicFakeEmbedding(size=16)


@pytest.fixture
def indice(tmp_path):
    ix.indexar_corpus(corpus_proyecto.DOCUMENTOS, str(tmp_path / "vs"), embeddings=EMB)
    return str(tmp_path / "vs")


# ---------- Corpus y chunking (Bloque 24) ----------
def test_corpus_tiene_al_menos_5_documentos_con_fuente_e_id_unico():
    docs = corpus_proyecto.DOCUMENTOS
    assert len(docs) >= 5
    assert len({d["id"] for d in docs}) == len(docs)
    assert all(d["fuente"] and d["texto"].strip() for d in docs)


def test_chunks_heredan_metadata_y_ids_son_unicos():
    chunks, ids = ix.construir_chunks(corpus_proyecto.DOCUMENTOS)
    assert len(chunks) == len(ids) == len(set(ids))
    assert all(c.metadata["fuente"] != "desconocida" and c.metadata["doc_id"] for c in chunks)
    assert len(chunks) > len(corpus_proyecto.DOCUMENTOS) - 1   # al menos un chunk por documento


def test_chunking_realmente_parte_los_documentos_largos():
    chunks, _ = ix.construir_chunks(corpus_proyecto.DOCUMENTOS)
    assert len(chunks) > len(corpus_proyecto.DOCUMENTOS)        # hay documentos partidos
    assert all(len(c.page_content) <= ix.CHUNK_SIZE for c in chunks)


def test_integridad_detecta_vacios_y_duplicados():
    ok = [Document(page_content="a"), Document(page_content="b")]
    assert ix.verificar_integridad(ok) == []
    assert "vacíos" in ix.verificar_integridad([Document(page_content="  ")])[0]
    assert "duplicados" in ix.verificar_integridad([Document(page_content="a"), Document(page_content="a")])[0]


def test_no_se_pierde_texto_al_partir():
    chunks, _ = ix.construir_chunks(corpus_proyecto.DOCUMENTOS)
    palabras_corpus = {p for d in corpus_proyecto.DOCUMENTOS for p in d["texto"].split()}
    palabras_chunks = {p for c in chunks for p in c.page_content.split()}
    assert palabras_corpus == palabras_chunks


# ---------- Persistencia (Bloques 24-25) ----------
def test_indexar_persiste_y_se_puede_reconectar_sin_reindexar(indice):
    esperado = len(ix.construir_chunks(corpus_proyecto.DOCUMENTOS)[0])
    recargado = ix.cargar_vectorstore(indice, embeddings=EMB)
    assert recargado._collection.count() == esperado


def test_reindexar_no_duplica_chunks(tmp_path):
    ruta = str(tmp_path / "vs")
    ix.indexar_corpus(corpus_proyecto.DOCUMENTOS, ruta, embeddings=EMB)
    ix.indexar_corpus(corpus_proyecto.DOCUMENTOS, ruta, embeddings=EMB)   # segunda vez
    esperado = len(ix.construir_chunks(corpus_proyecto.DOCUMENTOS)[0])
    assert ix.cargar_vectorstore(ruta, embeddings=EMB)._collection.count() == esperado


def test_ruta_del_indice_es_absoluta_y_esta_en_el_repo():
    assert os.path.isabs(rag_comun.PERSIST_DIR)
    assert rag_comun.PERSIST_DIR.endswith("vectorstore")


def test_crear_embeddings_sin_clave_da_error_claro(monkeypatch):
    monkeypatch.setattr(rag_comun, "load_dotenv", lambda: None)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        rag_comun.crear_embeddings()


# ---------- Recuperación y citas (Bloque 26) ----------
def test_construir_prompt_cumple_las_propiedades_del_bloque_26(indice):
    pregunta = "¿qué pasa si la clave de API es inválida?"
    prompt, citas = recuperacion.construir_prompt(pregunta, indice, k=3, embeddings=EMB)
    assert list(citas) == [1, 2, 3]                       # k entradas, claves 1..k
    assert "desconocida" not in citas.values()            # toda cita tiene fuente
    assert f"Pregunta: {pregunta}" in prompt              # pregunta exacta
    assert all(f"[{i}] " in prompt for i in (1, 2, 3))    # bloques numerados
    assert "SOLO el contexto" in prompt and "inventar" in prompt   # instrucciones de citar y no inventar


def test_k_mayor_que_el_indice_devuelve_todo_sin_error(indice):
    _, citas = recuperacion.construir_prompt("hola", indice, k=50, embeddings=EMB)
    assert len(citas) == ix.cargar_vectorstore(indice, embeddings=EMB)._collection.count()


def test_formatear_contexto_usa_desconocida_si_falta_metadata():
    _, citas = rag_comun.formatear_contexto([Document(page_content="x")])
    assert citas == {1: "desconocida"}


def test_extraer_citas_marca_invalidas_sin_romper():
    citas = {1: "cliente.py", 2: "metricas.py"}
    assert rag_comun.extraer_citas("Dato [1] y otro [2]. Inventado [99].", citas) == {
        1: "cliente.py", 2: "metricas.py", 99: "CITA INVALIDA"}
    assert rag_comun.extraer_citas("sin citas", citas) == {}


# ---------- Evaluación (Bloque 27) ----------
def test_metricas_con_los_numeros_de_la_leccion():
    assert ev.precision_at_k(["doc2", "doc0", "doc4"], {"doc0"}) == pytest.approx(1 / 3)
    assert ev.recall_at_k(["doc2", "doc0", "doc4"], {"doc0"}) == 1.0


def test_metricas_casos_borde():
    assert ev.precision_at_k([], {"a"}) == 0.0
    assert ev.recall_at_k(["a"], set()) is None
    assert ev.promediar([None, None]) == 0.0
    assert ev.promediar([1.0, None, 0.0]) == 0.5


def test_trade_off_de_k_subir_k_no_baja_el_recall_ni_sube_la_precision():
    ranking = ["doc2", "doc4", "doc0", "doc1", "doc3"]
    rel = {"doc0"}
    p = [ev.precision_at_k(ranking[:k], rel) for k in range(3, 6)]
    r = [ev.recall_at_k(ranking[:k], rel) for k in range(3, 6)]
    assert r == sorted(r) and p == sorted(p, reverse=True)


def test_el_conjunto_de_evaluacion_cumple_los_requisitos():
    casos = ev.CASOS_EVALUACION
    assert 8 <= len(casos) <= 15
    ids_corpus = {d["id"] for d in corpus_proyecto.DOCUMENTOS}
    for c in casos:
        assert c["ids_relevantes"] <= ids_corpus                       # etiquetas que existen
        assert isinstance(c["ids_relevantes"], set)                    # conjunto, no texto suelto
    assert any(not c["ids_relevantes"] for c in casos)                 # al menos un caso sin respuesta


def test_evaluar_recuperacion_con_retriever_falso_es_determinista():
    class RetrieverFalso:
        def invoke(self, pregunta):
            return [Document(page_content="x", metadata={"doc_id": d}) for d in ("doc01", "doc02", "doc03")]
    casos = [{"pregunta": "a", "ids_relevantes": {"doc01"}}, {"pregunta": "b", "ids_relevantes": set()}]
    r1 = ev.evaluar_recuperacion(RetrieverFalso(), casos, k=3)
    r2 = ev.evaluar_recuperacion(RetrieverFalso(), casos, k=3)
    assert r1 == r2
    resultados, p_prom, r_prom = r1
    assert resultados[1]["recall"] is None and r_prom == 1.0 and 0 <= p_prom <= 1


def test_ids_de_no_repite_documentos():
    chunks = [Document(page_content=str(i), metadata={"doc_id": "doc03"}) for i in range(2)]
    assert ev.ids_de(chunks) == ["doc03"]


def test_escribir_registro_tiene_fecha_configuracion_y_promedio(tmp_path):
    ruta = tmp_path / "r.txt"
    ev.escribir_registro([{"pregunta": "q", "recuperados": ["doc01"], "precision": 0.5, "recall": None}],
                         0.5, 0.0, k=3, ruta=str(ruta))
    texto = ruta.read_text(encoding="utf-8")
    assert "Fecha:" in texto and "k=3" in texto and "n/a" in texto and "promedio -> precision: 0.500" in texto


def test_evaluacion_de_extremo_a_extremo_con_indice_real_y_embeddings_falsos(indice):
    retriever = ix.cargar_vectorstore(indice, embeddings=EMB).as_retriever(search_kwargs={"k": 3})
    resultados, p, r = ev.evaluar_recuperacion(retriever, ev.CASOS_EVALUACION, k=3)
    assert len(resultados) == len(ev.CASOS_EVALUACION)
    assert all(0 <= x["precision"] <= 1 for x in resultados)


# ---------- Latencia y costo (Bloque 28) ----------
class ModeloConTokens(BaseChatModel):
    contenido: object = "Respuesta [1]."
    entrada: int = 150

    @property
    def _llm_type(self):
        return "falso-con-tokens"

    def _generate(self, mensajes, stop=None, run_manager=None, **kw):
        msg = AIMessage(content=self.contenido, usage_metadata={
            "input_tokens": self.entrada, "output_tokens": 38, "total_tokens": self.entrada + 38})
        return ChatResult(generations=[ChatGeneration(message=msg)])


def test_registrar_consulta_mide_etapas_y_toma_tokens_reales(indice):
    vs = ix.cargar_vectorstore(indice, embeddings=EMB)
    reg = registro_rag.registrar_consulta("¿qué pasa si falla?", vectorstore=vs, chat_model=ModeloConTokens(), k=3)
    assert set(reg["tiempos_ms"]) == {"embed_y_busqueda", "generacion"}
    assert reg["tiempo_total_ms"] == pytest.approx(sum(reg["tiempos_ms"].values()), abs=0.05)
    assert reg["tokens"] == {"input_tokens": 150, "output_tokens": 38, "total_tokens": 188}
    assert reg["k"] == 3 and len(reg["fuentes_recuperadas"]) == 3
    assert reg["citas_en_respuesta"] == {1: reg["fuentes_recuperadas"][0]}


def test_registrar_consulta_soporta_contenido_en_bloques_y_sin_tokens(indice):
    class SinTokens(ModeloConTokens):
        def _generate(self, m, stop=None, run_manager=None, **kw):
            return ChatResult(generations=[ChatGeneration(message=AIMessage(content=self.contenido))])
    vs = ix.cargar_vectorstore(indice, embeddings=EMB)
    modelo = SinTokens(contenido=[{"type": "text", "text": "Ok [2] y [99]."}])
    reg = registro_rag.registrar_consulta("pregunta", vectorstore=vs, chat_model=modelo, k=3)
    assert reg["tokens"] is None
    assert reg["citas_en_respuesta"][99] == "CITA INVALIDA"


def test_guardar_registro_agrega_una_linea_json_por_consulta(tmp_path):
    archivo = tmp_path / "r.jsonl"
    for k in (3, 6):
        registro_rag.guardar_registro({"k": k, "pregunta": "ñandú"}, str(archivo))
    lineas = archivo.read_text(encoding="utf-8").splitlines()
    assert [json.loads(l)["k"] for l in lineas] == [3, 6]
    assert "ñandú" in lineas[0]                       # ensure_ascii=False


def test_mas_k_significa_mas_tokens_de_entrada_en_los_registros_resumidos():
    reg = lambda k, t: {"k": k, "pregunta": "p", "tiempos_ms": {"embed_y_busqueda": 1, "generacion": 2},
                        "tiempo_total_ms": 3, "tokens": {"input_tokens": t, "output_tokens": 40, "total_tokens": t + 40}}
    filas = rs.resumir([reg(3, 150), reg(6, 222)])
    assert filas[1]["input_tokens"] > filas[0]["input_tokens"]
    assert filas[1]["costo_estimado_usd"] > filas[0]["costo_estimado_usd"]


def test_calcular_costo_y_registro_sin_tokens():
    assert rs.calcular_costo(1000, 1000, 0.002, 0.004) == pytest.approx(0.006)
    fila = rs.resumir([{"k": 3, "pregunta": "p", "tiempos_ms": {"embed_y_busqueda": 1, "generacion": 2},
                        "tiempo_total_ms": 3, "tokens": None}])[0]
    assert fila["costo_estimado_usd"] is None


# ---------- Preflight ----------
def test_preflight_detecta_los_tres_problemas_y_el_caso_ok(tmp_path):
    carpeta, gi = tmp_path / "vectorstore", tmp_path / ".gitignore"
    assert len(preflight.preflight_check(str(carpeta), str(gi))) == 2          # sin carpeta y sin .gitignore
    carpeta.mkdir()
    gi.write_text(".env\n", encoding="utf-8")
    assert "no está en .gitignore" in preflight.preflight_check(str(carpeta), str(gi))[0]
    gi.write_text(".env\nvectorstore/\n", encoding="utf-8")
    assert preflight.preflight_check(str(carpeta), str(gi)) == []
