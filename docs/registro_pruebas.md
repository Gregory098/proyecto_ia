# Registro de pruebas de la API
Fecha: 2026-12-15
Servicio probado: http://127.0.0.1:8000 (cliente: httpx2)
Resultado: 15 de 17 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | CA-01: caso laboral con triage | POST /casos {"relato": "Me despidieron sin carta de ... | 200 | 200 | PASA |
| V-02 | caso de acoso laboral con urgencia alta | POST /casos {"relato": "Mi jefe me hostiga todos los... | 200 | 200 | PASA |
| V-03 | CA-10: tema fuera del corpus, sin fuentes | POST /casos {"relato": "Mi vecino levanto un muro me... | 200 | 200 | PASA |
| V-04 | CA-04: texto no juridico, materia otra | POST /casos {"relato": "¿Qué clima habrá mañana?", "... | 200 | 200 | PASA |
| V-05 | CA-05: caso registrado y pendiente de abogado | GET /casos/CASO-0001 | 200 | 200 | PASA |
| V-06 | comprobacion de salud | GET /salud | 200 | 200 | PASA |
| I-01 | falta el campo relato | POST /casos {"tipo_cliente": "persona"} | 422 | 422 | PASA |
| I-02 | CA-02: relato vacio | POST /casos {"relato": "", "tipo_cliente": "persona"... | 422 | 422 | FALLA |
| I-03 | relato solo con espacios | POST /casos {"relato": "          ", "tipo_cliente":... | 422 | 422 | FALLA |
| I-04 | relato de 5001 caracteres | POST /casos {"relato": "aaaaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | tipo de cliente que no existe | POST /casos {"relato": "Me despidieron sin carta de ... | 422 | 422 | PASA |
| I-06 | relato con tipo incorrecto | POST /casos {"relato": 123, "tipo_cliente": "persona... | 422 | 422 | PASA |
| I-07 | cuerpo que no es JSON valido | POST /casos {"relato":  | 422 | 422 | PASA |
| I-08 | identificador de caso mal formado | GET /casos/ABC | 422 | 422 | PASA |
| I-09 | caso que no existe | GET /casos/CASO-9999 | 404 | 404 | PASA |
| I-10 | metodo no permitido (GET a una ruta de POST) | GET /casos | 405 | 405 | PASA |
| I-11 | ruta que no existe | GET /ruta-inexistente | 404 | 404 | PASA |
