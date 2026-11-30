# Límites de la métrica de evaluación

## Qué mide

Coincidencia de palabras entre una respuesta generada por el cliente (`consultar_modelo`) y una referencia escrita a mano, después de normalizar ambos textos (minúsculas, sin puntuación) y contando repeticiones. Entrega precisión (de lo que dijo el modelo, cuánto está en la referencia), cobertura (de lo que debía decir, cuánto dijo) y F1 (el equilibrio entre ambas), en una escala de 0 a 1.
Mide parecido de redacción. No mide si la respuesta es correcta.

## Modos de falla conocidos

### Observados en mi revisión (2026-11-29)

- **Respuestas correctas pero más largas que la referencia puntúan bajo.** La precisión cae porque el modelo agrega palabras que no están en la referencia, aunque sean correctas. Ejemplos: "¿Para qué sirve el archivo .gitignore?" (F1 = 0.43), "¿Un diccionario de Python permite claves duplicadas?" (F1 = 0.45), "¿Qué hace la función len en Python?" (F1 = 0.48) y "¿Qué es Python?" (F1 = 0.50). Las cuatro respuestas fueron correctas y completas en la revisión manual. Esto ocurrió aun pidiéndole al modelo "una sola oración breve".
- **Traducciones y paráfrasis correctas puntúan muy bajo.** "¿Qué significa HTTP?" tuvo F1 = 0.16. Referencia: "Hypertext Transfer Protocol"; respuesta: "Protocolo de Transferencia de Hipertexto…". Es la misma información en otro idioma, y solo coincidieron 2 de 20 palabras.
- **Cifras escritas como dígito o como palabra no coinciden.** En "¿Cuántos bits tiene un byte?" la referencia decía "8" y el modelo respondió "ocho" (F1 = 0.80 en `resultados_metricas.json`; el pipeline de limpieza no arregla esto). Es el mismo dato con dos escrituras. Este caso no estuvo en la muestra revisada a mano; lo vi en la ejecución de `ejemplo_antes_despues.py` y en los resultados guardados.
- **El orden de las palabras no cuenta.** "¿Cuál es el planeta más grande del sistema solar?" dio F1 = 1.00 con la frase reordenada (referencia: "Júpiter es el planeta más grande del sistema solar"; respuesta: "El planeta más grande del sistema solar es Júpiter"). Aquí fue inofensivo, pero la misma ceguera podría ocultar una frase con los sujetos intercambiados.

### Demostrados en pruebas, no observados en mi muestra

Estos tres límites no aparecieron en mis 20 respuestas, pero están reproducidos en `tests/test_metricas.py` (`test_limite_*`):

- Un dato equivocado puntúa alto si el resto de la frase coincide ("fue creado en 1991" frente a "…en 1989": F1 = 0.80).
- Una negación ausente casi no baja el puntaje, aunque invierta el sentido ("Python no es un lenguaje compilado" frente a "Python es un lenguaje compilado": F1 = 0.91).
- Omitir el dato más importante puntúa alto si lo demás coincide (sin "3 goles a 1": F1 = 0.78).

Mi muestra no contiene ningún falso positivo real. Eso no prueba que no existan: solo que en estas 20 consultas, con estas referencias, no aparecieron.

## Muestra revisada

10 de 20 respuestas, revisadas a mano el 2026-11-29: las 5 con F1 más bajo (0.16 a 0.50) y las 5 con F1 más alto (todas 1.00). Cada caso se calificó con la rúbrica de tres preguntas (corrección factual, completitud, contradicción). Resultado: las 10 respuestas fueron correctas, completas y sin contradicción. Las 20 consultas y sus referencias están en `src/casos_evaluacion.py` y el detalle de la revisión en `revision_manual.json`. Modelo usado: gemini-3.5-flash-lite, con la instrucción "responde en una sola oración breve y directa, en español".

Resumen sobre las 20 respuestas: precisión promedio 0.614, cobertura promedio 0.848, F1 promedio 0.683. La cobertura es bastante más alta que la precisión, lo que indica que el modelo tiende a responder más de lo que dice la referencia.

## Recomendación de uso

Un F1 bajo no significa una respuesta incorrecta: en mi muestra, respuestas correctas puntuaron entre 0.16 y 1.00. Usar F1 solo para comparar en volumen entre versiones del cliente o del prompt, nunca como veredicto de si una respuesta es buena. Leer a mano cualquier respuesta con cifras, fechas, nombres propios o negaciones, y cualquier caso con F1 bajo antes de concluir que el modelo falló. Si se necesita medir corrección y no parecido, la referencia debe escribirse con el mismo formato que se espera del modelo (por ejemplo, cifras siempre en dígitos).
