"""Demo del Bloque 12: reintento con una petición simulada (sin internet ni API key)."""
import time
from typing import Callable, Any

intentos_previos = 0


def enviar_peticion_simulada() -> dict:
    global intentos_previos
    intentos_previos += 1
    if intentos_previos < 3:
        raise TimeoutError("límite de uso simulado")
    return {"contenido": "Respuesta simulada exitosa", "intento": intentos_previos}


def con_reintento(funcion: Callable[[], Any], intentos: int = 3, espera_segundos: float = 2) -> Any:
    for intento in range(1, intentos + 1):
        try:
            return funcion()
        except TimeoutError:
            if intento == intentos:
                raise
            print(f"Intento {intento} de {intentos} falló por límite de uso. Reintentando...")
            time.sleep(espera_segundos)


if __name__ == "__main__":
    print(con_reintento(enviar_peticion_simulada))
