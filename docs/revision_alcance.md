# Revisión del alcance

Revisor: Gregory Beltran Tapia (autorrevisión, con apoyo de un abogado y un programador)
Fecha: 2026-12-14

- Hallazgo 1 (sección 1): la estimación de 30 minutos por caso era corta; un abogado indica más de 3 horas si el relato viene desordenado, y que la primera respuesta puede tardar una semana.
  Decisión: aceptado. Cambio: la sección 1 usa ahora un rango de 30 minutos a más de 3 horas.

- Hallazgo 2 (sección 3): la arquitectura nombraba LangGraph para la aprobación del abogado, pero RF-05 es deseable y no tiene criterio.
  Decisión: aceptado. Cambio: la sección 3 aclara que LangGraph queda para RF-05 y el MVP solo registra el estado pendiente.

- Hallazgo 3 (criterios): faltaban casos negativos si el corpus no cubre el relato o si Gemini falla.
  Decisión: aceptado. Cambio: se agregan CA-10 y CA-11 y se asocian a H3 y H4.

- Hallazgo 4 (RNF-01): varias llamadas seguidas a Gemini podrían superar los 8 segundos.
  Decisión: aceptado. Cambio: la sección 3 limita a 2 llamadas por caso; CA-06 lo mide.

- Hallazgo 5 (plan, H3): 2 horas pueden quedar justas por el corpus.
  Decisión: rechazado. Motivo: se acota el corpus a unas 6 orientaciones breves y el margen de 4 horas lo absorbe.

- Hallazgo 6 (CA-04): verificar que el texto no jurídico no fuerce una materia.
  Decisión: rechazado. Motivo: CA-04 ya lo cubre y se comprobará con una prueba automática en la unidad 3.2.

- Hallazgo 7 (alcance): los clientes reales envían fotos y audios.
  Decisión: aplazado. Motivo: el MVP recibe solo texto; queda en la Fase 2 de vision_producto.md.

- Hallazgo 8 (valor): sin mejora medible, sería solo automatización.
  Decisión: aplazado. Motivo: medir exige casos reales; queda documentado en vision_producto.md.
