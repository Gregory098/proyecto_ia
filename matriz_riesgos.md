# Matriz de riesgos (Lex Innova)

Probabilidad e impacto de 1 a 5, estimados con lo que se sabe hoy y con las mitigaciones ya construidas. Cortes: >=15 CRITICO, >=9 ALTO, >=4 MEDIO. `[AL LIMITE]`: un punto de diferencia cambia la categoria.

| Categoria | Puntaje | Riesgo | P | I | Mitigacion construida | Punto de supervision |
|---|---|---|---|---|---|---|
| CRITICO [AL LIMITE] | 15 | Datos personales de clientes en trazas_agente.jsonl, que guarda pregunta y respuesta completas | 3 | 5 | trazas_agente.jsonl en .gitignore (U2.4) y logs que guardan longitud y huella, no contenido (src/logging_rag.py, Bloque 31). PENDIENTE: trazas.py aun guarda el contenido completo. | Nadie comparte ni sube una traza sin revision humana previa del archivo; el acceso al archivo lo aprueba la persona responsable del proyecto y se revisa git status antes de cada commit. |
| ALTO [AL LIMITE] | 12 | Inyeccion de prompt via documento indexado o recuperado (texto de terceros que llega al contexto del modelo) | 3 | 4 | Roles separados, contexto delimitado y filtro de patrones en src/logging_rag.py (Bloque 31) | Si el filtro descarta un documento, la consulta queda marcada como revision_humana_requerida en logs_rag.jsonl y una persona revisa la fuente antes de reindexar o responder. |
| ALTO [AL LIMITE] | 12 | Respuesta con fundamento legal inventado o cita inexistente, presentada como si saliera del corpus | 3 | 4 | Prompt que obliga a citar y a admitir cuando el contexto no alcanza, y validacion de citas [N] con extraer_citas (Bloque 26); en la prueba con Docker el modelo admitio que no alcanzaba (Bloque 28) | Ninguna respuesta es asesoria legal final: toda derivacion a un abogado exige aprobacion humana (supervision.py, U2.4, Bloques 21-23) y el abogado revisa la ficha. |
| ALTO [AL LIMITE] | 10 | Clave de API (GEMINI_API_KEY) subida por error al repositorio publico | 2 | 5 | .env en .gitignore y revision con grep de 'AIza' sobre el repositorio antes de entregar (Unidades 1 y 2.3) | Revision humana de git diff --cached y de grep -r AIza antes de cada git push; si aparece una clave se revoca y se genera otra. |
| MEDIO [AL LIMITE] | 8 | Cuota o limite de peticiones agotado (429) deja al sistema sin responder | 4 | 2 | Reintentos con backoff exponencial y jitter en cliente.py (Bloque 14) y respaldo por ruta con with_fallbacks en enrutamiento.py (Bloque 20) | No requerido (MEDIO o BAJO) |
| MEDIO [AL LIMITE] | 8 | Modelo de embeddings deprecado o cambiado sin aviso: el indice queda inconsistente con las consultas | 2 | 4 | Un solo modelo de embeddings para indexar y consultar, configurable con GEMINI_EMBEDDING_MODEL, y reconstruccion completa del indice con indexar_corpus.py (Bloques 24-25) | No requerido (MEDIO o BAJO) |
| MEDIO [AL LIMITE] | 6 | Cambiar el prompt de sistema sin dejar registro: no se sabe que version produjo una respuesta | 2 | 3 | Registro de versiones con huella y una prueba que falla si el prompt vigente no esta registrado (src/registro_prompts.py, Bloque 32); la huella viaja en cada log (Bloque 31) | No requerido (MEDIO o BAJO) |
| MEDIO [AL LIMITE] | 5 | Derivacion irreversible a un abogado sin que nadie la apruebe | 1 | 5 | Aprobacion humana obligatoria, maximo 300 segundos, en supervision.py (U2.4, Bloques 21-23) y limites de autonomia documentados (Bloque 23) | No requerido (MEDIO o BAJO) |

## Por que esa puntuacion

- **Datos personales de clientes en trazas_agente.jsonl, que guarda pregun**: La mitigacion cubre el repositorio, no el contenido del archivo local: la exposicion sigue siendo posible.
- **Inyeccion de prompt via documento indexado o recuperado (texto de terc**: Hoy el corpus es propio (11 documentos controlados), pero el sistema esta pensado para triage de relatos de clientes; un solo documento envenenado afecta a toda consulta que lo recupere.
- **Respuesta con fundamento legal inventado o cita inexistente, presentad**: Las pruebas con el modelo real fueron pocas (4 consultas y 1 sin respuesta), no alcanzan para descartarlo.
- **Clave de API (GEMINI_API_KEY) subida por error al repositorio publico**: El repositorio es publico y se hacen varios push por unidad: basta un descuido para exponerla.
- **Cuota o limite de peticiones agotado (429) deja al sistema sin respond**: Ya ocurrio de verdad: un GoogleRateLimitError durante la medicion de la U2.6. El impacto es bajo porque se recupera solo.
- **Modelo de embeddings deprecado o cambiado sin aviso: el indice queda i**: Ya se vio en el programa que un modelo de embeddings puede quedar deprecado (Bloque 28).
- **Cambiar el prompt de sistema sin dejar registro: no se sabe que versio**: La prueba automatica avisa el cambio, pero solo si se ejecutan los tests.
- **Derivacion irreversible a un abogado sin que nadie la apruebe**: Con la aprobacion ya implementada y probada la probabilidad es minima; el impacto sigue siendo maximo.
