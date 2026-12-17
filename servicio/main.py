"""Capa HTTP: recibe datos validados, llama a logica.py y devuelve el modelo."""
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path

from servicio import logica
from servicio.errores import registrar
from servicio.esquemas import (
    CasoEntrada,
    CasoRegistrado,
    CasoRespuesta,
    ErrorRespuesta,
)
from servicio import config

app = FastAPI(
    title="Lex Innova: triage de casos",
    version="0.2.0",
    description="Ordena el relato de un caso jurídico y deja el caso "
    "pendiente de revisión de un abogado. La orientación es provisoria.",
)
registrar(app)

ERRORES = {
    404: {"model": ErrorRespuesta, "description": "El recurso no existe."},
    422: {"model": ErrorRespuesta, "description": "Entrada inválida."},
}
ERRORES_CASOS = {
    422: ERRORES[422],
    503: {
        "model": ErrorRespuesta,
        "description": "El modelo no está disponible; reintentar.",
    },
}


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio")
def salud():
    modelo = "configurado" if config.modelo_configurado() else "sin clave"
    return {"estado": "ok", "entorno": config.entorno(), "modelo": modelo}


@app.post(
    "/casos",
    response_model=CasoRespuesta,
    tags=["casos"],
    summary="Recibir un caso",
    responses=ERRORES_CASOS,
)
def recibir_caso(entrada: CasoEntrada):
    """Ordena el caso, orienta con fuentes y lo deja pendiente de abogado."""
    try:
        datos = logica.procesar_caso(entrada.relato, entrada.tipo_cliente)
    except logica.ModeloNoDisponible:
        raise HTTPException(
            503,
            "El servicio no esta disponible por ahora. Reintenta en unos minutos.",
        )
    return CasoRespuesta(**datos)


@app.get(
    "/casos/{caso_id}",
    response_model=CasoRegistrado,
    tags=["casos"],
    summary="Consultar un caso registrado",
    responses={404: ERRORES[404], 422: ERRORES[422]},
)
def consultar_caso(
    caso_id: Annotated[
        str,
        Path(
            pattern=r"^CASO-\d{4}$",
            description="Identificador con formato CASO-0000.",
            examples=["CASO-0001"],
        ),
    ],
):
    """Devuelve el estado de un caso ya registrado."""
    fila = logica.obtener_caso(caso_id)
    if fila is None:
        raise HTTPException(404, f"No existe el caso {caso_id}.")
    return CasoRegistrado(**fila)
