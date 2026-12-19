# Referencia de la API

Generado por `generar_api_md.py`: cada respuesta es la que el servicio devuelve. No se edita a mano.

Direccion base: http://127.0.0.1:8000

## GET /salud

Comprobar el servicio.

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |

**Campos de la respuesta**

| Campo | Significado |
|-------|-------------|
| `estado` | ok si el servicio esta en pie. |
| `entorno` | Valor de ENTORNO: desarrollo o produccion. |
| `modelo` | configurado si hay GEMINI_API_KEY; sin clave si no. Hoy el triage y la orientacion son simulados, aunque haya clave. |

**Ejemplos**

#### E-01. El servicio esta listo

```
curl -s http://127.0.0.1:8000/salud
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "estado": "ok",
  "entorno": "desarrollo",
  "modelo": "sin clave"
}
```

## POST /casos

Recibir un caso.

Ordena el caso, orienta con fuentes y lo deja pendiente de abogado.

**Cuerpo (JSON)**

| Campo | Obligatorio | Regla | Descripcion |
|-------|-------------|-------|-------------|
| `relato` | Si | 10 a 5000 caracteres | Relato del caso con las palabras del cliente (entre 10 y 5000 caracteres). |
| `tipo_cliente` | Si | uno de: persona, empresa | Tipo de cliente: 'persona' o 'empresa'. |

Los campos que no estan en esta tabla se ignoran.

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 422 | Entrada inválida. |
| 503 | El modelo no está disponible; reintentar. |

**Valores de la respuesta**

| Campo | Valores |
|-------|---------|
| `materia` | civil, laboral, tributario, ley_karin, familia, penal, otra. |
| `urgencia` | baja, media o alta. |
| `fuentes` | Documentos del corpus que respaldan la orientacion; lista vacia si ninguno es pertinente (no se inventa una fuente). |
| `estado` | Siempre pendiente_revision_abogado: la IA prepara y el abogado decide. |

**Notas**

- El identificador es correlativo (CASO-0001, CASO-0002...) y el formato admite hasta CASO-9999. Pasado ese numero el siguiente seria CASO-10000, que la consulta rechaza por tener cinco digitos; el proyecto trabaja con datos ficticios y no lo ha ampliado.
- El servicio no limita la tasa de peticiones; el registro de casos usa un candado para no repetir identificadores.
- El 503 esta reservado para cuando el modelo real no responde. Con el motor simulado actual no se produce; si aparece, el cliente puede reintentar pasados unos minutos. El 502 lo da la interfaz web cuando no alcanza a la API.
- El 503 de la API usa la misma forma de error que el 422 (codigo y mensaje); su codigo es servicio_no_disponible.
- CASO-0000 solo muestra la forma del formato: no existe ese identificador y el primer caso es CASO-0001.
- En el motor simulado la urgencia sale de la materia detectada por palabras clave: alta para ley_karin y penal, media para laboral, familia, tributario y civil, y baja si no reconoce ninguna.
- tipo_cliente distingue mayusculas: solo persona o empresa, en minusculas; cualquier otro valor da 422.

**Ejemplos**

#### E-02. Un caso con orientacion respaldada por una fuente

```
curl -s -X POST http://127.0.0.1:8000/casos \
  -H "Content-Type: application/json" \
  -d '{"relato": "Me despidieron sin carta de aviso y no me pagaron el finiquito", "tipo_cliente": "persona"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/casos', json={'relato': 'Me despidieron sin carta de aviso y no me pagaron el finiquito', 'tipo_cliente': 'persona'}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "caso_id": "CASO-0001",
  "materia": "laboral",
  "urgencia": "media",
  "resumen": "Me despidieron sin carta de aviso y no me pagaron el finiquito",
  "orientacion_provisoria": "En un despido conviene reunir el contrato, las liquidaciones y la carta de término. Existen plazos cortos para reclamar.",
  "fuentes": [
    "orientacion_despido_finiquito.md"
  ],
  "advertencia": "Esta es una orientación provisoria y general que debe ser confirmada por un abogado especialista.",
  "estado": "pendiente_revision_abogado"
}
```

#### E-03. Un caso que el corpus no cubre: sin fuentes y sin inventar

```
curl -s -X POST http://127.0.0.1:8000/casos \
  -H "Content-Type: application/json" \
  -d '{"relato": "Mi vecino levanto un muro medianero en el limite de mi terreno", "tipo_cliente": "persona"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/casos', json={'relato': 'Mi vecino levanto un muro medianero en el limite de mi terreno', 'tipo_cliente': 'persona'}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "caso_id": "CASO-0002",
  "materia": "civil",
  "urgencia": "media",
  "resumen": "Mi vecino levanto un muro medianero en el limite de mi terreno",
  "orientacion_provisoria": "No tenemos una orientación general para este tema. Un abogado revisará tu caso.",
  "fuentes": [],
  "advertencia": "Esta es una orientación provisoria y general que debe ser confirmada por un abogado especialista.",
  "estado": "pendiente_revision_abogado"
}
```

#### E-04. Falta el campo relato

```
curl -s -X POST http://127.0.0.1:8000/casos \
  -H "Content-Type: application/json" \
  -d '{"tipo_cliente": "persona"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/casos', json={'tipo_cliente': 'persona'}); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "relato",
      "problema": "Field required"
    }
  ]
}
```

## GET /casos/{caso_id}

Consultar un caso registrado.

Devuelve el estado de un caso ya registrado.

**Parametro de ruta**

| Nombre | Regla | Descripcion |
|--------|-------|-------------|
| `caso_id` | formato `^CASO-\d{4}$` | Identificador con formato CASO-0000. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 404 | El recurso no existe. |
| 422 | Entrada inválida. |

**Valores de la respuesta**

| Campo | Valores |
|-------|---------|
| `fecha` | Fecha y hora UTC del registro, en formato ISO 8601 con segundos, por ejemplo 2026-12-19T17:00:00+00:00. |
| (resto) | Solo metadatos: no trae el relato ni el resumen, porque el registro no los guarda. |

**Ejemplos**

#### E-05. Consultar un caso que existe

```
curl -s http://127.0.0.1:8000/casos/CASO-0001
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/casos/CASO-0001'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "caso_id": "CASO-0001",
  "estado": "pendiente_revision_abogado",
  "materia": "laboral",
  "urgencia": "media",
  "fecha": "<fecha y hora UTC del registro>"
}
```

#### E-06. Consultar un caso que no existe

```
curl -s http://127.0.0.1:8000/casos/CASO-9999
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/casos/CASO-9999'); print(r.status_code, r.json())"
```

Respuesta: estado **404**.

```json
{
  "codigo": "no_encontrado",
  "mensaje": "No existe el caso CASO-9999."
}
```

#### E-07. Un identificador mal formado

```
curl -s http://127.0.0.1:8000/casos/1
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/casos/1'); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "caso_id",
      "problema": "String should match pattern '^CASO-\\d{4}$'"
    }
  ]
}
```

## Formato de los errores

Todos los errores tienen la misma forma y nunca repiten lo que envio el cliente:

| Campo | Descripcion |
|-------|-------------|
| `codigo` | Código estable del error. |
| `mensaje` | Explicación legible del error. |
| `campos` | Detalle por campo, si aplica. |
