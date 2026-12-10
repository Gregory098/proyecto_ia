"""Presupuesto de alcance del proyecto Lex Innova (Bloque 33).

Aplica cuatro reglas: factor de novedad, reserva para pruebas/documentacion/
defensa, margen de imprevistos y orden de entrada (imprescindibles primero,
luego los mas baratos; lo que exige sistemas reales se descarta siempre).
Lo que cambiarias segun tu caso esta arriba, con nombre.
"""

# Tareas con tecnologia que nunca usaste cuestan mas de lo que parece
FACTOR_NOVEDAD = 1.5
# Horas de laboratorio y evidencia que quedan en el modulo
HORAS_DISPONIBLES = 20
# Parte reservada para pruebas, documentacion y ensayo de la defensa
RESERVA_PRUEBAS_DOCS = 0.30
# Parte reservada para imprevistos
MARGEN_IMPREVISTOS = 0.20
# Capas que el MVP no puede dejar sin cubrir
CAPAS_OBLIGATORIAS = {"api", "rag", "contenedor"}

# Lista de funcionalidades del proyecto Lex Innova. Los ids coinciden con los
# de la ficha; el contenedor figura aqui como funcionalidad porque cuesta
# horas, y en la ficha es el requerimiento no funcional RNF-03.
funcionalidades = [
    {"id": "RF-01", "horas": 2, "capa": "api",
     "nombre": "Endpoint de casos con triage JSON (reutiliza triage_lex.py)",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-02", "horas": 2, "capa": "rag",
     "nombre": "Orientacion general con fuente citada desde vectorstore/",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-03", "horas": 2, "capa": "otra",
     "nombre": "Estado pendiente_revision_abogado y registro de casos",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RNF-03", "horas": 2, "capa": "contenedor",
     "nombre": "Contenedor que levanta el servicio con un comando",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-04", "horas": 2, "capa": "otra",
     "nombre": "Informe preescrito para el abogado (cadena_tres_pasos.py)",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-05", "horas": 3, "capa": "otra",
     "nombre": "Aprobacion del abogado con LangGraph antes de confirmar",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-06", "horas": 12, "capa": "otra",
     "nombre": "Interfaz web para clientes y panel de casos pendientes",
     "tipo": "deseable", "novedad": True, "sistema_real": False},
    {"id": "RF-07", "horas": 10, "capa": "otra",
     "nombre": "Cobro de honorarios y calculo de comision de la plataforma",
     "tipo": "deseable", "novedad": True, "sistema_real": True},
    {"id": "RF-08", "horas": 15, "capa": "otra",
     "nombre": "Asignacion a abogados reales y representacion de casos",
     "tipo": "deseable", "novedad": True, "sistema_real": True},
]


def horas_reales(f):
    return f["horas"] * (FACTOR_NOVEDAD if f["novedad"] else 1)


def presupuesto():
    neto = 1 - RESERVA_PRUEBAS_DOCS - MARGEN_IMPREVISTOS
    return round(HORAS_DISPONIBLES * neto, 2)


def recortar(lista):
    limite = presupuesto()
    usado = 0.0
    dentro, fuera = [], []
    orden = sorted(
        lista,
        key=lambda f: (f["tipo"] != "imprescindible", horas_reales(f)),
    )
    for f in orden:
        h = horas_reales(f)
        if f["sistema_real"]:
            fuera.append((f, "requiere datos o sistemas reales"))
        elif usado + h <= limite:
            dentro.append(f)
            usado += h
        else:
            fuera.append((f, "no cabe en el presupuesto"))
    return dentro, fuera, usado


def informe(lista):
    pedido = sum(horas_reales(f) for f in lista)
    dentro, fuera, usado = recortar(lista)
    print(
        f"Pedido: {pedido:.1f} h | Presupuesto: {presupuesto():.1f} h "
        f"({pedido / presupuesto():.1f} veces lo disponible)"
    )
    print(f"\nDENTRO DEL MVP ({usado:.1f} h):")
    for f in dentro:
        print(
            f"  {f['id']} {f['nombre']} [{f['capa']}, {horas_reales(f):.1f} h]"
        )
    print("\nFUERA DE ALCANCE:")
    for f, motivo in fuera:
        print(f"  {f['id']} {f['nombre']} -> {motivo}")
    faltantes = CAPAS_OBLIGATORIAS - {f["capa"] for f in dentro}
    if faltantes:
        print(
            "\nATENCION: capas obligatorias sin cubrir:",
            ", ".join(sorted(faltantes)),
        )
    else:
        print("\nLas tres capas obligatorias estan cubiertas.")


if __name__ == "__main__":
    informe(funcionalidades)
