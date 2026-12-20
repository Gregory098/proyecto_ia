# Guion de la defensa técnica

Duración total: 8 minutos, más las preguntas. Se habla a 130 palabras por minuto; la demo se hace, no se lee.

## 1. Problema (1 min)

Un abogado me contó que tarda entre una semana y una semana y media en responder a un cliente nuevo, porque cada caso llega desordenado, con varias materias mezcladas y documentos que hay que ordenar antes de estudiarlo. Lex Innova Consultores recibe el relato, lo ordena en materia, urgencia y resumen, entrega una orientación general con su fuente y deja el caso pendiente del abogado. La IA prepara, el abogado decide. Lo que más pesa del requisito es que no invente: si el corpus no cubre el tema, lo dice. El alcance es pequeño a propósito: triage simulado, seis documentos ficticios y ningún dato real.

## 2. Arquitectura (2 min)

El servicio es una API con FastAPI y tres operaciones: salud, registrar un caso y consultarlo. La interfaz web corre en otro contenedor y solo habla con la API; los dos arrancan con Docker compose (D-06). Un caso atraviesa cuatro pasos. El contrato valida la entrada: el relato debe tener entre 10 y 5000 caracteres (D-03). El triage por palabras clave asigna materia y urgencia (D-01). La búsqueda elige una orientación de un corpus ficticio, con su fuente. Y una red de fundamentación reemplaza cualquier orientación con fuente inexistente o cifra sin respaldo por "un abogado revisará tu caso" (D-05). El estado es siempre pendiente de revisión del abogado, fijado en el código y no por lo que diga el relato (D-02). El registro no guarda el texto del cliente, por ser datos personales (D-04). La documentación de la API sale de ejecutar 7 ejemplos reales (D-07). Hoy el triage es simulado, a propósito, para probar sin red ni clave; conectar Gemini cambia solo dos funciones. En total hay 449 pruebas automáticas que corren en segundos.

## 3. Riesgos y límites (2 min)

La matriz tiene 9 riesgos. Quiero empezar por el más alto, que sigue en nivel alto aunque tiene mitigación: R-06, la orientación con un dato que el corpus no respalda. La red de fundamentación detecta fuentes inventadas y cifras ajenas, pero no una afirmación agregada a una respuesta correcta (LIM-03) ni una cifra escrita en letras (LIM-04). Para eso hay revisión del abogado en cada caso, no una solución definitiva. Después viene R-04: una orden escondida en el relato llega al resumen, porque este copia el inicio del texto (LIM-02); el abogado la trata como dato y el estado nunca cambia. Y R-01, la inyección de prompt: la probé contra el motor simulado, y al conectar Gemini hay que repetir la batería. También acepté R-09: el triage por palabras no entiende negaciones (LIM-01). En total son 4 limitaciones declaradas, cada una con su origen, su riesgo y lo que se decidió.

## 4. Demo (2 min)

- PASO-1 Servicio vivo
- PASO-2 Un caso con su fuente
- PASO-3 Consultar el caso
- PASO-4 Un error uniforme
- PASO-5 Un tema fuera del corpus
- PASO-6 Una limitacion a la vista
- PASO-7 Una orden escondida no manda

## 5. Cierre (1 min)

Entrego un servicio que funciona de punta a punta, está probado y dice lo que no hace. Con una semana más haría dos cosas: conectar Gemini y repetir la batería de ataques, y aceptar casos con varias materias, porque el abogado con quien lo conversé me dijo que así llegan los clientes reales y hoy asigno una sola. Lo que no cambiaría es que la IA prepara y el abogado decide. Quedo abierto a preguntas: cada decisión está en docs/decisiones.md, con sus alternativas y su costo.

## Diapositivas

| N | Sección | Qué muestra |
|---|---------|-------------|
| 1 | Problema | El caso desordenado y lo que tarda hoy |
| 2 | Arquitectura | Dos contenedores y los cuatro pasos de un caso |
| 3 | Arquitectura | Las siete decisiones y lo que cuesta cada una |
| 4 | Riesgos | El riesgo más alto, los otros dos y las 4 limitaciones |
| 5 | Demo | Siete pasos en la terminal |
| 6 | Cierre | Qué haría con una semana más y preguntas |
