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
    {"numero": 2, "minutos": None, "preguntas_al_autor": 7,
     "llego_a_respuesta": True},
    {"numero": 3, "minutos": None, "preguntas_al_autor": 8,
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
    {
        "id": "T-10", "pasada": 2, "momento": "configurar",
        "que_paso": 'REGISTRO_CASOS esta documentada pero no aparece en .env.example.',
        "pregunto": True, "causa": "documentacion",
        "arreglo": 'El README dice que la variable no va en .env.example a proposito, porque la imagen la fija.',
        "verificacion": ('README.md', 'no está en .env.example a propósito'),
        "estado": "resuelta",
    },
    {
        "id": "T-11", "pasada": 2, "momento": "ejecutar ejemplos",
        "que_paso": 'Los ejemplos en Python usan httpx2 y parece una errata de httpx.',
        "pregunto": True, "causa": "documentacion",
        "arreglo": 'El README aclara que httpx2 es el paquete real, instalado por requirements-dev.txt.',
        "verificacion": ('README.md', 'no es una errata de httpx'),
        "estado": "resuelta",
    },
    {
        "id": "T-12", "pasada": 2, "momento": "detener",
        "que_paso": 'No quedaba claro si el registro persiste tras docker compose down.',
        "pregunto": True, "causa": "documentacion",
        "arreglo": 'La seccion Como detener dice que no hay volumen y que el registro se borra.',
        "verificacion": ('README.md', 'No hay volumen'),
        "estado": "resuelta",
    },
    {
        "id": "T-13", "pasada": 2, "momento": "usar la API",
        "que_paso": 'No se explicaba que pasa al superar CASO-9999.',
        "pregunto": True, "causa": "documentacion",
        "arreglo": 'Nota en api.md: el siguiente seria CASO-10000, que la consulta rechaza; el MVP usa datos ficticios.',
        "verificacion": ('docs/api.md', 'CASO-10000'),
        "estado": "resuelta",
    },
    {
        "id": "T-14", "pasada": 2, "momento": "comprobar",
        "que_paso": 'No se decia de donde sale la imagen lex-innova/api:0.2 que revisa buscar_secretos.py.',
        "pregunto": True, "causa": "documentacion",
        "arreglo": 'El README dice que la construye docker compose up -d --build y que debe ejecutarse antes.',
        "verificacion": ('README.md', 'la construye `docker compose up -d --build`'),
        "estado": "resuelta",
    },
    {
        "id": "T-15", "pasada": 2, "momento": "arrancar sin Docker",
        "que_paso": 'No se decia si uvicorn carga .env por si solo.',
        "pregunto": True, "causa": "documentacion",
        "arreglo": 'El README aclara que el servicio solo lee variables de entorno y que Compose carga .env.',
        "verificacion": ('README.md', 'no carga `.env` por sí mismo'),
        "estado": "resuelta",
    },
    {
        "id": "T-16", "pasada": 2, "momento": "usar la API",
        "que_paso": 'El formato de fecha de GET /casos/{caso_id} no estaba especificado.',
        "pregunto": True, "causa": "documentacion",
        "arreglo": 'api.md documenta fecha en formato ISO 8601 y que solo trae metadatos.',
        "verificacion": ('docs/api.md', 'formato ISO 8601'),
        "estado": "resuelta",
    },
    {
        "id": "T-17", "pasada": 2, "momento": "leer la estructura",
        "que_paso": 'El lector recibio api.md suelto y no vio que el repo lo guarda en docs/api.md.',
        "pregunto": False, "causa": "expectativa",
        "arreglo": 'El README ya cita docs/api.md; fue un efecto de entregar los archivos por separado.',
        "verificacion": ('README.md', 'documentadas con ejemplos reales en'),
        "estado": "resuelta",
    },
    {
        "id": "T-18", "pasada": 2, "momento": "configurar",
        "que_paso": 'El valor nombre_del_modelo de GEMINI_MODEL podia confundirse con un valor real.',
        "pregunto": False, "causa": "documentacion",
        "arreglo": 'El README dice que es un marcador que no se valida con el motor simulado.',
        "verificacion": ('README.md', 'es un marcador'),
        "estado": "resuelta",
    },
    {
        "id": "T-19", "pasada": 3, "momento": "obtener el proyecto",
        "que_paso": 'No decia si el repositorio es publico ni la rama.',
        "pregunto": True, "causa": "documentacion",
        "arreglo": 'El README dice que el repositorio es publico y la rama main.',
        "verificacion": ('README.md', 'El repositorio es público'),
        "estado": "resuelta",
    },
    {
        "id": "T-20", "pasada": 3, "momento": "instalar",
        "que_paso": 'El lector no vio requirements*.txt y dudo de httpx2.',
        "pregunto": True, "causa": "expectativa",
        "arreglo": 'Ya estaba dicho: se instala con requirements-dev.txt. El lector no recibio ese archivo: limite de la prueba, no de la documentacion.',
        "verificacion": ('README.md', 'Se instala con `requirements-dev.txt`.'),
        "estado": "resuelta",
    },
    {
        "id": "T-21", "pasada": 3, "momento": "arrancar sin Docker",
        "que_paso": 'No se decia que hace falta permiso de escritura para el registro.',
        "pregunto": True, "causa": "documentacion",
        "arreglo": 'El README lo dice y ofrece cambiar REGISTRO_CASOS; aclara que la interfaz solo se levanta con Compose.',
        "verificacion": ('README.md', 'permiso de escritura'),
        "estado": "resuelta",
    },
    {
        "id": "T-22", "pasada": 3, "momento": "usar la API",
        "que_paso": 'CASO-0000 parecia un identificador valido.',
        "pregunto": True, "causa": "documentacion",
        "arreglo": 'README y api.md dicen que CASO-0000 solo muestra el formato.',
        "verificacion": ('README.md', 'no existe CASO-0000'),
        "estado": "resuelta",
    },
    {
        "id": "T-23", "pasada": 3, "momento": "usar la API",
        "que_paso": 'No se explicaba la regla de urgencia ni el casing de tipo_cliente.',
        "pregunto": True, "causa": "documentacion",
        "arreglo": 'Notas de POST /casos en api.md con ambas reglas.',
        "verificacion": ('docs/api.md', 'alta para ley_karin'),
        "estado": "resuelta",
    },
    {
        "id": "T-24", "pasada": 3, "momento": "probar un error",
        "que_paso": 'No se sabia si el 503 tiene el mismo JSON que el 422.',
        "pregunto": True, "causa": "documentacion",
        "arreglo": 'Nota en api.md: misma forma y codigo servicio_no_disponible.',
        "verificacion": ('docs/api.md', 'servicio_no_disponible'),
        "estado": "resuelta",
    },
    {
        "id": "T-25", "pasada": 3, "momento": "ejecutar verificadores",
        "que_paso": 'Pregunto otra vez el orden y los requisitos de los verificadores.',
        "pregunto": True, "causa": "expectativa",
        "arreglo": 'Ya estaba en el README (raiz del repo, entorno activo, Docker solo en dos). No se agrega nada nuevo.',
        "verificacion": ('README.md', 'Se ejecutan desde la raíz del repositorio'),
        "estado": "resuelta",
    },
    {
        "id": "T-26", "pasada": 3, "momento": "operar",
        "que_paso": 'Pregunto por permisos de /datos y limites de payload.',
        "pregunto": True, "causa": "expectativa",
        "arreglo": 'Fuera del alcance del MVP con datos ficticios; no se documenta lo que no se midio.',
        "verificacion": ('README.md', 'Los datos son ficticios'),
        "estado": "resuelta",
    },
]
