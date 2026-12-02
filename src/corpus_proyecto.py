"""Corpus propio del Bloque 24: documentación breve de ESTE proyecto (Lex Innova).

Cada documento resume lo que de verdad hace un módulo del repositorio, y 'fuente' es el archivo
real de donde sale la información (así una cita [N] se puede verificar abriendo ese archivo).
Los documentos tratan temas relacionados pero distintos, para que la recuperación semántica
tenga algo que distinguir. El doc03 es el más largo (428 caracteres): con el chunk_size elegido el splitter lo parte en 2 chunks.
"""

DOCUMENTOS = [
    {"id": "doc01", "fuente": "cliente.py",
     "texto": "El cliente reintenta hasta 3 veces cuando la API responde con limite de peticiones "
              "(429), errores del servidor (5xx) o fallas de red, y lanza TimeoutError si se agotan "
              "los intentos. La espera entre intentos crece de forma exponencial con un componente "
              "aleatorio (jitter) y tiene un tope de 30 segundos."},
    {"id": "doc02", "fuente": "cliente.py",
     "texto": "Los errores de autenticacion nunca se reintentan: una clave invalida o rechazada "
              "(401, 403, o un 400 con API_KEY_INVALID, que es como responde Gemini) falla de "
              "inmediato con un ValueError, porque repetir la peticion no arreglaria nada."},
    {"id": "doc03", "fuente": "cliente.py",
     "texto": "El costo de cada llamada se registra con registrar_costo a partir de totalTokenCount, "
              "el total de tokens que informa la API, multiplicado por una tarifa referencial por "
              "cada 1000 tokens. Es una estimacion con tarifa de referencia, no el cobro real del "
              "proveedor. En el ensayo de 10 peticiones el costo total estimado fue de $0.00058. "
              "Para cobros reales hay que consultar la tarifa vigente del modelo en la "
              "documentacion oficial."},
    {"id": "doc04", "fuente": "metricas.py",
     "texto": "Para comparar textos se usan precision, recall y F1 calculados sobre las palabras "
              "en comun. Son metricas lexicales: miden coincidencia de palabras, no significado, "
              "asi que una parafrasis correcta puede puntuar bajo. Por eso se complementan con una "
              "revision cualitativa manual y con un documento de limites de la metrica."},
    {"id": "doc05", "fuente": "cadena_tres_pasos.py",
     "texto": "La cadena de tres pasos procesa el relato desordenado de un cliente: primero extrae "
              "los hechos relevantes sin opinar, luego propone la materia juridica probable y los "
              "datos que faltan preguntar, y al final arma una ficha en vinetas para el abogado. "
              "Cada paso convierte el texto en el diccionario que espera el siguiente."},
    {"id": "doc06", "fuente": "enrutamiento.py",
     "texto": "El enrutamiento clasifica cada mensaje de soporte como pregunta, queja o sugerencia. "
              "La categoria se normaliza con strip y lower antes de comparar, y un RunnableBranch "
              "elige la ruta. Cualquier categoria desconocida cae en la ruta por defecto, que es la "
              "de pregunta."},
    {"id": "doc07", "fuente": "enrutamiento.py",
     "texto": "Si el modelo falla dentro de una ruta, with_fallbacks prueba una alternativa y, si "
              "tambien falla, entrega un texto fijo de respaldo. Ademas, procesar_mensaje_seguro "
              "envuelve toda la cadena en un try/except que registra el error con logging y "
              "devuelve un mensaje entendible, de modo que el usuario nunca se queda sin respuesta."},
    {"id": "doc08", "fuente": "agente_con_herramientas.py",
     "texto": "El agente decide por si mismo que herramienta usar segun su descripcion. Tiene tres: "
              "buscar_procedimiento, que entrega orientacion general sobre tramites; "
              "calcular_indemnizacion, que estima la indemnizacion por anos de servicio; y "
              "derivar_a_abogado. Recuerda la conversacion por session_id y se corta tras 6 "
              "iteraciones como maximo."},
    {"id": "doc09", "fuente": "supervision.py",
     "texto": "Derivar un caso a un abogado es una accion irreversible, asi que la herramienta "
              "derivar_a_abogado exige aprobacion humana: un supervisor debe responder s por "
              "teclado en un maximo de 300 segundos. Si responde otra cosa, o no responde, la "
              "derivacion no se ejecuta. Cada decision, aprobada o no, queda registrada."},
    {"id": "doc10", "fuente": "trazas.py",
     "texto": "Cada interaccion del agente se guarda como una linea JSON en trazas_agente.jsonl, "
              "con la pregunta, las herramientas usadas y sus argumentos, y la respuesta final. "
              "Ese archivo puede contener datos de clientes, por lo que esta en .gitignore y no "
              "se sube al repositorio."},
    {"id": "doc11", "fuente": "tests/",
     "texto": "Las pruebas automaticas no necesitan internet ni clave de API: usan mocks y modelos "
              "falsos que devuelven respuestas guionadas. Por eso toda la suite corre en pocos "
              "segundos. El comportamiento con Gemini real se revisa aparte, con ensayos manuales "
              "y con las trazas."},
]
