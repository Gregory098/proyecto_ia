"""Bloque 32 [Core], Paso 3: matriz de riesgos de ESTE proyecto (Lex Innova).

Probabilidad e impacto (1 a 5) son estimaciones con lo que se sabe HOY, contando las mitigaciones ya
construidas. Cada riesgo ALTO o CRITICO lleva un punto de supervisión humana asociado. Las filas
marcadas [AL LIMITE] están a un punto de cambiar de categoría: conviene revisarlas con otra persona.

Uso:  python src/matriz_riesgos.py     (imprime la matriz, la valida y escribe matriz_riesgos.md)
"""


def puntaje_riesgo(probabilidad, impacto):
    return probabilidad * impacto


def categoria_riesgo(puntaje):
    """Cortes fijados de antemano (convención del programa): >=15 CRITICO, >=9 ALTO, >=4 MEDIO."""
    if puntaje >= 15:
        return "CRITICO"
    if puntaje >= 9:
        return "ALTO"
    if puntaje >= 4:
        return "MEDIO"
    return "BAJO"


def esta_en_el_limite(probabilidad, impacto):
    """True si mover probabilidad o impacto UN punto cambia la categoría."""
    categoria_actual = categoria_riesgo(puntaje_riesgo(probabilidad, impacto))
    vecinos = [(probabilidad + 1, impacto), (probabilidad - 1, impacto),
               (probabilidad, impacto + 1), (probabilidad, impacto - 1)]
    for p2, i2 in vecinos:
        if not (1 <= p2 <= 5 and 1 <= i2 <= 5):
            continue
        if categoria_riesgo(puntaje_riesgo(p2, i2)) != categoria_actual:
            return True
    return False


RIESGOS = [
    {"riesgo": "Inyeccion de prompt via documento indexado o recuperado (texto de terceros que llega al contexto del modelo)",
     "probabilidad": 3, "impacto": 4,
     "mitigacion": "Roles separados, contexto delimitado y filtro de patrones en src/logging_rag.py (Bloque 31)",
     "supervision": "Si el filtro descarta un documento, la consulta queda marcada como revision_humana_requerida "
                    "en logs_rag.jsonl y una persona revisa la fuente antes de reindexar o responder.",
     "justificacion": "Hoy el corpus es propio (11 documentos controlados), pero el sistema esta pensado para "
                      "triage de relatos de clientes; un solo documento envenenado afecta a toda consulta que lo recupere."},
    {"riesgo": "Datos personales de clientes que terminen escritos en los logs (trazas del agente, registros de consumo, logs del servicio)",
     "probabilidad": 2, "impacto": 5,
     "mitigacion": "Gate 2: trazas.py, registro_rag.py y logging_rag.py guardan solo longitud y huella, nunca el texto; "
                   "test_gate2.py (test_3) y src/auditar_logs.py lo verifican (Bloque 31); trazas_agente.jsonl sigue en "
                   ".gitignore (U2.4)",
     "supervision": "Antes de compartir o subir cualquier log, una persona corre python src/auditar_logs.py y revisa "
                    "git status; el acceso a los archivos de log lo aprueba la persona responsable del proyecto.",
     "justificacion": "Antes del Gate 2, trazas.py guardaba la pregunta y la respuesta completas (probabilidad 3). Con el "
                      "codigo corregido baja a 2, no a 1: pueden quedar archivos viejos escritos antes del cambio y el "
                      "contenido que viaja al proveedor del modelo en cada consulta no lo controla este proyecto."},
    {"riesgo": "Respuesta con fundamento legal inventado o cita inexistente, presentada como si saliera del corpus",
     "probabilidad": 3, "impacto": 4,
     "mitigacion": "Prompt que obliga a citar y a admitir cuando el contexto no alcanza, y validacion de citas [N] "
                   "con extraer_citas (Bloque 26); en la prueba con Docker el modelo admitio que no alcanzaba (Bloque 28)",
     "supervision": "Ninguna respuesta es asesoria legal final: toda derivacion a un abogado exige aprobacion humana "
                    "(supervision.py, U2.4, Bloques 21-23) y el abogado revisa la ficha.",
     "justificacion": "Las pruebas con el modelo real fueron pocas (4 consultas y 1 sin respuesta), no alcanzan para descartarlo."},
    {"riesgo": "Derivacion irreversible a un abogado sin que nadie la apruebe",
     "probabilidad": 1, "impacto": 5,
     "mitigacion": "Aprobacion humana obligatoria, maximo 300 segundos, en supervision.py (U2.4, Bloques 21-23) "
                   "y limites de autonomia documentados (Bloque 23)",
     "supervision": "",
     "justificacion": "Con la aprobacion ya implementada y probada la probabilidad es minima; el impacto sigue siendo maximo."},
    {"riesgo": "Clave de API (GEMINI_API_KEY) subida por error al repositorio publico",
     "probabilidad": 2, "impacto": 5,
     "mitigacion": ".env en .gitignore y revision con grep de 'AIza' sobre el repositorio antes de entregar (Unidades 1 y 2.3)",
     "supervision": "Revision humana de git diff --cached y de grep -r AIza antes de cada git push; si aparece una "
                    "clave se revoca y se genera otra.",
     "justificacion": "El repositorio es publico y se hacen varios push por unidad: basta un descuido para exponerla."},
    {"riesgo": "Cuota o limite de peticiones agotado (429) deja al sistema sin responder",
     "probabilidad": 4, "impacto": 2,
     "mitigacion": "Reintentos con backoff exponencial y jitter en cliente.py (Bloque 14) y respaldo por ruta con "
                   "with_fallbacks en enrutamiento.py (Bloque 20)",
     "supervision": "",
     "justificacion": "Ya ocurrio de verdad: un GoogleRateLimitError durante la medicion de la U2.6. El impacto es bajo porque se recupera solo."},
    {"riesgo": "Cambiar el prompt de sistema sin dejar registro: no se sabe que version produjo una respuesta",
     "probabilidad": 2, "impacto": 3,
     "mitigacion": "Registro de versiones con huella y una prueba que falla si el prompt vigente no esta registrado "
                   "(src/registro_prompts.py, Bloque 32); la huella viaja en cada log (Bloque 31)",
     "supervision": "",
     "justificacion": "La prueba automatica avisa el cambio, pero solo si se ejecutan los tests."},
    {"riesgo": "Modelo de embeddings deprecado o cambiado sin aviso: el indice queda inconsistente con las consultas",
     "probabilidad": 2, "impacto": 4,
     "mitigacion": "Un solo modelo de embeddings para indexar y consultar, configurable con GEMINI_EMBEDDING_MODEL, "
                   "y reconstruccion completa del indice con indexar_corpus.py (Bloques 24-25)",
     "supervision": "",
     "justificacion": "Ya se vio en el programa que un modelo de embeddings puede quedar deprecado (Bloque 28)."},
]


