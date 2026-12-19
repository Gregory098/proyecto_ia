# Prueba de transferencia

Fecha: 2026-12-19
Lector: Gemini (IA), sin persona: lectura de README.md y docs/api.md
Meta: llegar a la primera respuesta sin preguntas al autor (lector IA: el tiempo no se mide).
Huella del registro: 2753c95e5cca

## Pasadas

| Pasada | Minutos | Preguntas al autor | Resultado |
|--------|---------|--------------------|-----------|
| 1 | no medido | 4 | no cumple |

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
