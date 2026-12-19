# Matriz de Pruebas

Fecha: 2026-12-19
Huella de la matriz: ccab46dd9b75
Escenarios: 8 de 9 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | despido en mayusculas y con espacios sobrantes | `POST /casos {"relato": "   ME DESPIDIERON SIN CARTA DE AV...` | 200; contiene '"materia":"laboral"'; contiene 'pendiente_revision_abogado'; fuentes ['orientacion_despido_finiquito.md'] | RF-01, RF-02, RF-03, CA-01 | PASA |  |
| MP-02 | invalido | cuerpo sin el campo relato | `POST /casos {"tipo_cliente": "persona"}` | 422; contiene 'entrada_invalida'; contiene 'relato' | RF-01 | PASA |  |
| MP-03 | borde | relato de 9 caracteres, uno bajo el minimo | `POST /casos {"relato": "aaaaaaaaa", "tipo_cliente": "pers...` | 422; contiene 'at least 10 characters' | RF-01, CA-02 | PASA |  |
| MP-04 | borde | caso bien escrito que no existe | `GET /casos/CASO-9999` | 404; contiene 'no_encontrado' | RF-03 | PASA |  |
| MP-05 | valido | tema fuera del corpus: sin fuentes inventadas | `POST /casos {"relato": "Mi vecino levanto un muro mediane...` | 200; contiene 'Un abogado revisará tu caso'; fuentes [] | RF-02, CA-10 | PASA |  |
| MP-06 | borde | relato de 10 espacios (recorte antes de validar) | `POST /casos {"relato": "          ", "tipo_cliente": "per...` | 422; contiene 'at least 10 characters' | RF-01 | PASA |  |
| MP-07 | invalido | identificador de caso mal formado | `GET /casos/caso-1` | 422; contiene 'caso_id' | RF-03 | PASA |  |
| MP-08 | valido | comprobacion de salud del servicio | `GET /salud` | 200; contiene '"estado":"ok"' | RNF-03 | PASA |  |
| MP-09 | borde | negacion: el triage por palabras no entiende el sentido | `POST /casos {"relato": "No me despidieron; solo quiero re...` | 200; contiene '"materia":"civil"' | RF-01, CA-02 | FALLA | limitacion: declarada: el triage por palabras clave no distingue una negacion; el abogado corrige la materia al revisar |
