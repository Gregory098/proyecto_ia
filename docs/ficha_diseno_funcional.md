# Ficha de Diseño Funcional

## 1. Problema de negocio

Las personas y las empresas que enfrentan un problema jurídico o administrativo (un despido, un caso de acoso laboral, una deuda, un trámite de familia o tributario) no saben qué tipo de caso tienen ni a qué abogado acudir. Cuando contactan a uno, este debe leer relatos largos y desordenados, a veces fotografiados, y ordenarlos a mano antes de decidir si toma el caso. Según un abogado consultado, la primera respuesta al cliente tarda hoy dos días o más, y se estima que ordenar cada caso consume cerca de 30 minutos de su tiempo (estimación), es decir, unas 5 horas al mes con 10 consultas y unas 25 horas con 50 consultas, el volumen esperado para el segundo mes. Se espera que cada persona reciba en menos de un minuto una primera ordenación de su caso, con una orientación general que cite su fuente, lista para que un abogado la revise antes de confirmarla.

## 2. Requerimientos y alcance (MVP)

### Requerimientos funcionales

- RF-01: El cliente envía el relato de su caso y su tipo (persona o empresa) a un endpoint y recibe en JSON la materia, la urgencia y un resumen de los hechos.
- RF-02: La respuesta incluye una orientación general con al menos una fuente citada y una advertencia de que debe confirmarla un abogado.
- RF-03: Cada caso recibido queda en estado "pendiente_revision_abogado" y guardado en un registro, y ninguna respuesta se presenta como definitiva.
- RF-04: Para cada caso se genera un informe preescrito para el abogado con los hechos, la materia probable y los datos que faltan preguntar.
- RF-05: Un abogado aprueba o rechaza el caso antes de que se confirme la derivación al cliente.
- RF-06: Una interfaz web permite al cliente ingresar su caso y al equipo ver los casos pendientes.
- RF-07: La plataforma cobra la asesoría o la representación y calcula su comisión.
- RF-08: El caso se asigna a un abogado real, que lo toma y lo entrega al cliente o lo representa ante tribunales.

### Requerimientos no funcionales

- RNF-01: El endpoint de casos responde en menos de 8 segundos en al menos 9 de cada 10 casos de prueba.
- RNF-02: En los registros de los 10 casos de prueba, todas las líneas incluyen un trace_id y ninguna contiene el texto completo del relato, solo longitudes y conteos.
- RNF-03: El servicio levanta desde cero en un contenedor, siguiendo el README, en menos de 10 minutos.
- RNF-04: La advertencia de orientación provisoria aparece en el 100 % de las respuestas de los 10 casos de prueba.

### Alcance

Imprescindible: RF-01, RF-02, RF-03

Deseable: RF-04, RF-05

Fuera de alcance: RF-06 (el programa no incluye una unidad de interfaz web; el servicio expone la documentación automática de FastAPI), RF-07 (las tarifas dependen de lo que cobre cada abogado y requieren un sistema de pagos), RF-08 (requiere abogados y casos reales; es la visión de largo plazo)

## 3. Arquitectura de la solución

Diagrama: docs/diagrama_arquitectura.png

- Modelo: Gemini mediante API, con la clave en el archivo .env.
- Vector store: Chroma persistido en la carpeta vectorstore/, con un corpus de orientaciones generales ficticias, sin datos de clientes.
- Orquestación: LangChain coordina el triage del caso, la recuperación de orientaciones con citas y el informe para el abogado; la aprobación del abogado usa LangGraph.
- Exposición: servicio FastAPI con un endpoint para recibir casos.
- Empaquetado: imagen Docker con el índice montado como volumen.

## 4. Criterios de aceptación

[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos

[PENDIENTE: se completa en el Bloque 34]
