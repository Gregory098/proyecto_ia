"""Bloque 29 [Actividad práctica]: dataset de tuning validado para el clasificador de mensajes.

POR QUÉ ESTA TAREA ES DE COMPORTAMIENTO Y NO DE CONOCIMIENTO
------------------------------------------------------------
En src/enrutamiento.py el modelo clasifica cada mensaje de soporte como pregunta, queja o
sugerencia. El modelo YA sabe distinguirlas: no le falta información (eso sería un caso de RAG).
Lo que se necesita es que SIEMPRE entregue la misma estructura (un JSON con 'categoria' y
'urgencia'), sin texto extra, sin ```markdown``` y sin valores fuera de la lista. Ese es un
problema de comportamiento consistente: el caso de uso de PEFT, no de RAG.

CRITERIO DE 'urgencia' (escrito ANTES de etiquetar, para que las etiquetas sean consistentes):
  - alta : la persona NO puede usar el servicio, o hay dinero, plazos o un derecho en juego ahora.
  - media: el servicio funciona con fallas, o hay una duda que necesita respuesta pronto.
  - baja : consulta general o idea de mejora sin plazo.

IMPORTANTE: estos ejemplos son un BORRADOR. Etiquetar bien es el trabajo humano que el Bloque 30
pide valorar: revísalos uno por uno y corrige cualquier etiqueta con la que no estés de acuerdo.

Uso:  python src/dataset_tuning.py            (construye, balancea y valida; NO llama a la API)
      python src/dataset_tuning.py --enviar   (envía el trabajo de tuning: puede generar costo)
"""
import json
import sys
from collections import Counter

from google.genai import types

CATEGORIAS = ("pregunta", "queja", "sugerencia")
URGENCIAS = ("alta", "media", "baja")
CLAVES_ESPERADAS = ("categoria", "urgencia")

# (mensaje de soporte, salida EXACTA que el modelo debe aprender a producir)
ejemplos_raw = [
    # ----- preguntas (5) -----
    ("¿Cómo cambio mi contraseña desde la aplicación?",
     {"categoria": "pregunta", "urgencia": "baja"}),
    ("¿Cuánto demora el procesamiento de una ficha de caso una vez que la envío?",
     {"categoria": "pregunta", "urgencia": "media"}),
    ("Me vence un plazo mañana, ¿puedo derivar mi caso a un abogado hoy mismo?",
     {"categoria": "pregunta", "urgencia": "alta"}),
    ("¿El plan Pro permite más de un usuario por cuenta?",
     {"categoria": "pregunta", "urgencia": "baja"}),
    ("¿Dónde veo el historial de mis consultas anteriores?",
     {"categoria": "pregunta", "urgencia": "baja"}),
    # ----- quejas (5) -----
    ("La app se cierra sola cada vez que intento subir una foto.",
     {"categoria": "queja", "urgencia": "media"}),
    ("Me cobraron dos veces la suscripción de este mes y nadie responde mis correos.",
     {"categoria": "queja", "urgencia": "alta"}),
    ("¿Por qué la ficha tarda tanto en cargar? Es la tercera vez esta semana que pasa.",
     {"categoria": "queja", "urgencia": "media"}),
    ("No puedo iniciar sesión desde ayer y tengo una audiencia en dos días.",
     {"categoria": "queja", "urgencia": "alta"}),
    ("El diseño de la nueva pantalla de resultados es confuso y me hace perder tiempo.",
     {"categoria": "queja", "urgencia": "baja"}),
    # ----- sugerencias (5) -----
    ("Estaría bueno que la app tuviera modo oscuro.",
     {"categoria": "sugerencia", "urgencia": "baja"}),
    ("Sería útil poder exportar la ficha del caso en PDF para enviarla a mi abogado.",
     {"categoria": "sugerencia", "urgencia": "media"}),
    ("Propongo agregar un recordatorio automático antes de que venza un plazo legal.",
     {"categoria": "sugerencia", "urgencia": "media"}),
    ("Podrían permitir ordenar el historial por fecha o por materia.",
     {"categoria": "sugerencia", "urgencia": "baja"}),
    ("Me gustaría que avisen por correo cuando el abogado revise mi caso.",
     {"categoria": "sugerencia", "urgencia": "baja"}),
]

examples = [
    types.TuningExample(text_input=texto, output=json.dumps(salida, ensure_ascii=False))
    for texto, salida in ejemplos_raw
]


