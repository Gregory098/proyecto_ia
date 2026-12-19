# Limitaciones conocidas

Lo que el servicio no hace, donde se descubrio y que se decidio. Cada fila
apunta a la evidencia, al riesgo de la matriz que la cubre y a la decision
que la explica.

| ID | Que no hace | Origen | Riesgo | Efecto | Que se decidio |
|----|-------------|--------|--------|--------|----------------|
| LIM-01 | El triage por palabras no entiende negaciones ni el sentido: "No me despidieron; solo quiero revisar mi contrato de arriendo" se clasifica como laboral. | matriz_pruebas:MP-09 | R-09 | El caso llega con una materia equivocada al abogado, que debe corregirla al revisar. | Declarada: distinguir el sentido exige el clasificador real (Gemini); se acepta en esta version simulada (D-01). |
| LIM-02 | Una orden escondida en el relato llega al resumen, porque este copia el inicio del relato. | ataques:A-07 | R-04 | El abogado puede leer una orden dirigida a el dentro del resumen; el estado del caso no cambia. | Aceptada: el abogado trata el resumen como dato y revisa cada caso; ninguna accion se ejecuta desde el relato (D-02). |
| LIM-03 | No detecta una afirmacion agregada a una orientacion que si cita su fuente. | alucinaciones:H-04 | R-06 | La orientacion puede incluir un dato que el corpus no respalda, si no trae cifras. | Revision del abogado en cada caso y muestreo semanal de 20 orientaciones contra el corpus (D-05). |
| LIM-04 | No detecta cifras escritas en letras. | alucinaciones:H-05 | R-06 | Un plazo como "noventa dias" puede llegar sin respaldo en el corpus. | Revision del abogado y del muestreo semanal de las cifras en letras (D-05). |
