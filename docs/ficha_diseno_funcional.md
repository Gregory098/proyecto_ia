# Ficha de Diseño Funcional

## 1. Problema de negocio

Las personas y las empresas que enfrentan un problema jurídico o administrativo (un despido, un caso de acoso laboral, una deuda, un trámite de familia o tributario) no saben qué tipo de caso tienen ni a qué abogado acudir. Cuando contactan a uno, este debe leer relatos largos y desordenados, a veces fotografiados, y ordenarlos a mano antes de decidir si toma el caso. Según un abogado consultado, la primera respuesta al cliente tarda hoy dos días o más, a veces una semana, y el cliente que no recibe una respuesta oportuna acude a otro abogado. Ordenar cada caso consume entre 30 minutos, si el relato viene limpio, y más de 3 horas, si viene desordenado, con fotos o con antecedentes faltantes (estimación de un abogado). Con 10 consultas el primer mes eso son entre 5 y 30 horas, y con 50 consultas el segundo mes, entre 25 y 150 horas. Se espera que cada persona reciba en menos de un minuto una primera ordenación de su caso, con una orientación general que cite su fuente, lista para que un abogado la revise antes de confirmarla.

## 2. Requerimientos y alcance (MVP)

### Requerimientos funcionales

- RF-01: El cliente envía el relato de su caso y su tipo (persona o empresa) a un endpoint y recibe en JSON la materia, la urgencia y un resumen de los hechos. El relato debe tener entre 10 y 5000 caracteres.
- RF-02: La respuesta incluye una orientación general con al menos una fuente citada y una advertencia de que debe confirmarla un abogado. Solo se citan fuentes recuperadas del corpus; si no hay una orientación pertinente, la lista de fuentes va vacía y la advertencia se mantiene.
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
- Vector store: Chroma persistido en la carpeta vectorstore/, con un corpus de unas 6 orientaciones generales breves y ficticias, sin datos de clientes.
- Orquestación: LangChain coordina el triage del caso y la recuperación de orientaciones con citas, con un máximo de dos llamadas a Gemini por caso; LangGraph queda previsto para la aprobación del abogado (RF-05, deseable), y en el MVP solo se registra el estado pendiente_revision_abogado.
- Exposición: servicio FastAPI con un endpoint para recibir casos.
- Empaquetado: imagen Docker con el índice montado como volumen.

## 4. Criterios de aceptación

Los 10 casos de prueba son relatos ficticios de materias distintas (laboral, ley_karin, familia, civil, tributario), sin datos personales reales.

- CA-01 (RF-01): Al enviar el relato "Me despidieron sin carta de aviso y no me pagaron el finiquito" con tipo de cliente "persona" al endpoint de casos, la respuesta tiene código 200 y es un JSON con los campos "materia", "urgencia" y "resumen", donde "materia" es "laboral".
- CA-02 (RF-01): Al enviar un relato vacío, el servicio responde con código 422 y no llama a Gemini.
- CA-03 (RF-02): Para el relato de CA-01, la respuesta incluye una orientación con al menos una fuente en "fuentes" y un campo "advertencia" que indica que debe confirmarla un abogado.
- CA-04 (RF-02): Ante el texto "¿Qué clima habrá mañana?", que no es un caso jurídico, la materia es "otra", la urgencia es "baja" y "fuentes" va vacía.
- CA-05 (RF-03): Para cada caso recibido, la respuesta incluye "estado" con el valor "pendiente_revision_abogado" y el caso queda guardado en el registro de casos.
- CA-06 (RNF-01): En los 10 casos de prueba, al menos 9 responden en menos de 8 segundos.
- CA-07 (RNF-02): Tras ejecutar los 10 casos de prueba, todas las líneas del registro tienen un trace_id y ninguna contiene el texto completo de un relato.
- CA-08 (RNF-03): Siguiendo solo el README en un equipo limpio, el servicio responde a CA-01 a los 10 minutos o antes desde el inicio.
- CA-09 (RNF-04): En los 10 casos de prueba, el campo "advertencia" está presente en las 10 respuestas.
- CA-10 (RF-02): Ante un relato jurídico que el corpus no cubre, como un conflicto por un muro medianero, la respuesta tiene código 200, "fuentes" va vacía, "advertencia" está presente y no se cita ninguna fuente que no haya sido recuperada del corpus.
- CA-11 (RF-03): Si Gemini no responde, el servicio contesta con código 503 y un mensaje que pide reintentar, y el caso no queda registrado como pendiente.

## 5. Plan de construcción por hitos

Horas disponibles: 20 h

Margen de imprevistos: 4 h

- H1 (3 h): Servicio FastAPI con el endpoint de casos, que reutiliza el triage del Gate 1. Cubre: RF-01. Se comprueba con: CA-01, CA-02.
- H2 (3 h): Servicio empaquetado en un contenedor, antes de sumar funciones, para detectar pronto los problemas de integración. Cubre: RNF-03. Se comprueba con: CA-08.
- H3 (2 h): Orientación general con fuente citada desde un corpus de orientaciones en el índice persistido. Cubre: RF-02. Se comprueba con: CA-03, CA-04, CA-10.
- H4 (2 h): Estado de revisión pendiente y registro de cada caso. Cubre: RF-03. Se comprueba con: CA-05, CA-11.
- H5 (6 h): Pruebas, documentación y ensayo de la defensa. Cubre: RNF-01, RNF-02, RNF-04. Se comprueba con: CA-06, CA-07, CA-09.
