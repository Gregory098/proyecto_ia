"""Bloque 32 [Core], Paso 2: punto de supervisión humana para desplegar una versión nueva del prompt.

Grafo de LangGraph:  proponer -> supervisar (interrupt: PAUSA) -> aplicar
  * proponer : rechaza una huella que no esté en el registro (no se aprueba lo que no existe).
  * supervisar: interrupt() detiene el grafo y expone qué se pide aprobar y qué cambia.
  * aplicar  : solo si la decisión es EXACTAMENTE True se activa la versión; si no, se mantiene la anterior.

Decisión de diseño: aprobado = (decision is True). Con 'if decision' un texto como "no" (que es
verdadero en Python) activaría la versión por error.

Uso:  python src/grafo_supervision.py                 (demo automática: aprobación y rechazo)
      python src/grafo_supervision.py --interactivo   (TÚ decides por teclado; si apruebas, se guarda)
"""
import sys
import uuid
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from registro_prompts import ARCHIVO_REGISTRO, RegistroDePrompts, diff_prompts


class EstadoDespliegue(TypedDict):
    nombre: str
    huella_nueva: str
    aprobado: bool


def _contar_diff(anterior: str, nueva: str):
    lineas = diff_prompts(anterior, nueva)
    agregadas = sum(1 for l in lineas if l.startswith("+") and not l.startswith("+++"))
    quitadas = sum(1 for l in lineas if l.startswith("-") and not l.startswith("---"))
    return agregadas, quitadas


def construir_app(registro: RegistroDePrompts, ruta_registro=None, checkpointer=None):
    """Compila el grafo. Si se pasa `ruta_registro`, una aprobación se guarda en disco."""

    def proponer(estado: EstadoDespliegue):
        if registro.por_huella(estado["huella_nueva"]) is None:
            raise ValueError(f"la huella {estado['huella_nueva']} no esta en el registro de prompts")
        return {}

    def supervisar(estado: EstadoDespliegue):
        nueva = registro.por_huella(estado["huella_nueva"])
        activa = registro.por_huella(registro.activas.get(estado["nombre"], ""))
        agregadas, quitadas = _contar_diff(activa["texto"], nueva["texto"]) if activa else (None, None)
        decision = interrupt({
            "motivo": "aprobar nueva version de prompt en produccion",
            "nombre": estado["nombre"],
            "huella_propuesta": estado["huella_nueva"],
            "huella_activa": activa["huella"] if activa else None,
            "nota": nueva["nota"],
            "palabras_agregadas": agregadas,
            "palabras_quitadas": quitadas,
        })
        return {"aprobado": decision is True}

    def aplicar(estado: EstadoDespliegue):
        if estado["aprobado"]:
            registro.activar(estado["nombre"], estado["huella_nueva"])
            if ruta_registro:
                registro.guardar(ruta_registro)
            print("version", estado["huella_nueva"], "activada")
        else:
            print("version", estado["huella_nueva"], "rechazada, se mantiene la anterior")
        return {}

    grafo = StateGraph(EstadoDespliegue)
    grafo.add_node("proponer", proponer)
    grafo.add_node("supervisar", supervisar)
    grafo.add_node("aplicar", aplicar)
    grafo.add_edge(START, "proponer")
    grafo.add_edge("proponer", "supervisar")
    grafo.add_edge("supervisar", "aplicar")
    grafo.add_edge("aplicar", END)
    return grafo.compile(checkpointer=checkpointer or InMemorySaver())


def nuevo_thread_id(prefijo="despliegue"):
    """Un thread_id ÚNICO por solicitud: reutilizar uno hace que una aprobación pise a otra."""
    return f"{prefijo}-{uuid.uuid4().hex[:8]}"


def solicitar_despliegue(app, nombre, huella_nueva, config):
    """Inicia la solicitud. Devuelve lo que la persona debe revisar (el payload del interrupt)."""
    app.invoke({"nombre": nombre, "huella_nueva": huella_nueva, "aprobado": False}, config=config)
    return app.get_state(config).interrupts[0].value


def resolver(app, config, aprobar: bool):
    """Reanuda SOLO si hay una aprobación pendiente (evita aprobar dos veces o un hilo inexistente)."""
    if not isinstance(aprobar, bool):
        raise TypeError("la decision debe ser un booleano: True aprueba, False rechaza")
    if not app.get_state(config).next:
        raise ValueError("este thread_id no tiene ninguna aprobacion pendiente")
    return app.invoke(Command(resume=aprobar), config=config)


if __name__ == "__main__":
    from logging_rag import NOMBRE_PROMPT

    registro = RegistroDePrompts.cargar()
    v_nueva = registro.ultima(NOMBRE_PROMPT)["huella"]

    if "--interactivo" in sys.argv:
        # Para que la prueba tenga sentido, la versión activa vuelve a la ANTERIOR antes de pedir permiso.
        registro.activar(NOMBRE_PROMPT, registro.versiones[0]["huella"])
        app = construir_app(registro, ruta_registro=ARCHIVO_REGISTRO)
        config = {"configurable": {"thread_id": nuevo_thread_id()}}
        pendiente = solicitar_despliegue(app, NOMBRE_PROMPT, v_nueva, config)
        print("PENDIENTE DE APROBACION HUMANA:")
        for clave, valor in pendiente.items():
            print(f"  {clave}: {valor}")
        respuesta = input("¿Apruebas desplegar esta version? [s/N] ").strip().lower()
        print("resultado:", resolver(app, config, respuesta == "s"))
    else:
        app = construir_app(registro)  # sin ruta_registro: la demo NO modifica el archivo
        registro.activar(NOMBRE_PROMPT, registro.versiones[0]["huella"])
        print("== camino de APROBACION ==")
        c1 = {"configurable": {"thread_id": nuevo_thread_id()}}
        print("1) pendiente:", solicitar_despliegue(app, NOMBRE_PROMPT, v_nueva, c1))
        print("2) tras aprobar:", resolver(app, c1, True))
        print("\n== camino de RECHAZO (otro thread_id) ==")
        registro.activar(NOMBRE_PROMPT, registro.versiones[0]["huella"])
        c2 = {"configurable": {"thread_id": nuevo_thread_id()}}
        solicitar_despliegue(app, NOMBRE_PROMPT, v_nueva, c2)
        print("3) tras rechazar:", resolver(app, c2, False))
        print("\n== aprobar dos veces la misma solicitud ==")
        try:
            resolver(app, c1, True)
        except ValueError as error:
            print("ValueError:", error)
