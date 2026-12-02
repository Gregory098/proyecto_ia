# Decision de personalizacion

## 1. El problema

El clasificador de mensajes de soporte de enrutamiento.py no siempre devuelve una estructura consistente; el modelo ya sabe distinguir preguntas, quejas y sugerencias, lo que debe garantizarse es la salida (un JSON con categoria y urgencia).

## 2. Resultado del metodo de decision

- PEFT: 3 puntos
- RAG: 2 puntos
- Fine-tuning completo: 1 puntos

Evidencia de cada respuesta:

- informacion_cambia_seguido = False: Las tres categorías (pregunta, queja, sugerencia) y los valores de urgencia son fijos; el clasificador no consulta ningún documento que cambie.
- problema_de_formato_o_tono = True: 5 de 20 respuestas del modelo base no cumplieron el formato JSON (25.0 %; umbral 3 o más).
- dataset_grande_y_de_calidad = False: hay 15 ejemplos etiquetados y el mínimo del curso es 200.
- presupuesto_limitado_o_iterar_rapido = True: Necesito ver el efecto de un cambio en menos de un día: el proyecto avanza por unidades y cada intento de entrenamiento tarda de minutos a horas. Además, la cuota de mi clave de API ya se agotó durante la medición (GoogleRateLimitError).
- necesita_multiples_variantes = False: Un solo clasificador sirve a todo el sistema de enrutamiento.

## 3. Tecnica elegida y por que

Elijo **PEFT**. El método dio un ganador claro, sin empate: PEFT 3 puntos, RAG 2 y fine-tuning completo 1.

El problema es de comportamiento y no de información. En la medición, las 15 respuestas que cumplieron el formato clasificaron bien la categoría (15/15), así que el modelo sabe clasificar; las 5 que fallaron lo hicieron solo por envolver el JSON en un bloque markdown. Por eso descarto RAG: no falta información, y sus 2 puntos vienen únicamente de la pregunta de presupuesto. Descarto el fine-tuning completo porque el dataset tiene 15 ejemplos, lejos de los 200 que fija el curso, y reentrenar todos los parámetros para aprender un formato es desproporcionado. El soft-prompting no está disponible en la API gestionada de Gemini.

Análisis de sensibilidad: el resultado se mantiene si cambia cualquiera de las respuestas sobre dataset, presupuesto o variantes. Solo cambiaría si no existiera el problema de formato o si la información cambiara seguido, y la evidencia indica lo contrario.

Salvedad: antes de entrenar probaría la salida estructurada de la API (`responseSchema`, vista en la U1.5), que ataca el mismo síntoma sin etiquetar datos ni entrenar. El método de cinco preguntas no la contempla. Si con ella la medición baja de 3 fallos en 20, PEFT no haría falta; si no, PEFT sigue siendo la técnica indicada.

## 4. Que necesitarias para ejecutarla

No uso RAG, así que no necesito corpus para indexar.

Tengo 15 ejemplos etiquetados y validados sin problemas, 5 por categoría (pregunta, queja, sugerencia). En urgencia hay 7 baja, 5 media y solo 3 alta, la más débil.

Para llegar al umbral de 200 del curso me faltan 185 ejemplos: a 5 minutos por ejemplo son unas 15,4 horas de etiquetado (185 × 5 / 60). Como primer paso, con un adapter pequeño (ADAPTER_SIZE_FOUR), me propongo llegar a 30 por categoría (90 en total): faltan 75 ejemplos, unas 6,25 horas, reforzando sobre todo los de urgencia alta.

No envié el trabajo de tuning real: depende de que la cuenta tenga el tuning habilitado y puede generar costo, por eso la guía lo deja como paso opcional.
