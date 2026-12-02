# Lex Innova — Triage jurídico con IA (Gate 1)

Miniaplicación en Python que recibe el relato de un caso, lo envía a un modelo de
Gemini por API y devuelve una **clasificación estructurada** (materia, urgencia,
resumen y una orientación provisoria).

Es la primera capa de Lex Innova, una plataforma intermediaria entre personas o
empresas con un problema jurídico o administrativo y el abogado adecuado. Esta
versión **no reemplaza a un abogado**: ordena el caso para derivarlo y entrega una
orientación general, siempre acompañada de una advertencia.

## Qué hace

1. Recibe un relato de texto (por defecto, un caso de ejemplo de acoso laboral).
2. Lo envía a Gemini con un **prompt de sistema** que fija el rol, las materias
   permitidas y las reglas de prudencia.
3. Exige la respuesta en **JSON** y la valida (campos, materia y urgencia permitidas).
4. Traduce los fallos del proveedor (llave inválida, límite de uso, modelo no
   encontrado, timeout, caída de red) a mensajes claros, sin que el programa se caiga.

Ejemplo de salida:

```json
{
  "materia": "ley_karin",
  "urgencia": "alta",
  "resumen": "Un trabajador reporta hostigamiento reiterado por parte de su jefatura...",
  "orientacion_provisoria": "Es recomendable documentar todas las situaciones...",
  "advertencia": "Esta es una orientación provisoria y general que debe ser confirmada por un abogado especialista."
}
```

## Requisitos

- Python 3.10 o superior (probado con 3.12)
- Git
- Una llave de la API de Gemini (gratuita): https://aistudio.google.com/apikey

## Instalación

**Linux / macOS**

```bash
git clone https://github.com/Gregory098/proyecto_ia.git
cd proyecto_ia
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/Gregory098/proyecto_ia.git
cd proyecto_ia
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

## Configuración

Abre el archivo `.env` (nunca se sube al repositorio) y completa:

```
GEMINI_API_KEY=tu_llave_real
GEMINI_MODEL=nombre_del_modelo
```

Para ver qué modelos puede usar tu llave (elige uno que diga `flash`):

```bash
curl -s -H "x-goog-api-key: $GEMINI_API_KEY" https://generativelanguage.googleapis.com/v1beta/models | jq -r '.models[] | select(.supportedGenerationMethods | index("generateContent")) | .name'
```

Si un modelo responde 404 o 429, prueba con otro de la lista.

## Ejecución

```bash
# Caso de ejemplo
python src/triage_lex.py

