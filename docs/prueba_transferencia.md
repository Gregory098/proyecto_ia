# Prueba de transferencia

Fecha: 2026-12-19
Lector: Gemini (IA), sin persona: lectura de README.md y docs/api.md
Meta: llegar a la primera respuesta sin preguntas al autor (lector IA: el tiempo no se mide).
Huella del registro: 36fd7db2e24c

## Pasadas

| Pasada | Minutos | Preguntas al autor | Resultado |
|--------|---------|--------------------|-----------|
| 1 | no medido | 4 | no cumple |
| 2 | no medido | 7 | no cumple |
| 3 | no medido | 8 | no cumple |

## Observaciones

| ID | Pasada | Momento | Que paso | Causa | Arreglo | Estado |
|----|--------|---------|----------|-------|---------|--------|
| T-01 | 1 | obtener el proyecto | No hay URL del repositorio ni la carpeta desde la que se ejecutan los comandos. | documentacion | Seccion Obtener el proyecto con git clone y cd. | resuelta |
| T-02 | 1 | configurar | No se muestra el contenido de .env.example ni los valores por omision. | documentacion | Bloque con el contenido de .env.example en Configuracion. | resuelta |
| T-03 | 1 | arrancar | No se dice si hay variantes de Compose (override, perfiles). | documentacion | La estructura aclara que solo hay un compose.yaml. | resuelta |
| T-04 | 1 | usar la API | api.md no dice si tipo_cliente es obligatorio ni que pasa con campos extra. | documentacion | Columna Obligatorio y nota de campos extra, generadas desde el contrato. | resuelta |
| T-05 | 1 | usar la API | No se explica como se asigna el correlativo de caso, el limite ni la concurrencia. | documentacion | Notas en POST /casos: correlativo hasta CASO-9999 y sin limite de tasa. | resuelta |
| T-06 | 1 | probar un error | Hay 502 y 503 documentados sin ejemplo ni criterio de reintento. | documentacion | Nota que explica que el 503 esta reservado al modelo real y cuando reintentar. | resuelta |
| T-07 | 1 | ejecutar verificadores | No se dice desde donde ni en que orden se ejecutan los verificadores ni cuales necesitan Docker. | documentacion | Aclaracion en Como comprobar: raiz del repo, entorno activo, y que verificar_stack.py necesita Docker. | resuelta |
| T-08 | 1 | ejecutar verificadores | verificar_mitigaciones.py se menciona pero no esta en la lista de verificadores. | documentacion | Se agregan a la lista los verificadores nuevos. | resuelta |
| T-09 | 1 | leer la estructura | Cita archivos de docs/ que el lector no tenia y no sabe si hacen falta para operar. | expectativa | La estructura aclara que docs/ son registros de apoyo. | resuelta |
| T-10 | 2 | configurar | REGISTRO_CASOS esta documentada pero no aparece en .env.example. | documentacion | El README dice que la variable no va en .env.example a proposito, porque la imagen la fija. | resuelta |
| T-11 | 2 | ejecutar ejemplos | Los ejemplos en Python usan httpx2 y parece una errata de httpx. | documentacion | El README aclara que httpx2 es el paquete real, instalado por requirements-dev.txt. | resuelta |
| T-12 | 2 | detener | No quedaba claro si el registro persiste tras docker compose down. | documentacion | La seccion Como detener dice que no hay volumen y que el registro se borra. | resuelta |
| T-13 | 2 | usar la API | No se explicaba que pasa al superar CASO-9999. | documentacion | Nota en api.md: el siguiente seria CASO-10000, que la consulta rechaza; el MVP usa datos ficticios. | resuelta |
| T-14 | 2 | comprobar | No se decia de donde sale la imagen lex-innova/api:0.2 que revisa buscar_secretos.py. | documentacion | El README dice que la construye docker compose up -d --build y que debe ejecutarse antes. | resuelta |
| T-15 | 2 | arrancar sin Docker | No se decia si uvicorn carga .env por si solo. | documentacion | El README aclara que el servicio solo lee variables de entorno y que Compose carga .env. | resuelta |
| T-16 | 2 | usar la API | El formato de fecha de GET /casos/{caso_id} no estaba especificado. | documentacion | api.md documenta fecha en formato ISO 8601 y que solo trae metadatos. | resuelta |
| T-17 | 2 | leer la estructura | El lector recibio api.md suelto y no vio que el repo lo guarda en docs/api.md. | expectativa | El README ya cita docs/api.md; fue un efecto de entregar los archivos por separado. | resuelta |
| T-18 | 2 | configurar | El valor nombre_del_modelo de GEMINI_MODEL podia confundirse con un valor real. | documentacion | El README dice que es un marcador que no se valida con el motor simulado. | resuelta |
| T-19 | 3 | obtener el proyecto | No decia si el repositorio es publico ni la rama. | documentacion | El README dice que el repositorio es publico y la rama main. | resuelta |
| T-20 | 3 | instalar | El lector no vio requirements*.txt y dudo de httpx2. | expectativa | Ya estaba dicho: se instala con requirements-dev.txt. El lector no recibio ese archivo: limite de la prueba, no de la documentacion. | resuelta |
| T-21 | 3 | arrancar sin Docker | No se decia que hace falta permiso de escritura para el registro. | documentacion | El README lo dice y ofrece cambiar REGISTRO_CASOS; aclara que la interfaz solo se levanta con Compose. | resuelta |
| T-22 | 3 | usar la API | CASO-0000 parecia un identificador valido. | documentacion | README y api.md dicen que CASO-0000 solo muestra el formato. | resuelta |
| T-23 | 3 | usar la API | No se explicaba la regla de urgencia ni el casing de tipo_cliente. | documentacion | Notas de POST /casos en api.md con ambas reglas. | resuelta |
| T-24 | 3 | probar un error | No se sabia si el 503 tiene el mismo JSON que el 422. | documentacion | Nota en api.md: misma forma y codigo servicio_no_disponible. | resuelta |
| T-25 | 3 | ejecutar verificadores | Pregunto otra vez el orden y los requisitos de los verificadores. | expectativa | Ya estaba en el README (raiz del repo, entorno activo, Docker solo en dos). No se agrega nada nuevo. | resuelta |
| T-26 | 3 | operar | Pregunto por permisos de /datos y limites de payload. | expectativa | Fuera del alcance del MVP con datos ficticios; no se documenta lo que no se midio. | resuelta |