def evaluar_matriz(riesgos):
    """Devuelve filas con puntaje, categoria y al_limite calculados (no modifica la lista original)."""
    filas = []
    for r in riesgos:
        fila = dict(r)
        fila["puntaje"] = puntaje_riesgo(r["probabilidad"], r["impacto"])
        fila["categoria"] = categoria_riesgo(fila["puntaje"])
        fila["al_limite"] = esta_en_el_limite(r["probabilidad"], r["impacto"])
        filas.append(fila)
    return sorted(filas, key=lambda f: -f["puntaje"])


def validar_matriz(riesgos) -> list[str]:
    """Las reglas de la actividad, como código: lista vacía = la matriz cumple."""
    problemas = []
    if len(riesgos) < 5:
        problemas.append(f"hay {len(riesgos)} riesgos y se piden al menos 5")
    claves = {"riesgo", "probabilidad", "impacto", "mitigacion"}
    for i, r in enumerate(riesgos):
        faltan = claves - set(r)
        if faltan:
            problemas.append(f"fila {i}: faltan las claves {sorted(faltan)}")
            continue
        for campo in ("probabilidad", "impacto"):
            valor = r[campo]
            if not isinstance(valor, int) or isinstance(valor, bool) or not 1 <= valor <= 5:
                problemas.append(f'fila {i}: "{campo}" debe ser un entero de 1 a 5')
    if problemas:
        return problemas
    filas = evaluar_matriz(riesgos)
    if not any(f["categoria"] in ("ALTO", "CRITICO") for f in filas):
        problemas.append("ninguna fila es ALTO o CRITICO: revisa si subestimas probabilidad o impacto")
    if len({f["categoria"] for f in filas}) == 1:
        problemas.append("todas las filas caen en la misma categoria: puntua cada riesgo por separado")
    for f in filas:
        if f["categoria"] in ("ALTO", "CRITICO") and not f.get("supervision", "").strip():
            problemas.append(f'{f["categoria"]} sin punto de supervision: {f["riesgo"][:50]}...')
    if sum(1 for r in riesgos if "Bloque" in r["mitigacion"]) < 2:
        problemas.append("al menos dos mitigaciones deben apuntar a algo construido, con su numero de bloque")
    return problemas


def a_markdown(filas) -> str:
    lineas = ["# Matriz de riesgos (Lex Innova)", "",
              "Probabilidad e impacto de 1 a 5, estimados con lo que se sabe hoy y con las mitigaciones ya construidas. "
              "Cortes: >=15 CRITICO, >=9 ALTO, >=4 MEDIO. `[AL LIMITE]`: un punto de diferencia cambia la categoria.", "",
              "| Categoria | Puntaje | Riesgo | P | I | Mitigacion construida | Punto de supervision |",
              "|---|---|---|---|---|---|---|"]
    for f in filas:
        marca = " [AL LIMITE]" if f["al_limite"] else ""
        sup = f.get("supervision") or "No requerido (MEDIO o BAJO)"
        lineas.append(f"| {f['categoria']}{marca} | {f['puntaje']} | {f['riesgo']} | {f['probabilidad']} | "
                      f"{f['impacto']} | {f['mitigacion']} | {sup} |")
    lineas += ["", "## Por que esa puntuacion", ""]
    lineas += [f"- **{f['riesgo'][:70]}**: {f['justificacion']}" for f in filas if f.get("justificacion")]
    return "\n".join(lineas) + "\n"


if __name__ == "__main__":
    filas = evaluar_matriz(RIESGOS)
    for f in filas:
        marca = "[AL LIMITE]" if f["al_limite"] else ""
        print(f"{f['categoria']:8} ({f['puntaje']:2}) - {f['riesgo'][:80]} {marca}")
    print()
    for f in filas:
        if f["al_limite"]:
            print("revisar con otra persona:", f["riesgo"][:80])
    problemas = validar_matriz(RIESGOS)
    print(f"\nvalidacion: {len(problemas)} problemas")
    for p in problemas:
        print(" -", p)
    if not problemas:
        with open("matriz_riesgos.md", "w", encoding="utf-8") as archivo:
            archivo.write(a_markdown(filas))
        print("matriz_riesgos.md generado")
