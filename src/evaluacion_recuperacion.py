"""Bloque 27: mide qué tan bien recupera el RAG con precision@k y recall@k sobre casos etiquetados.

REGLA DE ORO: las etiquetas (ids_relevantes) se escribieron leyendo el CORPUS, ANTES de ver qué
devuelve el retriever. Ajustarlas "hasta que dé bien" invalidaría la medición.
La relevancia se etiqueta por documento (doc_id), no por chunk, para que no dependa de cómo se parta.

Uso real:  python src/evaluacion_recuperacion.py        (escribe resultados_evaluacion.txt)
"""
import sys
from datetime import date

from indexar_corpus import CHUNK_OVERLAP, CHUNK_SIZE, cargar_vectorstore

K = 3

CASOS_EVALUACION = [
    {"pregunta": "¿qué ocurre si la API responde con error de límite de peticiones?", "ids_relevantes": {"doc01"}},
    {"pregunta": "¿qué pasa si la clave de API es inválida?", "ids_relevantes": {"doc02"}},
    {"pregunta": "¿cómo se calcula cuánto cuesta cada llamada?", "ids_relevantes": {"doc03"}},
    {"pregunta": "¿qué métricas se usan para comparar textos?", "ids_relevantes": {"doc04"}},
    {"pregunta": "¿cuáles son los pasos que sigue el relato de un cliente en la cadena?", "ids_relevantes": {"doc05"}},
    {"pregunta": "¿cómo se decide a qué ruta va un mensaje de soporte?", "ids_relevantes": {"doc06"}},
    {"pregunta": "¿qué hace el sistema si falla el modelo en una ruta?", "ids_relevantes": {"doc07"}},
    {"pregunta": "¿qué herramientas tiene el agente?", "ids_relevantes": {"doc08"}},
    {"pregunta": "¿quién debe autorizar que se derive un caso a un abogado?", "ids_relevantes": {"doc09"}},
    {"pregunta": "¿dónde queda guardado el historial de decisiones del agente?", "ids_relevantes": {"doc10"}},
    {"pregunta": "¿las pruebas automáticas necesitan conexión a internet?", "ids_relevantes": {"doc11"}},
    # Sin respuesta en el corpus: un buen caso de control (recall = n/a, se excluye del promedio de recall)
    {"pregunta": "¿cómo se despliega la aplicación con Docker?", "ids_relevantes": set()},
]


def precision_at_k(ids_recuperados, ids_relevantes):
    """Fracción de lo recuperado que es relevante (0.0 si no se recuperó nada)."""
    if not ids_recuperados:
        return 0.0
    return len([i for i in ids_recuperados if i in ids_relevantes]) / len(ids_recuperados)


def recall_at_k(ids_recuperados, ids_relevantes):
    """Fracción de lo relevante que se recuperó (None si el caso no tiene relevantes)."""
    if not ids_relevantes:
        return None
    return len({i for i in ids_recuperados if i in ids_relevantes}) / len(ids_relevantes)


def promediar(valores):
    validos = [v for v in valores if v is not None]
    return sum(validos) / len(validos) if validos else 0.0


def ids_de(chunks):
    """doc_id de cada chunk recuperado, sin repetir (dos chunks del mismo documento cuentan una vez)."""
    vistos = []
    for c in chunks:
        doc_id = c.metadata.get("doc_id")
        if doc_id not in vistos:
            vistos.append(doc_id)
    return vistos


def evaluar_recuperacion(retriever, casos, k=K):
    resultados = []
    for caso in casos:
        recuperados = ids_de(retriever.invoke(caso["pregunta"]))[:k]
        resultados.append({
            "pregunta": caso["pregunta"],
            "recuperados": recuperados,
            "precision": precision_at_k(recuperados, caso["ids_relevantes"]),
            "recall": recall_at_k(recuperados, caso["ids_relevantes"]),
        })
    return (resultados, promediar(r["precision"] for r in resultados),
            promediar(r["recall"] for r in resultados))


def escribir_registro(resultados, p_prom, r_prom, k=K, ruta="resultados_evaluacion.txt"):
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(f"Fecha: {date.today()}\n")
        f.write(f"Configuracion: k={k}, chunk_size={CHUNK_SIZE}, chunk_overlap={CHUNK_OVERLAP}\n\n")
        for r in resultados:
            recall_txt = "n/a" if r["recall"] is None else f"{r['recall']:.2f}"
            f.write(f"{r['precision']:.2f} {recall_txt} {r['pregunta']}  -> {r['recuperados']}\n")
        f.write(f"\npromedio -> precision: {p_prom:.3f} recall: {r_prom:.3f}\n")


if __name__ == "__main__":
    k = int(sys.argv[1]) if len(sys.argv) > 1 else K
    retriever = cargar_vectorstore().as_retriever(search_kwargs={"k": k})
    resultados, p_prom, r_prom = evaluar_recuperacion(retriever, CASOS_EVALUACION, k=k)
    for r in resultados:
        recall_txt = "n/a" if r["recall"] is None else f"{r['recall']:.2f}"
        print(f"{r['precision']:.2f} {recall_txt}  {r['pregunta']}  -> {r['recuperados']}")
    print(f"\npromedio -> precision: {p_prom:.3f} recall: {r_prom:.3f}")
    escribir_registro(resultados, p_prom, r_prom, k=k)
    print("Resultados guardados en resultados_evaluacion.txt")
