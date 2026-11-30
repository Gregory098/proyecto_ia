"""Métricas de coincidencia de palabras (Bloque 16): precisión, cobertura y F1."""
from collections import Counter

from pipeline_texto import procesar_texto


def contar_coincidencias(tokens_referencia: list[str], tokens_respuesta: list[str]) -> int:
    """Cuenta palabras en común SIN perder las repeticiones.

    Counter & Counter = intersección multiconjunto: para cada palabra toma el
    MÍNIMO entre ambos lados. Así "el gato el gato" vs "el gato" no da 100 %.
    """
    interseccion = Counter(tokens_referencia) & Counter(tokens_respuesta)
    return sum(interseccion.values())


def calcular_precision_cobertura_f1(
    tokens_referencia: list[str], tokens_respuesta: list[str]
) -> dict[str, float]:
    """Precisión = coincidencias / tokens de la RESPUESTA (¿cuánto de lo que dijo es correcto?)
    Cobertura  = coincidencias / tokens de la REFERENCIA (¿cuánto de lo esperado dijo?)
    F1         = promedio armónico de ambas.
    """
    if not tokens_respuesta or not tokens_referencia:  # evita división por cero
        return {"precision": 0.0, "cobertura": 0.0, "f1": 0.0}
    coincidencias = contar_coincidencias(tokens_referencia, tokens_respuesta)
    precision = coincidencias / len(tokens_respuesta)
    cobertura = coincidencias / len(tokens_referencia)
    f1 = 0.0 if precision + cobertura == 0 else 2 * precision * cobertura / (precision + cobertura)
    return {"precision": precision, "cobertura": cobertura, "f1": f1}


def calcular_metricas(texto_referencia: str, texto_respuesta: str) -> dict[str, float]:
    """Todo el camino: procesa AMBOS textos y calcula las tres métricas."""
    return calcular_precision_cobertura_f1(
        procesar_texto(texto_referencia), procesar_texto(texto_respuesta)
    )


def resumir_metricas(resultados: list[dict]) -> dict[str, float]:
    """Promedios de precisión, cobertura y F1 sobre muchos resultados."""
    if not resultados:
        return {"precision_promedio": 0, "cobertura_promedio": 0, "f1_promedio": 0}
    n = len(resultados)
    return {
        "precision_promedio": sum(r["precision"] for r in resultados) / n,
        "cobertura_promedio": sum(r["cobertura"] for r in resultados) / n,
        "f1_promedio": sum(r["f1"] for r in resultados) / n,
    }
