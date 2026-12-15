"""Capa HTTP: recibe datos validados, llama a logica.py y devuelve el modelo."""
from fastapi import FastAPI, HTTPException

from servicio import logica
from servicio.esquemas import CasoEntrada, CasoRegistrado, CasoRespuesta

app = FastAPI(
    title="Lex Innova: triage de casos",
    version="0.1.0",
    description="Ordena el relato de un caso jurídico y deja el caso "
    "pendiente de revisión de un abogado. La orientación es provisoria.",
)


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio")
def salud():
    return {"estado": "ok"}


@app.post(
    "/casos",
    response_model=CasoRespuesta,
    tags=["casos"],
    summary="Recibir un caso",
)
def recibir_caso(entrada: CasoEntrada):
    """Ordena el caso, orienta con fuentes y lo deja pendiente de abogado."""
    try:
        datos = logica.procesar_caso(entrada.relato, entrada.tipo_cliente)
    except logica.ModeloNoDisponible:
        raise HTTPException(
            status_code=503,
            detail="El servicio no está disponible por ahora. Reintenta en unos minutos.",
        )
    return CasoRespuesta(**datos)


@app.get(
    "/casos/{caso_id}",
    response_model=CasoRegistrado,
    tags=["casos"],
    summary="Consultar un caso registrado",
)
def consultar_caso(caso_id: str):
    """Devuelve el estado de un caso ya registrado."""
    fila = logica.obtener_caso(caso_id)
    if fila is None:
        raise HTTPException(status_code=404, detail=f"No existe el caso {caso_id}.")
    return CasoRegistrado(**fila)
