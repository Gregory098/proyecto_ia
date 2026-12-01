"""Bloques 21-23: agente con herramientas, memoria entre interacciones y supervisión humana.

Tres piezas, cada una con una responsabilidad (igual que la chain de enrutamiento):
  1. herramientas   -> herramientas_agente.py (riesgo bajo) + supervision.py (riesgo alto)
  2. agente         -> construir_ejecutor(): modelo + herramientas + prompt con scratchpad
  3. memoria        -> construir_agente_con_memoria(): historial por session_id

Uso real (interactivo):  python src/agente_con_herramientas.py
"""
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableLambda
from langchain_core.runnables.history import RunnableWithMessageHistory

from herramientas_agente import HERRAMIENTAS_BAJO_RIESGO
from supervision import derivar_a_abogado
from trazas import registrar_traza

HERRAMIENTAS = [*HERRAMIENTAS_BAJO_RIESGO, derivar_a_abogado]

PROMPT_SISTEMA = (
    "Eres un asistente de orientación jurídica preliminar para una firma de abogados. "
    "Usa las herramientas disponibles cuando las necesites y responde en español. "
    "Si una herramienta no encuentra información, dilo con claridad y sugiere consultar a un "
    "abogado. No inventes datos que ninguna herramienta te haya devuelto. "
    "Tus respuestas son orientación preliminar, no asesoría jurídica."
)


def construir_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            ("system", PROMPT_SISTEMA),
            MessagesPlaceholder("chat_history"),      # lo que se dijo ANTES (memoria)
            ("human", "{entrada}"),
            MessagesPlaceholder("agent_scratchpad"),  # el razonamiento de ESTA consulta
        ]
    )


def construir_ejecutor(modelo, herramientas=None, verbose: bool = False) -> AgentExecutor:
    herramientas = HERRAMIENTAS if herramientas is None else herramientas
    agente = create_tool_calling_agent(modelo, herramientas, construir_prompt())
    return AgentExecutor(
        agent=agente,
        tools=herramientas,
        verbose=verbose,
        return_intermediate_steps=True,  # para poder verificar y registrar qué herramienta eligió
        max_iterations=6,                # corta bucles (el valor por defecto es 15)
    )


historiales: dict[str, InMemoryChatMessageHistory] = {}


def obtener_historial(session_id: str) -> InMemoryChatMessageHistory:
    if session_id not in historiales:
        historiales[session_id] = InMemoryChatMessageHistory()
    return historiales[session_id]


def cerrar_sesion(session_id: str) -> None:
    historiales.pop(session_id, None)  # no falla si la sesión ya no existe


def texto_de(contenido) -> str:
    """Los modelos Gemini recientes devuelven el contenido como LISTA de bloques
    [{'type': 'text', 'text': '...'}] en vez de un str. Esto lo convierte siempre a texto plano."""
    if isinstance(contenido, str):
        return contenido
    if isinstance(contenido, list):
        partes = []
        for bloque in contenido:
            if isinstance(bloque, dict):
                partes.append(bloque.get("text", ""))
            else:
                partes.append(str(bloque))
        return "".join(partes)
    return str(contenido)


def _normalizar_salida(resultado: dict) -> dict:
    return {**resultado, "output": texto_de(resultado["output"])}


def construir_agente_con_memoria(ejecutor) -> RunnableWithMessageHistory:
    # La memoria guarda "output" como mensaje: debe ser str, por eso se normaliza ANTES.
    ejecutor_normalizado = ejecutor | RunnableLambda(_normalizar_salida)
    return RunnableWithMessageHistory(
        ejecutor_normalizado,
        obtener_historial,
        input_messages_key="entrada",
        history_messages_key="chat_history",
    )


def consultar_agente(agente_con_memoria, session_id: str, entrada: str) -> dict:
    """Punto de entrada recomendado: invoca al agente, guarda la traza y nunca deja al usuario
    sin respuesta."""
    config = {"configurable": {"session_id": session_id}}
    try:
        resultado = agente_con_memoria.invoke({"entrada": entrada}, config)
    except Exception as error:
        resultado = {
            "output": "No pudimos procesar tu consulta en este momento. Intenta más tarde.",
            "intermediate_steps": [],
        }
        print(f"[error] {type(error).__name__}: {error}")
    registrar_traza(session_id, entrada, resultado)
    return resultado


if __name__ == "__main__":
    from modelo_langchain import crear_modelo

    ejecutor = construir_ejecutor(crear_modelo(temperature=0), verbose=True)
    agente = construir_agente_con_memoria(ejecutor)
    sesion = "demo_cliente_1"
    for pregunta in [
        "¿Qué plazo tengo para reclamar si me despidieron?",
        "Trabajé 4 años con sueldo de 800000. ¿Cuánto podría corresponderme?",
        "¿Y si fueran 6 años?",  # usa la MEMORIA: el sueldo viene del turno anterior
    ]:
        r = consultar_agente(agente, sesion, pregunta)
        print("\n>>>", pregunta, "\n", r["output"], "\n")
    print("herramientas usadas en el último turno:", [a.tool for a, _ in r["intermediate_steps"]])
