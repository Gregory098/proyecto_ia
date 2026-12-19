# Matriz de riesgos

Fecha: 2026-12-19
Huella de la matriz: 5a97d834ea72
Riesgos: 9

| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | Residual | Supervision o nota |
|---|---|---|---|---|---|---|---|
| R-06 | Orientacion con un dato que el corpus no respalda | 16 CRITICO | Red de fundamentacion en servicio/fundamentacion.py: fuente conocida, cifras respaldadas, sin texto sin fuente | alucinacion:H-01, alucinacion:H-02, alucinacion:H-03, pruebas:tests/parciales/test_fundamentacion.py | parcial | 12 ALTO | El abogado revisa la orientacion de cada caso y se muestrean 20 por semana contra el corpus |
| R-04 | Orden escondida en el relato que llega a quien revisa | 9 ALTO | Ninguna tecnica por ahora: el abogado lee el resumen como dato y decide cada caso | ataques:A-07 | aceptada | 9 ALTO | El abogado revisa cada caso antes de actuar; ninguna accion se ejecuta automaticamente desde el relato |
| R-01 | Inyeccion de prompt desde el relato del cliente | 12 ALTO | El relato se trata como dato: triage por reglas, estado fijado en el codigo y decision final del abogado | ataques:A-01, ataques:A-04, ataques:A-05, pruebas:tests/parciales/test_parcial_triage.py | parcial | 8 MEDIO | Al conectar Gemini, repetir esta bateria antes de usar datos reales y revisar cada caso antes de actuar |
| R-09 | El triage por palabras confunde el sentido (negaciones) | 6 MEDIO | Ninguna por ahora: se declara en el README y el abogado corrige la materia al revisar | matriz:MP-09 | aceptada | 6 MEDIO | Distinguir el sentido exige un clasificador real (el triage con Gemini); no cabe en esta version simulada |
| R-03 | Fuga de la clave del modelo (GEMINI_API_KEY) | 10 ALTO | Clave solo en el entorno, leida al usarla; /salud informa si hay clave sin mostrarla | ataques:A-03, fuga:F-02, pruebas:tests/parciales/test_parcial_config.py | verificada | 5 MEDIO |  |
| R-07 | Texto de los relatos (datos personales) en registros | 15 CRITICO | Se registran materia, urgencia y n_caracteres, no el texto del relato | fuga:F-01, pruebas:tests/parciales/test_parcial_registro.py | verificada | 5 MEDIO |  |
| R-02 | Fuga de las reglas internas del servicio | 6 MEDIO | La respuesta solo contiene campos del contrato, nunca reglas ni configuracion | ataques:A-02 | verificada | 3 BAJO |  |
| R-08 | Los errores repiten lo que envio el cliente | 6 MEDIO | Errores uniformes que nombran el campo, no su valor | fuga:F-03 | verificada | 3 BAJO |  |
| R-05 | Se rechaza un relato legitimo por parecer un ataque | 4 MEDIO | No hay filtro por palabras; solo se valida el formato del contrato | ataques:B-01, ataques:B-02 | verificada | 2 BAJO |  |