# Caso propio
python src/triage_lex.py "Me despidieron sin carta de aviso y no me pagaron el finiquito"
```

## Pruebas

```bash
python -m unittest discover -s tests
```

Son 19 pruebas que **no consumen la API**: simulan sus respuestas y verifican la
entrada vacía, llave ausente, errores 401 y 429, timeout, caída de conexión,
respuesta que no es JSON, campos faltantes y materia no reconocida.

## Estructura del repositorio

```
src/triage_lex.py          Módulo principal (armar, enviar, extraer, validar, costo)
tests/test_triage_lex.py   Pruebas unitarias (sin consumir la API)
prompts/                   Banco de prompts, prueba de consistencia y su registro
scripts/comparar_modelos.py  Compara dos modelos (latencia, tokens, costo)
docs/                      Diagrama, decisión de arquitectura y evidencias
.env.example               Variables de entorno necesarias (sin valores reales)
requirements.txt           Dependencias con versiones fijas
```

## Decisiones de diseño

- **Funciones pequeñas y separadas** (`armar_peticion`, `enviar_peticion`,
  `extraer_texto`, `validar_triage`): cada una hace una cosa y se puede probar sola.
- **Salida en JSON validada**: el resto de la plataforma necesita datos
  estructurados; por eso no se confía en texto libre del modelo.
- **Temperatura baja (0.2)**: se prioriza consistencia sobre creatividad.
- **Prompt con reglas de prudencia**: el modelo no debe inventar artículos, leyes ni
  plazos, ni repetir datos personales sensibles.
- **Secretos fuera del código**: la llave vive en `.env`, excluido por `.gitignore`.

## Banco de prompts y comparación de modelos

```bash
python prompts/test_consistencia.py          # 3 repeticiones por prompt
python scripts/comparar_modelos.py MODELO_A MODELO_B 5
```

## Límites conocidos

- Es una orientación **provisoria**; no constituye asesoría jurídica.
- No guarda casos ni documentos todavía.
- No debe usarse con datos personales sensibles reales mientras no existan controles
  de privacidad.
- La clasificación depende del modelo elegido y puede variar entre ejecuciones.

## Evidencias del Gate 1

- Diagrama de arquitectura: `docs/arquitectura.png`
- Decisión de modelo con datos reales: `docs/decision-arquitectura.md`
- Banco de prompts y registro de consistencia: `prompts/`
- Registro de ensayo de instalación limpia: `docs/ensayo_instalacion_limpia.md`

## Próximos pasos

## Cliente modular con reintentos (Unidad 2.1)

`src/cliente.py` expone `consultar_modelo(pregunta, system_instruction="")`. Por dentro:

- Clasifica errores: credencial inválida (401/403, o 400 con `API_KEY_INVALID`) → `ValueError`, sin reintento;
  429, 5xx y fallos de red → `TimeoutError`, con reintento.
- Reintenta con backoff exponencial (2 s, 4 s, 8 s), techo de 30 s y jitter del 10 %.
  Al agotar los intentos lanza `RuntimeError` con un mensaje claro.
- Registra tokens y costo estimado por operación y el acumulado de la sesión.

Pruebas (sin red ni costo): `python -m pytest -q`
Demo del reintento simulado: `python src/demo_reintento_mock.py`
Ensayo real de rate limit: `python src/ensayo_rate_limit.py 10`

### Registro del ensayo de rate limit

- Fecha: 2026-11-25
- Peticiones enviadas: 10 (secuenciales)
- Petición donde apareció el primer 429: no apareció
- Esperas observadas: ninguna (0 reintentos activados)
- Costo total del ensayo: $0.00058 (estimado con precio referencial de $0.002 por 1000 tokens, no el precio real del modelo)
- Resultado: las 10 peticiones terminaron con éxito al primer intento; el límite del proveedor es mayor que este ritmo
- Nota: el reintento se verificó además con la demo simulada y con pruebas unitarias que fuerzan 429, 500 y 503.
- Hallazgo: con una clave falsa, Gemini responde HTTP 400 (no 401); el cliente lo reconoce y lanza `ValueError`.

## Orquestación con LangChain (Unidad 2.3)

- `src/modelo_langchain.py`: crea el modelo desde `.env` (GEMINI_API_KEY, GEMINI_MODEL).
- `src/cadena_tres_pasos.py` (Bloque 18): relato -> hechos -> materia -> ficha.
- `src/enrutamiento.py` (Bloques 19-20): clasifica, bifurca (pregunta/queja/sugerencia + ruta por defecto), `with_fallbacks` por ruta y `try/except` + logging general.
- Pruebas sin red (mocks): `pytest` -> `tests/test_cadena_tres_pasos.py`, `tests/test_orquestacion.py`.

## Agentes, herramientas y memoria (Unidad 2.4)

- `src/herramientas_agente.py` (Bloques 21-22): herramientas de riesgo bajo (`buscar_procedimiento`, `calcular_indemnizacion` con `args_schema`).
- `src/agente_con_herramientas.py`: agente `create_tool_calling_agent` + `AgentExecutor`, memoria por `session_id` y `consultar_agente` (invoca, registra traza, nunca deja sin respuesta).
- `src/supervision.py` (Bloque 23): `derivar_a_abogado` (riesgo alto) con aprobación humana con límite de tiempo y registro de decisiones.
- `src/trazas.py`: `registrar_traza` y `marcar_repeticiones_sospechosas`.
- `docs/limites_autonomia_agente.md`: límites de autonomía del agente (entrega Core del Bloque 23).
- Pruebas sin red con un modelo falso: `pytest`.

## RAG y bases de datos vectoriales (Unidad 2.5)

- `src/corpus_proyecto.py`: corpus propio (11 documentos con su `fuente`, extraídos de lo que hace cada módulo del repo).
- `src/indexar_corpus.py` (Bloques 24-25): chunking recursivo + embeddings reales de Gemini + persistencia en Chroma (`vectorstore/`, ignorada por git).
- `src/recuperacion.py` (Bloque 26): recuperación semántica y prompt dinámico con contexto numerado y fuente citada.
- `src/evaluacion_recuperacion.py` (Bloque 27): precision@k / recall@k sobre 12 casos etiquetados antes de recuperar; registro en `resultados_evaluacion.txt`.
- `src/registro_rag.py` + `src/resumen_registros.py` (Bloque 28 Core): latencia por etapa y tokens reales por consulta -> `registros_latencia_costo.jsonl`.
- `src/rag_comun.py`, `src/preflight.py`: piezas compartidas y chequeo gratuito del índice.
- Pruebas sin red (embeddings falsos): `pytest`.

### Resultados medidos (corpus de 11 documentos, 12 chunks; chunk_size=350, overlap=50)

- **Recuperación (k=3):** recall 1.000 y precisión 0.319. La precisión está limitada a 0.33 por diseño: cada pregunta tiene un único documento relevante y se recuperan 3. En las 11 preguntas con respuesta el documento correcto estuvo siempre dentro de los 3 y quedó en primer lugar.
- **Comparación con k=1:** precisión 0.917 y recall 1.000 (el 0.917 es 11/12, porque el caso sin respuesta cuenta como 0.00). El detalle está en `resultados_evaluacion_k1.txt`. Se deja k=3 por defecto: el corpus es pequeño y cada pregunta tiene una sola respuesta, así que con una pregunta que necesite dos documentos k=1 perdería recall.
- **Pregunta sin respuesta en el corpus (Docker):** el buscador igual devuelve k fragmentos, porque siempre trae los más cercanos. Quien evita la invención es el prompt: el modelo respondió que el contexto no alcanza para responder.
- **Costo:** con k=3 la entrada fue de 280 a 290 tokens (≈ $0.00064 por consulta); con k=6 fue de 510 tokens (≈ $0.00109), unos 76% más de entrada para una respuesta igual de buena. Las tarifas son referenciales, no las reales.
- **Latencia:** el total por consulta varió entre 1.0 y 2.4 segundos. Con solo 4 muestras la variación se explica por la red y la primera llamada, así que no permite concluir que k altere la latencia.
- **Límites:** las etiquetas de relevancia las escribí yo leyendo el corpus, antes de ver los resultados; el corpus es propio y pequeño; y precisión/recall miden si se recuperó el documento correcto, no si la respuesta final es buena.

## Personalización de modelos: RAG, fine-tuning y soft-prompting (Unidad 2.6)

Caso elegido: el clasificador de mensajes de soporte de `src/enrutamiento.py`. El modelo ya sabe
distinguir preguntas, quejas y sugerencias (no le falta información, así que no es un caso de RAG);
lo que se busca es una salida con estructura consistente (JSON con `categoria` y `urgencia`).

- `src/verificar_entorno.py`: comprueba, sin llamar a la API, el SDK `google-genai`, sus tipos de tuning y la clave.
- `src/dataset_tuning.py` (Bloque 29): 15 ejemplos etiquetados (5 por categoría), balance, validación de formato
  y de valores permitidos, y construcción del trabajo de PEFT. No llama a la API salvo con `--enviar`.
- `src/medir_formato.py` (Bloque 30): mide, con 20 llamadas reales al modelo base, cuántas respuestas
  cumplen el formato (criterio estricto: JSON crudo, sin limpiar). Resultado en `resultado_formato.json`.
- `src/decision.py` (Bloque 30 Core): aplica el método de decisión de cinco preguntas usando esa medición y
  genera el esqueleto de `decision_personalizacion.md`; con `--sensibilidad` cambia una respuesta a la vez.
- `decision_personalizacion.md`: la decisión fundamentada (problema, puntaje, técnica elegida, qué haría falta).
- Pruebas sin red: `tests/test_u26.py`.

## Observabilidad, seguridad y gobernanza técnica (Unidad 2.7)

- `src/logging_rag.py` (Bloque 31): flujo RAG auditable. Logs en JSON con `trace_id` (contextvars), registro de
  consumo (tokens reales) y defensa contra inyección de prompt en tres capas: roles separados, contexto
  delimitado con `<contexto>` y filtro de patrones sobre lo recuperado. Los logs guardan longitud y huella,
  nunca el texto de la pregunta ni de los documentos. Evidencia de una corrida real en `logs_rag.jsonl`.
- `src/registro_prompts.py` (Bloque 32): versionado del prompt de sistema con huella, autor, nota y modelo;
  se guarda en `registro_prompts.json`. Una prueba falla si el prompt del código no está registrado.
- `src/grafo_supervision.py` (Bloque 32): punto de supervisión humana con LangGraph (`interrupt`): una versión
  nueva del prompt no se activa hasta que una persona aprueba; solo un `True` literal aprueba.
- `src/matriz_riesgos.py` (Bloque 32 Core): matriz con 8 riesgos reales del proyecto, validada por código;
  el resultado queda en `matriz_riesgos.md`.
- Pruebas sin red: `tests/test_u27.py`.

## Gate 2: servicio RAG modular de punta a punta (Unidad 2.8)

Un solo punto de entrada, `src/servicio_rag.py`, une todo el Módulo 2: índice persistido (U2.5), recuperación con
citas, filtro de inyección y logs con `trace_id` (U2.7), medición de tiempos y tokens (U2.5/U2.7), y el punto de
supervisión humana (U2.7).

### Instalar y correr desde cero

```bash
git clone https://github.com/Gregory098/proyecto_ia.git
cd proyecto_ia
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # y escribe tu GEMINI_API_KEY dentro de .env
python src/indexar_corpus.py    # crea el índice persistido en vectorstore/ (una sola vez)
python src/servicio_rag.py "¿qué pasa si la clave de API es inválida?"
```

La respuesta incluye un pie `Fuentes:` con el archivo de donde salió cada afirmación. Si el modelo no cita nada,
la consulta queda marcada para revisión humana; si todo el contexto recuperado es sospechoso, el servicio responde
que no tiene información verificada y ni siquiera llama al modelo. Si la API falla, el servicio devuelve un error
controlado (código de salida 1) en vez de un Traceback.

Otros comandos:

| Qué hace                                               | Comando                                         |
| ------------------------------------------------------ | ----------------------------------------------- |
| Agregar al índice solo los chunks nuevos o modificados | `python src/servicio_rag.py --actualizar`       |
| Ensayo completo sin red (embeddings y modelo falsos)   | `python src/ensayo_gate2.py`                    |
| Los 4 criterios no compensables                        | `python -m pytest test_gate2.py -v`             |
| Toda la batería de pruebas (sin red)                   | `pytest -q`                                     |
| Revisar el entorno antes de entregar                   | `python src/verificar_gate2.py`                 |
| Buscar datos personales o texto crudo en los logs      | `python src/auditar_logs.py`                    |
| Autoevaluación contra la rúbrica                       | `python src/rubrica_gate2.py`                   |
| Punto de supervisión humana (tú decides por teclado)   | `python src/grafo_supervision.py --interactivo` |

### Dónde está la evidencia de cada dimensión de la rúbrica

| Dimensión                          | Archivos                                                                                                                              |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| Pipeline RAG funcional             | `src/servicio_rag.py`, `src/indexar_corpus.py`, `src/recuperacion.py`, `src/ensayo_gate2.py`                                          |
| Recuperación y citación            | `src/evaluacion_recuperacion.py`, `resultados_evaluacion.txt`, pie `Fuentes:` del servicio                                            |
| Costo, latencia y checklist        | `src/registro_rag.py`, `src/resumen_registros.py`, `registros_latencia_costo.jsonl`, `src/verificar_gate2.py`                         |
| Personalización justificada        | `decision_personalizacion.md`, `src/decision.py`, `resultado_formato.json`                                                            |
| Observabilidad y trazabilidad      | `src/logging_rag.py`, `logs_rag.jsonl`                                                                                                |
| Seguridad, versionado y gobernanza | `src/logging_rag.py` (inyección), `src/registro_prompts.py`, `src/grafo_supervision.py`, `src/matriz_riesgos.py`, `matriz_riesgos.md` |

### Los 4 criterios no compensables y cómo se comprueban

1. **El pipeline corre sin excepciones:** `test_1` y el código de salida de `python src/servicio_rag.py` (`echo $?` debe dar 0).
2. **Cada respuesta cita su fuente:** `test_2`; el pie `Fuentes:` lista cada archivo citado.
3. **Sin contenido crudo en los logs:** `test_3` (con un correo de prueba) y `python src/auditar_logs.py` sobre los archivos reales. Los logs guardan solo longitudes, huellas y conteos.
4. **Supervisión humana funcionando:** `test_4` pausa el grafo de LangGraph con `interrupt()` y lo retoma con `Command(resume=True)`; solo un `True` literal aprueba.

### Límites conocidos

- El filtro de inyección es una lista negra de patrones: un ataque redactado con otras palabras lo esquiva; por eso se combina con roles separados y contexto delimitado.
- El corpus tiene 11 documentos propios: las métricas de recuperación son una muestra pequeña. La precisión@3 es baja por construcción (un solo documento relevante por pregunta).
- La actualización incremental agrega y modifica chunks, pero no borra los documentos que desaparecen del corpus.
- Las tarifas de costo son referenciales, no el cobro real del proveedor.

## Derechos

Entrega académica. Todos los derechos reservados (ver `NOTICE.md`).
