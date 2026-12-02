"""Bloques 24-25: parte el corpus en chunks, calcula embeddings reales y los persiste en Chroma.

Receta de cinco pasos: reunir corpus -> chunking -> embeddings -> guardar en el vector store
-> verificar la persistencia desde una conexión nueva (sin recalcular nada).

Uso real:  python src/indexar_corpus.py
"""
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from corpus_proyecto import DOCUMENTOS
from rag_comun import COLECCION, PERSIST_DIR, crear_embeddings

# Elegidos mirando el corpus: los documentos miden entre 235 y 428 caracteres. Con 300 se partían 7 de
# 11 dejando "colas" de 50-73 caracteres sin contexto (chunks demasiado pequeños). Con 350 solo se
# parte el más largo (428); los demás quedan enteros, una idea completa por chunk. Overlap = 14%.
CHUNK_SIZE = 350
CHUNK_OVERLAP = 50


def construir_chunks(documentos, chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP):
    """Chunking recursivo (respeta párrafos y oraciones). Cada chunk hereda la metadata de su
    documento y recibe un id único y legible: 'doc03_c0', 'doc03_c1'..."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks, ids = [], []
    for doc in documentos:
        partes = splitter.split_text(doc["texto"])
        for n, parte in enumerate(partes):
            chunks.append(Document(page_content=parte, metadata={"fuente": doc["fuente"], "doc_id": doc["id"]}))
            ids.append(f"{doc['id']}_c{n}")
    return chunks, ids


def verificar_integridad(chunks):
    """Revisión local y gratis ANTES de gastar embeddings: sin chunks vacíos ni duplicados."""
    textos = [c.page_content for c in chunks]
    problemas = []
    if any(not t.strip() for t in textos):
        problemas.append("hay chunks vacíos")
    if len(textos) != len(set(textos)):
        problemas.append("hay chunks duplicados")
    return problemas


def indexar_corpus(documentos, persist_directory=PERSIST_DIR, embeddings=None, reconstruir=True,
                   collection_name=COLECCION):
    """Indexa y persiste. Con reconstruir=True parte de cero (si no, from_documents agregaría
    duplicados). Devuelve el vector store."""
    embeddings = embeddings or crear_embeddings()
    chunks, ids = construir_chunks(documentos)
    problemas = verificar_integridad(chunks)
    if problemas:
        raise ValueError("Chunks con problemas: " + ", ".join(problemas))
    if reconstruir:
        Chroma(collection_name=collection_name, embedding_function=embeddings,
               persist_directory=persist_directory).delete_collection()
    vectorstore = Chroma.from_documents(
        documents=chunks, embedding=embeddings, ids=ids,
        collection_name=collection_name, persist_directory=persist_directory,
    )
    print(f"Indexados {len(chunks)} chunks de {len(documentos)} documentos en {persist_directory}")
    return vectorstore


def cargar_vectorstore(persist_directory=PERSIST_DIR, embeddings=None, collection_name=COLECCION):
    """Reconecta a un índice ya indexado, SIN recalcular embeddings."""
    return Chroma(collection_name=collection_name, embedding_function=embeddings or crear_embeddings(),
                  persist_directory=persist_directory)


if __name__ == "__main__":
    indexar_corpus(DOCUMENTOS)
    recargado = cargar_vectorstore()
    print("Chunks tras reconectar:", recargado._collection.count())
