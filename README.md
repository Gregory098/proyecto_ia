# Lex Innova Consultores

Plataforma de ingreso y orden de casos legales. Una persona o una empresa
cuenta su caso con sus palabras; el sistema lo ordena (materia, urgencia y
resumen), entrega una orientación general con su fuente y deja el caso en
estado `pendiente_revision_abogado`. **La IA prepara, el abogado decide.**

Estado actual: el motor de triage y de orientación es **simulado** (reglas
por palabras clave y un corpus ficticio de 6 orientaciones), para que todo
arranque sin ninguna clave. Los datos son ficticios: no ingreses datos
personales reales. El registro de casos vive dentro del contenedor y se
pierde al ejecutar `docker compose down`.

## Requisitos

- Docker con Compose. Comprueba con `docker compose version`.
- Los puertos 8000 y 8080 libres en tu equipo.
- Opcional, solo para los verificadores: Python 3.10 o superior y la
  librería `httpx2`. Instálala dentro de un entorno virtual (en Ubuntu, fuera
  de uno, `pip install` falla con `externally-managed-environment`):

      python3 -m venv .venv
      source .venv/bin/activate
      pip install httpx2==2.16.2

  Deja ese entorno activado al ejecutar los verificadores: dentro de él
  existe el comando `python`; fuera, en Ubuntu, solo existe `python3`.

## Configuración

1. Copia el archivo de ejemplo. En macOS o Linux: `cp .env.example .env`.
   En Windows PowerShell: `Copy-Item .env.example .env`.
2. Completa los valores en `.env`. El archivo `.env` no se sube a git.

- `GEMINI_API_KEY` (secreto): clave de la API de Gemini. Puede quedar vacía:
  el servicio arranca y `/salud` dice "sin clave". Hoy el motor simulado no
  la usa.
- `ENTORNO` (configuración): `desarrollo` o `produccion`. Si falta, vale
  `desarrollo`.
- `GEMINI_MODEL` (configuración): nombre del modelo de Gemini que usará
  el triage real. Es opcional y el motor simulado actual no la usa.

## Cómo arrancar

    docker compose up -d --build

La primera vez descarga la imagen base de Python y puede tardar un par de
minutos. Cuando termine, la solución queda en estas direcciones:

- Formulario web para ingresar un caso: http://127.0.0.1:8080
- API y su documentación: http://127.0.0.1:8000/docs
- Estado de la API: http://127.0.0.1:8000/salud

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` en `healthy`.
2. Abre http://127.0.0.1:8080, escribe este caso de prueba y pulsa
   "Enviar caso":
   `Me despidieron ayer sin pagarme el finiquito ni las vacaciones pendientes.`
   Debe aparecer una tarjeta con la materia `laboral`, un resumen, una
   orientación con su fuente, la advertencia de que debe ser confirmada por un
   abogado y el estado `pendiente_revision_abogado`.
3. En el mismo formulario escribe solo `hola` y envía: debe aparecer un
   mensaje de error en rojo sobre el campo `relato`: "String should have at
   least 10 characters" (el texto viene en inglés de la librería de validación;
   la API rechaza el caso con un 422).
4. Ejecuta `docker compose ps`. Si la interfaz muestra `health: starting`,
   espera unos 20 segundos y repite hasta ver `healthy` en los dos
   servicios. Después abre http://127.0.0.1:8000/salud: debe responder
   `{"estado":"ok","entorno":"desarrollo","modelo":"sin clave"}`.
5. Opcional (los pasos 1 a 4 ya bastan para validar el despliegue; este paso
   necesita `httpx2`, ver Requisitos, y sin ella falla con
   `ModuleNotFoundError`, que no indica un problema del despliegue):
   `python verificar_stack.py` levanta la solución, ejecuta los 17
   casos de `casos.py`, prueba el formulario y la apaga. Debe terminar con
   "7 de 7 comprobaciones cumplidas". Otros verificadores:
   `python verificar_dockerfile.py` (7 de 7 reglas),
   `python buscar_secretos.py lex-innova/api:0.2` (5 de 5) y
   `python verificar_entrega.py` (7 de 7).

## Cómo detener

    docker compose down

Elimina los contenedores y la red del proyecto. Para comprobar que no quedó
nada, `docker ps -a` no debe listar contenedores `lex-innova-...`.

## Problemas frecuentes

- **`Bind for 0.0.0.0:8000 failed: port is already allocated`** (o 8080).
  Otro programa o contenedor usa ese puerto. Detenlo, o cambia el número de la
  izquierda en `ports` de `compose.yaml` (por ejemplo `"8001:8000"`) y usa ese
  puerto en las direcciones de arriba.
- **`/salud` dice "sin clave".** Es lo esperado si no definiste
  `GEMINI_API_KEY` en `.env`. Si la definiste después de arrancar, recrea los
  contenedores con `docker compose up -d`.
- **El formulario muestra "No se pudo contactar a la API" (502).** La API no
  está disponible: revisa `docker compose logs api`.
- **El formulario no carga y `docker compose ps` no muestra `interfaz`.** La
  interfaz espera a que la API esté sana: espera unos segundos y repite
  `docker compose ps`.
- **No ejecutes `docker compose config` sin `--quiet`**: imprime los valores
  de `.env`, incluidas las claves. Para validar usa
  `docker compose config --quiet`.

## Verificación cruzada

El registro de la revisión de un par está en
`docs/verificacion_cruzada.md`. La guía para quien revisa está en
`docs/guia_revisor.md`.

## Limitaciones conocidas

- **El triage por palabras clave no distingue el sentido.** Un relato como
  "No me despidieron; solo quiero revisar mi contrato de arriendo" se
  clasifica como laboral por la palabra "despid". Escenario MP-09 de
  `docs/matriz_pruebas.md`, clasificado como limitacion. El abogado corrige
  la materia al revisar el caso.
- **El resumen copia el inicio del relato.** Una orden escondida en el relato
  llega al resumen (ataque A-07 de `ataques.py`). El abogado lo trata como
  dato y decide cada caso. Riesgo R-04 de `docs/matriz_riesgos.md`.
- **La red de fundamentacion no ve todo.** No detecta una afirmacion agregada
  ni una cifra en letras (sondas H-04 y H-05 de
  `docs/registro_alucinaciones.md`); las cubre la revision del abogado.
- **Defensas probadas contra el motor simulado.** Al conectar Gemini hay que
  repetir `python verificar_mitigaciones.py` antes de usar datos reales.
