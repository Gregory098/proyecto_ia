"""Registro de la prueba de transferencia.

LECTOR: Gemini (una IA), NO una persona. No hubo compañero disponible, asi
que se uso un modelo como lector nuevo: se le dieron SOLO README.md y
docs/api.md y se le pidio anotar cada vacio o conjetura. Por eso el tiempo
no se mide (META minutos None): la meta es llegar sin preguntas al autor,
es decir, sin vacios que obliguen a adivinar. Es una revision, no sustituye
una prueba con una persona, y asi se declara en la entrega.
"""

LECTOR = "Gemini (IA), sin persona: lectura de README.md y docs/api.md"
META = {"minutos": None, "preguntas": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

PASADAS = [
    {"numero": 1, "minutos": None, "preguntas_al_autor": 4,
     "llego_a_respuesta": True},
]

OBSERVACIONES = [
    {
        "id": "T-01", "pasada": 1, "momento": "obtener el proyecto",
        "que_paso": "No hay URL del repositorio ni la carpeta desde la que "
        "se ejecutan los comandos.",
        "pregunto": True, "causa": "documentacion",
        "arreglo": "Seccion Obtener el proyecto con git clone y cd.",
        "verificacion": ("README.md",
                         "git clone https://github.com/Gregory098/proyecto_ia.git"),
        "estado": "resuelta",
    },
    {
        "id": "T-02", "pasada": 1, "momento": "configurar",
        "que_paso": "No se muestra el contenido de .env.example ni los "
        "valores por omision.",
        "pregunto": True, "causa": "documentacion",
        "arreglo": "Bloque con el contenido de .env.example en Configuracion.",
        "verificacion": ("README.md", "Contenido de .env.example"),
        "estado": "resuelta",
    },
    {
        "id": "T-03", "pasada": 1, "momento": "arrancar",
        "que_paso": "No se dice si hay variantes de Compose (override, "
        "perfiles).",
        "pregunto": False, "causa": "documentacion",
        "arreglo": "La estructura aclara que solo hay un compose.yaml.",
        "verificacion": ("README.md", "No hay variantes de Compose"),
        "estado": "resuelta",
    },
    {
        "id": "T-04", "pasada": 1, "momento": "usar la API",
        "que_paso": "api.md no dice si tipo_cliente es obligatorio ni que "
        "pasa con campos extra.",
        "pregunto": True, "causa": "documentacion",
        "arreglo": "Columna Obligatorio y nota de campos extra, generadas "
        "desde el contrato.",
        "verificacion": ("docs/api.md", "Obligatorio"),
        "estado": "resuelta",
    },
    {
        "id": "T-05", "pasada": 1, "momento": "usar la API",
        "que_paso": "No se explica como se asigna el correlativo de caso, "
        "el limite ni la concurrencia.",
        "pregunto": False, "causa": "documentacion",
        "arreglo": "Notas en POST /casos: correlativo hasta CASO-9999 y sin "
        "limite de tasa.",
        "verificacion": ("docs/api.md", "hasta CASO-9999"),
        "estado": "resuelta",
    },
    {
        "id": "T-06", "pasada": 1, "momento": "probar un error",
        "que_paso": "Hay 502 y 503 documentados sin ejemplo ni criterio de "
        "reintento.",
        "pregunto": False, "causa": "documentacion",
        "arreglo": "Nota que explica que el 503 esta reservado al modelo "
        "real y cuando reintentar.",
        "verificacion": ("docs/api.md", "reservado para cuando el modelo real"),
        "estado": "resuelta",
    },
    {
        "id": "T-07", "pasada": 1, "momento": "ejecutar verificadores",
        "que_paso": "No se dice desde donde ni en que orden se ejecutan los "
        "verificadores ni cuales necesitan Docker.",
        "pregunto": True, "causa": "documentacion",
        "arreglo": "Aclaracion en Como comprobar: raiz del repo, entorno "
        "activo, y que verificar_stack.py necesita Docker.",
        "verificacion": ("README.md", "Se ejecutan desde la raíz del repositorio"),
        "estado": "resuelta",
    },
    {
        "id": "T-08", "pasada": 1, "momento": "ejecutar verificadores",
        "que_paso": "verificar_mitigaciones.py se menciona pero no esta en "
        "la lista de verificadores.",
        "pregunto": False, "causa": "documentacion",
        "arreglo": "Se agregan a la lista los verificadores nuevos.",
        "verificacion": ("README.md", "ataques, alucinaciones y fugas"),
        "estado": "resuelta",
    },
    {
        "id": "T-09", "pasada": 1, "momento": "leer la estructura",
        "que_paso": "Cita archivos de docs/ que el lector no tenia y no sabe "
        "si hacen falta para operar.",
        "pregunto": False, "causa": "expectativa",
        "arreglo": "La estructura aclara que docs/ son registros de apoyo.",
        "verificacion": ("README.md", "no hacen falta para ejecutar el servicio"),
        "estado": "resuelta",
    },
]