def chequear_balance(ejemplos_raw: list[tuple[str, dict]], clave: str) -> Counter:
    """Cuenta cuántos ejemplos hay por categoría: un dataset desbalanceado sesga al modelo."""
    return Counter(salida[clave] for _, salida in ejemplos_raw)


def validar_dataset(
    examples: list[types.TuningExample], claves_esperadas: tuple[str, ...]
) -> list[str]:
    """Devuelve la lista COMPLETA de problemas (vacía = dataset bien formado)."""
    problemas = []
    vistos = set()
    for i, ej in enumerate(examples):
        if not ej.text_input or not ej.text_input.strip():
            problemas.append(f"ejemplo {i}: text_input vacio")
        if not ej.output or not ej.output.strip():
            problemas.append(f"ejemplo {i}: output vacio")
            continue
        if ej.text_input in vistos:
            problemas.append(f"ejemplo {i}: text_input duplicado")
        vistos.add(ej.text_input)
        try:
            salida = json.loads(ej.output)
        except json.JSONDecodeError:
            problemas.append(f"ejemplo {i}: output no es JSON valido")
            continue
        for clave in claves_esperadas:
            if clave not in salida:
                problemas.append(f'ejemplo {i}: output no tiene la clave "{clave}"')
    return problemas


def validar_valores(examples: list[types.TuningExample]) -> list[str]:
    """Extra (no lo pide la guía): cada valor debe estar en la lista permitida.
    Un 'Queja' o un 'urgente' pasaría la validación de formato pero entrenaría al modelo mal."""
    problemas = []
    for i, ej in enumerate(examples):
        try:
            salida = json.loads(ej.output)
        except (json.JSONDecodeError, TypeError):
            continue  # ya lo reporta validar_dataset
        if salida.get("categoria") not in CATEGORIAS:
            problemas.append(f'ejemplo {i}: categoria "{salida.get("categoria")}" no permitida')
        if salida.get("urgencia") not in URGENCIAS:
            problemas.append(f'ejemplo {i}: urgencia "{salida.get("urgencia")}" no permitida')
    return problemas


def construir_trabajo_tuning(examples: list[types.TuningExample]):
    """Arma (sin llamar a la API) el dataset y la configuración del trabajo de PEFT."""
    dataset = types.TuningDataset(examples=examples)
    config = types.CreateTuningJobConfig(
        tuning_mode=types.TuningMode.TUNING_MODE_PEFT_ADAPTER,
        adapter_size=types.AdapterSize.ADAPTER_SIZE_FOUR,  # chico: pocos ejemplos, evita memorizar
        epoch_count=5,
        tuned_model_display_name="clasificador-mensajes-soporte",
    )
    return dataset, config


def enviar_trabajo(examples, base_model: str = "models/gemini-2.0-flash"):
    """Envía el trabajo REAL (puede generar costo y exige tuning habilitado en tu cuenta)."""
    from dotenv import load_dotenv
    from google import genai

    load_dotenv()
    client = genai.Client()
    dataset, config = construir_trabajo_tuning(examples)
    try:
        trabajo = client.tunings.tune(base_model=base_model, training_dataset=dataset, config=config)
        print("Trabajo creado. Guarda este nombre:", trabajo.name)
        return trabajo
    except Exception as error:  # clave, cuota, conexión o cuenta sin tuning habilitado
        print("No se pudo crear el trabajo de tuning:", error)
        return None


if __name__ == "__main__":
    print(len(examples), "ejemplos construidos")
    print(examples[0])

    print("\nBalance por categoria:")
    balance = chequear_balance(ejemplos_raw, "categoria")
    for categoria, cuenta in balance.most_common():
        print(f"  {categoria}: {cuenta}")
    print("Balance por urgencia:")
    for urgencia, cuenta in chequear_balance(ejemplos_raw, "urgencia").most_common():
        print(f"  {urgencia}: {cuenta}")

    problemas = validar_dataset(examples, claves_esperadas=CLAVES_ESPERADAS) + validar_valores(examples)
    print(f"\n{len(examples)} ejemplos, {len(problemas)} problemas encontrados")
    for p in problemas:
        print(" -", p)

    if "--enviar" in sys.argv:
        if problemas:
            raise SystemExit("Corrige los problemas antes de enviar nada a entrenar.")
        enviar_trabajo(examples)
