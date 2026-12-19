"""Registro de la prueba de transferencia con otra persona.

PLANTILLA SIN DATOS: se llena DESPUES de la sesion con lo que paso de
verdad. Una persona que no conoce el proyecto lo pone en marcha usando
solo el README y docs/api.md, mientras quien lo hizo la observa sin
ayudarla. Aqui se anota lo que ocurrio, no lo que se quiso decir.

Mientras PASADAS y OBSERVACIONES esten vacias, verificar_transferencia.py
falla a proposito: no hay prueba que registrar. No se inventan datos.
"""

LECTOR = "[completar: quien hizo la prueba, y en que sistema]"
META = {"minutos": 30, "preguntas": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

# Una pasada por sesion:
# {"numero": 1, "minutos": 34, "preguntas_al_autor": 2, "llego_a_respuesta": True}
PASADAS = []

# Una observacion por cada vez que la persona se detuvo:
# {"id": "T-01", "pasada": 1, "momento": "...", "que_paso": "...",
#  "pregunto": True, "causa": "documentacion", "arreglo": "...",
#  "verificacion": ("docs/api.md", "frase que debe aparecer"),
#  "estado": "resuelta"}
# Si la causa es "producto": en vez de "verificacion" lleva "ref": "LIM-05"
# y "estado": "declarada".
OBSERVACIONES = []
