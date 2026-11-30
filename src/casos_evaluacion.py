"""20 consultas con su referencia (escritas a mano, hechos verificables).

Diseñadas a propósito para tener variedad: datos con cifras/fechas, negaciones,
respuestas donde el modelo puede parafrasear, y definiciones. EDÍTALAS si
quieres: tú eres quien responde por que la referencia sea correcta.
"""
CASOS = [
    ("¿Qué es Python?", "Python es un lenguaje de programación interpretado."),
    ("¿Cuándo se creó Python?", "Python fue creado en 1991."),
    ("¿Quién creó Python?", "Python fue creado por Guido van Rossum."),
    ("¿Qué es una lista en Python?", "Una lista es una colección ordenada y modificable."),
    ("¿Las tuplas en Python se pueden modificar?", "No, las tuplas son inmutables y no se pueden modificar."),
    ("¿Cuál es la capital de Chile?", "La capital de Chile es Santiago."),
    ("¿A qué temperatura hierve el agua al nivel del mar?", "El agua hierve a 100 grados Celsius al nivel del mar."),
    ("¿Cuántos bits tiene un byte?", "Un byte tiene 8 bits."),
    ("¿Qué significa la sigla JSON?", "JSON significa JavaScript Object Notation."),
    ("¿Qué significa el código HTTP 404?", "El código 404 significa que el recurso no fue encontrado."),
    ("¿Quién creó Git?", "Git fue creado por Linus Torvalds en 2005."),
    ("¿Qué es una API?", "Una API es una interfaz que permite que dos programas se comuniquen entre sí."),
    ("¿Para qué sirve el archivo .gitignore?", "El archivo .gitignore indica qué archivos debe ignorar Git."),
    ("¿Un diccionario de Python permite claves duplicadas?", "No, un diccionario no permite claves duplicadas."),
    ("¿Cuántos días tiene un año bisiesto?", "Un año bisiesto tiene 366 días."),
    ("¿Cuál es el planeta más grande del sistema solar?", "Júpiter es el planeta más grande del sistema solar."),
    ("¿Qué hace la función len en Python?", "La función len devuelve la cantidad de elementos de un objeto."),
    ("¿Qué es un entorno virtual en Python?", "Un entorno virtual es un espacio aislado que mantiene las dependencias de cada proyecto por separado."),
    ("¿Qué significa HTTP?", "HTTP significa Hypertext Transfer Protocol."),
    ("¿Cuántos lados tiene un hexágono?", "Un hexágono tiene seis lados."),
]
SISTEMA = "Responde en una sola oración breve y directa, en español."
