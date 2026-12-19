"""Envia UNA peticion a la aplicacion en memoria y muestra la respuesta.

Uso:
    python mirar.py GET /casos/CASO-9999
    python mirar.py POST /casos '{"relato": "Me despidieron ayer", "tipo_cliente": "persona"}'
"""
import json
import sys

from ejecutar_matriz import abrir_cliente


def main(argumentos):
    if len(argumentos) < 2:
        print(__doc__)
        return 2
    metodo, ruta = argumentos[0], argumentos[1]
    cuerpo = json.loads(argumentos[2]) if len(argumentos) > 2 else None
    r = abrir_cliente().request(metodo, ruta, json=cuerpo)
    print(f"estado {r.status_code}")
    print(r.text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
