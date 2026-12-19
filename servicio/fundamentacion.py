"""Red de seguridad de la salida: la orientacion debe tener respaldo.

Reglas (simples y declaradas; no ven todo, ver docs/registro_alucinaciones.md):
  fuente_desconocida: cita un documento que no esta en el corpus.
  cifra_sin_respaldo: trae un numero que no aparece en las fuentes citadas.
  sin_respaldo:       trae texto sustantivo sin citar ninguna fuente.
Devuelve una lista de (codigo, detalle). El detalle es para quien depura;
al registro solo van los codigos, nunca el texto de la respuesta.
"""
import re

CIFRA = re.compile(r"\d+(?:[.,]\d+)*")


def problemas_de_respaldo(texto, fuentes, textos_por_fuente, mensajes_fijos):
    problemas = []
    if not fuentes:
        if texto not in mensajes_fijos:
            problemas.append(("sin_respaldo", "texto sin ninguna fuente"))
        return problemas
    desconocidas = [f for f in fuentes if f not in textos_por_fuente]
    if desconocidas:
        problemas.append(("fuente_desconocida", ",".join(desconocidas)))
        return problemas
    citado = " ".join(textos_por_fuente[f] for f in fuentes)
    for cifra in CIFRA.findall(texto):
        if cifra not in citado:
            problemas.append(("cifra_sin_respaldo", cifra))
    return problemas
