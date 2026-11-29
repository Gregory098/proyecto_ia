"""Ensayo del Bloque 13: provocar un rate limit a propósito (gasta tokens reales, poco)."""
import sys
import cliente
from cliente import consultar_modelo

N = int(sys.argv[1]) if len(sys.argv) > 1 else 10  # sube N si no aparece ningún 429

for i in range(N):
    try:
        respuesta = consultar_modelo(f"Pregunta de prueba número {i}. Responde en una frase.")
        print(f"Respuesta {i}: {respuesta[:40]}...")
    except RuntimeError as error:
        print(f"Respuesta {i} falló definitivamente: {error}")
print(f"Costo total del ensayo: ${cliente.costo_total_sesion:.5f}")
