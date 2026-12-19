# Diario de fricción de Lex Innova

Proyecto seguido: el repositorio de Lex Innova, visto como lo vería quien lo
recibe sin conocerlo. Las filas 3, 4, 5 y 9 son fricciones reales que
aparecieron en la verificación cruzada de la Unidad 3.3
(docs/verificacion_cruzada.md, con la lectura de un tercero) y al instalar en
Ubuntu 24.04. Las demás son fricciones previsibles que se anotaron al
recorrer el repositorio con ojos de lector nuevo, sin abrir el código.
Cada fila es un momento en que alguien se detuvo o tuvo que adivinar.

| Nº | Qué pasó | Qué faltaba | Sección |
|----|----------|-------------|---------|
| 1 | La raíz del repositorio tiene decenas de scripts verificar_*.py, ejecutar_*.py y archivos de matrices, y nada dice cuáles importan. | Qué hay en cada carpeta y archivo. | Estructura |
| 2 | El README solo hablaba de Docker. No decía que se puede probar sin él, qué versión de Python usar ni qué puertos deben estar libres. | Lo que hay que tener antes de empezar. | Requisitos |
| 3 | Un compañero revisor no podía ejecutar Docker en su equipo y no tenía cómo comprobar el servicio. | La alternativa para probar sin contenedor. | Requisitos |
| 4 | En Ubuntu 24.04, pip install dio externally-managed-environment: no se puede instalar en el Python del sistema. | Crear un entorno virtual antes de instalar. | Instalación |
| 5 | El comando python no existe en Ubuntu, solo python3, y los pasos del README decían python. | Qué comando usar según el sistema. | Instalación |
| 6 | Hay dos archivos de requisitos y nada dice cuál instalar para ejecutar las pruebas. | Qué archivo instalar y para qué. | Instalación |
| 7 | El archivo .env.example está oculto y ninguna variable estaba explicada, ni cuál es secreta. | Cada variable, si es secreto y su valor por omisión. | Configuración |
| 8 | No se sabía que POST /casos recibe relato y tipo_cliente, ni que el relato debe tener entre 10 y 5000 caracteres. | Las operaciones y el cuerpo de cada una. | Descripción |
| 9 | La interfaz tardaba unos 20 segundos en pasar a healthy y parecía rota mientras tanto. | Qué debe verse cuando todo va bien y cuánto esperar. | Cómo comprobar |
| 10 | Que /salud diga modelo sin clave no se sabía si era un error. | Qué significa cada campo de /salud. | Cómo comprobar |
| 11 | Un relato sobre un tema sin documento en el corpus responde que un abogado revisará el caso, sin fuentes, y no se sabía si era un fallo. | Lo que se sabe que el servicio no hace o hace distinto. | Limitaciones |
| 12 | No se explicaba por qué el triage y la orientación son simulados ni cuándo se conectará el modelo real. | Por qué se decidió así y qué cuesta. | Decisiones |
| 13 | Con el puerto 8000 u 8080 ocupado, el servicio no arranca y el mensaje no dice qué hacer. | Qué hacer cuando el puerto está ocupado. | Problemas frecuentes |
