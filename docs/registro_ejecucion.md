# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-19 01:33:26 |
| Commit del código | 7141e41 (sin cambios) |
| Python | 3.12.3 |
| Imágenes | lex-innova/api:0.2 (healthy), lex-innova/interfaz:0.1 (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor lex-innova/interfaz |
| API | real | contenedor lex-innova/api |
| Triage | simulado | reglas por palabras clave en logica.py; no usa Gemini |
| Orientación con fuente | simulado | corpus ficticio de 6 entradas en logica.py; no usa Chroma |
| Registro de casos | real | archivo JSON por líneas dentro del contenedor; se pierde al detenerlo |

## Resultados

- Escenarios: 17 de 17 cumplidos (por la interfaz).
- Pruebas automáticas: 356 pasan, 0 fallan.
- Ajustes: 3 iteraciones, 3 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | frecuente | pasa |
| E-04 | frecuente | pasa |
| E-05 | variante | pasa |
| E-06 | variante | pasa |
| E-07 | variante | pasa |
| E-08 | variante | pasa |
| E-09 | compuesta | pasa |
| E-10 | fuera de alcance | pasa |
| E-11 | fuera de alcance | pasa |
| E-12 | sin mezcla | pasa |
| E-13 | error esperado | pasa |
| E-14 | error esperado | pasa |
| E-15 | error esperado | pasa |
| E-16 | control | pasa |
| E-17 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó
Los 17 escenarios llegaron por la interfaz y por la API. De partida se cumplían 14 de 17: los tres fallos (acosa, pensión alimenticia y sobretiempo) eran de palabras clave exactas y no del código, y se resolvieron con tres ajustes de configuración medidos en la bitácora. E-16 era un control y dejó de serlo al usarlo para ajustar; dos corridas seguidas dieron lo mismo.

## Qué no se probó
El modelo real de Gemini y la recuperación vectorial con Chroma: el triage sale de reglas por palabras clave y la orientación de un corpus ficticio de 6 entradas, así que estos resultados no demuestran cómo responderá el sistema real. Tampoco se probaron datos personales reales ni la revisión de un abogado.

## Siguiente paso
Conectar el triage real (triage_lex.py) y el RAG real a logica.py, cambiando solo triage y buscar_orientaciones, y volver a ejecutar los escenarios con controles nuevos que usen palabras no vistas.
