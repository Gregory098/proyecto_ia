# Registro del ensayo funcional (Gate 2)

Fecha: 2026-12-02

## Encontrado
1. `registro_rag.py` guardaba el texto de la pregunta en `registros_latencia_costo.jsonl`, y `trazas.py` guardaba
   pregunta, argumentos, observaciones y respuesta completos en `trazas_agente.jsonl`. Un cliente que escriba su
   correo o su RUT en el relato lo dejaría en texto plano: incumple el criterio no compensable 3.
2. El test de la guía comprueba que la respuesta mencione el NOMBRE de la fuente, pero el prompt del proyecto cita
   con números (`[1]`), así que la respuesta sola no nombraba ningún archivo.
3. No existía un único punto de entrada que integrara índice, recuperación, filtro, generación, logs y errores.
4. La guía de ejemplo muestra un desacople de interfaz (`d.contenido` contra `d.page_content`). En este proyecto no
   apareció: el filtro de inyección se escribió desde el principio sobre el `Document` real de LangChain. Lo
   confirmó el ensayo, que corre el filtro contra documentos recuperados por Chroma de verdad.

## Corregido
1. `trazas.py` y `registro_rag.py` guardan ahora longitud y huella, nunca el texto. `src/sanear_registros.py`
   convirtió el archivo antiguo sin repetir las mediciones, y `src/auditar_logs.py` revisa todos los logs del repositorio.
2. `servicio_rag.py` agrega al final de cada respuesta un pie `Fuentes:` con el archivo de cada cita; si no hay ninguna
   cita válida lo dice y marca la consulta para revisión humana.
3. Se creó `src/servicio_rag.py` como punto de entrada único, con índice persistido e incremental y errores controlados.
4. Sin cambios: se mantuvo el filtro tal como estaba.

## Resultado tras la corrección
- Ensayo sin red (`python src/ensayo_gate2.py`): terminó con "Ensayo completo: todas las verificaciones pasaron" (9 pasos) y `test_gate2.py` dio 4 passed.
- Corrida real (`python src/servicio_rag.py`): `trace-dcd31250`, fuente `cliente.py`, salida 0. Con un correo en la pregunta (`trace-09b875b1`), el `grep` sobre `logs_rag.jsonl` no encontró nada. Antes, dos corridas fallaron con `GoogleAPIError` (error transitorio de la API, causa no determinada): el servicio devolvió un error controlado con salida 1 y sin Traceback; diez minutos después funcionó.
- Auditoría de logs (`python src/auditar_logs.py`): "Sin hallazgos: 2 archivo(s) de log revisados".
- Instalación limpia (entorno nuevo con `pip install -r requirements.txt`): 259 passed.
