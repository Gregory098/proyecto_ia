# Límites de autonomía: agente de orientación jurídica preliminar (Lex Innova)

Agente construido en `src/agente_con_herramientas.py` (LangChain, `create_tool_calling_agent` + `AgentExecutor`,
memoria por `session_id`). Este documento describe lo que el código HACE hoy, no lo que se planea hacer.

## Herramientas y nivel de riesgo
- `buscar_procedimiento`: **bajo** (solo lee un diccionario de orientación general; no modifica nada).
- `calcular_indemnizacion_anios_servicio`: **bajo** (solo calcula con argumentos validados por Pydantic; no ejecuta ninguna acción externa).
- `derivar_a_abogado`: **alto** (envía un caso a una persona de la firma: acción con efecto real que no se deshace y compromete tiempo de un abogado). En esta versión la acción final está simulada y solo devuelve un texto; el control de aprobación sí está implementado.

No hay herramientas de riesgo medio. Se decidió no clasificar todo como "alto" para que la aprobación humana siga siendo significativa.

## Herramientas que requieren aprobación humana
- `derivar_a_abogado`: por ser irreversible. Implementación: llama a `esperar_aprobacion(...)` (Enter `s` para aprobar) con límite de 300 s.
  Cualquier respuesta distinta de `s`, o no responder a tiempo, equivale a **no aprobado** (opción segura). Cada decisión, aprobada o no,
  queda en `registro_aprobaciones` (herramienta, argumentos, resultado y hora).
- Las dos herramientas de riesgo bajo **no** piden aprobación: se revisan después con la traza.

## Revisión de trazas
- Qué se guarda: cada interacción se registra en `trazas_agente.jsonl` (una línea JSON: `session_id`, pregunta, herramientas usadas con argumentos y observación, respuesta final) mediante `registrar_traza`, invocada desde `consultar_agente`.
- Frecuencia: una muestra pequeña (5 trazas) por semana, y **todas** las trazas donde aparezca `derivar_a_abogado`.
- Qué se busca:
  1. La misma herramienta dos veces seguidas (la marca `marcar_repeticiones_sospechosas`; es candidata a revisar, no una conclusión).
  2. `derivar_a_abogado` en la traza sin su registro correspondiente en `registro_aprobaciones`.
  3. Respuestas finales con datos (plazos, montos) que ninguna observación de herramienta respalda: posible dato inventado.
- Privacidad: `trazas_agente.jsonl` puede contener datos de clientes; está en `.gitignore` y no se sube al repositorio.

## Qué hacer ante un comportamiento inesperado
1. Contener: quitar la herramienta implicada de la lista `HERRAMIENTAS` en `agente_con_herramientas.py` (si es `derivar_a_abogado`, es lo primero) y reiniciar el servicio.
2. Reconstruir: buscar la sesión en `trazas_agente.jsonl` por `session_id` y leer qué herramienta eligió el agente, con qué argumentos y qué observación recibió.
3. Diagnosticar: si eligió mal la herramienta, reescribir su docstring (cuándo usarla, no cómo está hecha); si inventó un dato, reforzar la instrucción "no inventes datos" en `PROMPT_SISTEMA`; si entró en bucle, revisar que `max_iterations=6` esté activo.
4. Probar: agregar en `tests/test_agente.py` una prueba que reproduzca el caso antes de volver a activar la herramienta.
5. Registrar: anotar el incidente y la corrección en el historial de commits.

## Límites conocidos de esta versión (honestidad)
- La memoria vive en el proceso (`InMemoryChatMessageHistory`): se pierde al reiniciar y crece en cada turno, lo que aumenta costo y latencia en conversaciones largas.
- `RunnableWithMessageHistory` está marcado como obsoleto por LangChain (el curso lo usa por simplicidad).
- Los textos de `buscar_procedimiento` y la fórmula de indemnización son simplificados y de ejemplo: **no son asesoría jurídica**.
- `registro_aprobaciones` vive en memoria del proceso (se pierde al cerrarlo). La traza `trazas_agente.jsonl` sí es persistente y muestra que se invocó `derivar_a_abogado`, pero no guarda si fue aprobada. Pendiente: persistir también las aprobaciones para poder cruzar ambos registros.
- La aprobación usa `select` sobre la entrada estándar: sirve en Linux/macOS, no en la consola de Windows.
- Las pruebas automáticas usan un modelo falso; el comportamiento con Gemini real se revisa con las trazas.

## Evidencia de ejecución real
Ejecutado el 2026-11-30 en Ubuntu 24.04 con `gemini-3.5-flash-lite` (valores reales de la consola, no inventados).

**Sesión `demo_cliente_1` (3 turnos, herramientas de riesgo bajo)**
1. "¿Qué plazo tengo para reclamar si me despidieron?" -> el agente invocó `buscar_procedimiento` (`tema: despido`).
2. "Trabajé 4 años con sueldo de 800000..." -> invocó `calcular_indemnizacion_anios_servicio` (`anios_servicio: 4`, `remuneracion_mensual: 800000`) y la observación fue $3,200,000.
3. "¿Y si fueran 6 años?" -> invocó la misma herramienta con `anios_servicio: 6` y el mismo sueldo (800000), que no se repitió en la pregunta: salió de la memoria. Observación: $4,800,000.

**Sesión `demo_derivacion` (herramienta de riesgo alto)**
- Pregunta: "Por favor deriva mi caso C5, es materia laboral." El agente invocó `derivar_a_abogado` (`numero_caso: C5`, `materia: laboral`).
- Se pidió aprobación por consola; se respondió `n`. La herramienta devolvió "Derivación no aprobada por el supervisor humano." y el agente informó el rechazo al usuario.
- `registro_aprobaciones` guardó: `aprobado: False`, momento `2026-11-30T22:39:14`.

**Pruebas manuales directas de `derivar_a_abogado`** (fuera del agente): respuesta `n` -> no aprobada; respuesta `s` -> derivada (`aprobado: True`); registradas ambas con su hora. El caso "sin respuesta a tiempo" no se probó a mano; está cubierto por una prueba automática (`test_esperar_aprobacion_sin_respuesta_a_tiempo_es_false`).

**Verificaciones de la actividad**
- `wc -l trazas_agente.jsonl` -> 4 (3 turnos de `demo_cliente_1` + 1 de `demo_derivacion`).
- `grep -c '"herramienta": "derivar_a_abogado"' trazas_agente.jsonl` -> 1.
- `grep -n "esperar_aprobacion(" src/supervision.py` -> línea 18 (definición) y línea 47 (usada dentro de `derivar_a_abogado`, la única herramienta de riesgo alto).

**Hallazgo de la revisión de trazas**
En la respuesta al turno 1 el agente agregó que el plazo "puede suspenderse" si se presenta un reclamo administrativo previo (por ejemplo ante la Inspección del Trabajo). Ese dato **no venía de ninguna observación de herramienta** (la herramienta solo informó el plazo de 60 días hábiles). Puede ser un dato correcto, y la revisión no lo juzga: el problema es que no tiene respaldo trazable. Acciones:
1. Si el dato es útil, incorporarlo a `PROCEDIMIENTOS` (en `buscar_procedimiento`) revisado por un abogado, para que llegue como observación.
2. Reforzar en `PROMPT_SISTEMA` que no debe agregar plazos ni efectos legales que ninguna herramienta haya devuelto.
3. Mantener la revisión semanal del patrón "respuesta con datos sin observación".
