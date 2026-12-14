# Lex Innova: visión de producto y hoja de ruta

## Visión (largo plazo)

Lex Innova es la plataforma que conecta a personas y empresas con un problema jurídico o administrativo con el abogado adecuado. Una capa de inteligencia artificial entiende lo que necesita el cliente y prepara el trabajo (clasificación del caso, orientación general con fuente, informes preescritos). Un abogado toma el caso, aplica su criterio, lo aprueba y realiza la entrega: una asesoría puntual o la representación ante tribunales, mediación u otras instancias. Asistentes humanos y agentes de IA pueden apoyar al abogado más adelante.

## Principio rector

**La IA prepara; el abogado decide.** Ninguna respuesta se presenta al cliente como asesoría definitiva sin revisión de un abogado. Es el mismo principio de las firmas "agénticas" como Flip Legal, donde los agentes preparan los documentos y los abogados ponen el criterio y aprueban cada uno antes de que llegue al cliente. Harvey enfatiza lo mismo desde el lado de la plataforma: respuestas con fuentes citables, trabajo listo para revisión, vista previa y aprobación del plan, y trazabilidad.

## Misión de corto plazo (MVP del Gate 3)

Un cliente envía el relato de su caso; el sistema devuelve en segundos una ordenación estructurada (materia, urgencia, resumen), una orientación general con fuente citada y la advertencia de que debe confirmarla un abogado. El caso queda registrado como pendiente de revisión.

## Flujo objetivo

```
Cliente (persona / empresa)
   -> Ingreso del relato (FastAPI)
   -> Triage: materia, urgencia, resumen            [MVP]
   -> Orientación general con fuente citada (RAG)   [MVP]
   -> Caso registrado: pendiente_revision_abogado   [MVP]
   -> Informe preescrito para el abogado            [Fase 1]
   -> Revisión y aprobación del abogado (LangGraph) [Fase 1]
   -> Asignación a un abogado que toma el caso      [Fase 2]
   -> Entrega: asesoría o representación            [Fase 3]
```

## Hoja de ruta

| Fase | Qué se construye | Qué componente ya existe |
|---|---|---|
| 0 (Gate 3) | Servicio FastAPI en contenedor, triage, orientación con fuente, estado pendiente y registro | `triage_lex.py`, RAG (`indexar_corpus.py`, `servicio_rag.py`), logging con trace_id |
| 1 | Informe preescrito y aprobación del abogado | `cadena_tres_pasos.py`, `grafo_supervision.py`, `supervision.py` |
| 2 | Interfaz web, panel de casos, asignación a abogados | enrutamiento y herramientas del agente (`enrutamiento.py`, `agente_con_herramientas.py`) |
| 3 | Asistentes humanos y agentes de apoyo; cobro y comisión | por diseñar |
| 4 | Representación (trabajo, mediación, tribunales) | por diseñar, depende de los abogados |

## Modelo de ingresos (tentativo, sin cifras todavía)

- El abogado fija sus honorarios por asesoría o por representación.
- La plataforma cobra una comisión sobre esos honorarios. El porcentaje y los costos de plataforma (modelo de IA, infraestructura) se calculan cuando existan tarifas reales.
- Fuera del MVP: pagos, facturación y contratos con abogados.

## Riesgos y cuidados

- **No es asesoría jurídica definitiva.** Toda orientación se marca como provisoria y se confirma con un abogado.
- **Datos personales.** El MVP usa solo casos ficticios. La Ley 21.719 de protección de datos personales tenía vigencia prevista para el 1 de diciembre de 2026, pero una nota de Garrigues de noviembre de 2026 informa que la Ley 21.855 la aplazó al 15 de octubre de 2027. Hay que verificarlo antes de operar con datos reales.
- **Ejercicio de la profesión.** Antes de cobrar, validar con un abogado (por ejemplo, tu contacto) cómo estructurar el servicio para cumplir las normas del ejercicio profesional y de publicidad de servicios jurídicos en Chile.
- **Calidad de la orientación.** El corpus de orientaciones del MVP es ficticio y general; debe ser reemplazado por contenido revisado por abogados.

## Preguntas abiertas

1. ¿Qué materias se atienden primero (laboral y ley Karin tienen más ejemplos en el repo)?
2. ¿Quién valida el corpus de orientaciones: el abogado colaborador?
3. ¿La comisión será porcentual, fija por caso o mixta?

## Entradas que el MVP no cubre (observación de un abogado)

Los clientes reales envían relatos largos, desordenados, con faltas de ortografía, y a veces en fotos o audios. El MVP del Gate 3 recibe solo texto. Leer fotos (OCR) y transcribir audios queda para la Fase 2, junto con la interfaz web.

## Medir el valor real (observación de un abogado)

Una automatización que no cambia nada no justifica la plataforma. La mejora debe medirse: tiempo de primera respuesta al cliente y horas del abogado por caso, antes y después. Con casos reales se podrá comprobar si el tiempo baja de días a horas. El MVP solo mide la latencia del servicio (RNF-01).
