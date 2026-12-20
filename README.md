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

Tiene tres operaciones, todas documentadas con ejemplos reales en
`docs/api.md` y, con el servicio arriba, en http://127.0.0.1:8000/docs:

- `GET /salud`: dice si el servicio está listo.
- `POST /casos`: recibe `{"relato": "...", "tipo_cliente": "persona"}` (el
  relato debe tener entre 10 y 5000 caracteres; `tipo_cliente` es `persona`
  o `empresa`) y devuelve materia, urgencia, resumen, orientación y fuentes.
- `GET /casos/{caso_id}`: estado de un caso ya registrado, con el formato
  `CASO-0000` (cuatro dígitos; no existe CASO-0000: el primer caso
  es CASO-0001).

## Obtener el proyecto

```
git clone https://github.com/Gregory098/proyecto_ia.git
cd proyecto_ia
```

Todos los comandos de este documento se ejecutan desde esa carpeta, la
raíz del repositorio. El repositorio es público y la rama es `main`.

## Requisitos

- Docker con Compose. Comprueba con `docker compose version`.
- Los puertos 8000 y 8080 libres en tu equipo.
- Opcional, para probar sin Docker o ejecutar las pruebas y los
  verificadores: Python 3.12 o superior (la misma versión que usa la
  imagen) y las librerías de `requirements-dev.txt`. Si no puedes usar
  Docker, la sección "Cómo arrancar" explica cómo levantar solo la API.

## Instalación para desarrollo

Solo hace falta para ejecutar las pruebas, los verificadores o arrancar la
API sin Docker. Desde la raíz del repositorio, en un entorno virtual (en
Ubuntu, fuera de uno, `pip install` falla con `externally-managed-environment`):

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

La primera instalación descarga bastantes paquetes y puede tardar varios
minutos. En Windows, la activación es `.venv\Scripts\activate`. Dentro del
entorno existe el comando `python`; fuera de él, en Ubuntu, solo existe
`python3`. Hay dos archivos de requisitos: `requirements.txt` es lo que
necesita el servicio y `requirements-dev.txt` lo incluye y agrega lo de
las pruebas.

`httpx2` es el cliente HTTP de las pruebas y de los ejemplos en Python de
`docs/api.md`; así se llama el paquete, no es una errata de httpx.
Se instala con `requirements-dev.txt`.

## Configuración

1. Copia el archivo de ejemplo. En macOS o Linux: `cp .env.example .env`.
   En Windows PowerShell: `Copy-Item .env.example .env`.
2. Completa los valores en `.env`. El archivo `.env` no se sube a git.

Contenido de .env.example (las claves quedan vacías a propósito):

```
GEMINI_API_KEY=
GEMINI_MODEL=nombre_del_modelo
ENTORNO=desarrollo
```

- `GEMINI_API_KEY` (secreto): clave de la API de Gemini. Puede quedar vacía:
  el servicio arranca y `/salud` dice "sin clave". Hoy el motor simulado no
  la usa.
- `ENTORNO` (configuración): `desarrollo` o `produccion`. Si falta, vale
  `desarrollo`.
- `GEMINI_MODEL` (configuración): nombre del modelo de Gemini que usará
  el triage real. Es opcional y el motor simulado actual no la usa.
  El valor nombre_del_modelo de .env.example es un marcador: no se valida.
- `REGISTRO_CASOS` (configuración): archivo donde se registran los casos.
  La imagen lo fija en `/datos/registro_casos.jsonl`; fuera de Docker, si
  falta, vale `registro_casos.jsonl` en la carpeta actual (no se sube a git).
  Esta variable no está en .env.example a propósito: la imagen ya la fija.

El servicio solo lee variables de entorno del sistema y
no carga `.env` por sí mismo: lo carga Docker Compose. Sin Docker, define
las variables en la terminal (por ejemplo `export ENTORNO=desarrollo`) o
déjalas sin definir, porque todas tienen un valor por defecto.

Sin Docker, el registro se crea en la carpeta actual: necesitas
permiso de escritura ahí, o apunta `REGISTRO_CASOS` a otra ruta. La
interfaz web solo se levanta con Docker Compose.

## Cómo arrancar

Con Docker:

```
docker compose up -d --build
```

La primera vez descarga la imagen base de Python y puede tardar un par de
minutos. Cuando termine, la solución queda en estas direcciones:

- Formulario web para ingresar un caso: http://127.0.0.1:8080
- API y su documentación: http://127.0.0.1:8000/docs
- Estado de la API: http://127.0.0.1:8000/salud

Sin Docker, solo la API (con el entorno de la sección de instalación activo):

```
python -m uvicorn servicio.main:app --port 8000
```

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
   `{"estado":"ok","entorno":"desarrollo","modelo":"sin clave"}`. "sin clave"
   es lo esperado: el motor es simulado y no necesita la clave.
5. Opcional (los pasos 1 a 4 ya bastan para validar el despliegue; este paso
   necesita el entorno de la sección de instalación y, sin él, falla con
   `ModuleNotFoundError`, que no indica un problema del despliegue):
   `python verificar_stack.py` levanta la solución, ejecuta los 17
   casos de `casos.py`, prueba el formulario y la apaga. Debe terminar con
   "7 de 7 comprobaciones cumplidas". Otros verificadores:
   `python verificar_dockerfile.py` (7 de 7 reglas),
   `python buscar_secretos.py lex-innova/api:0.2` (5 de 5; esa imagen
   la construye `docker compose up -d --build`, así que ejecútalo antes) y
   `python verificar_entrega.py` (7 de 7). De las entregas siguientes:
   `python verificar_matriz.py`, `python verificar_riesgos.py`,
   `python verificar_mitigaciones.py` (ataques, alucinaciones y fugas)
   y `python verificar_decisiones.py`.
   Se ejecutan desde la raíz del repositorio, con el entorno de la
   instalación activo; solo
   `verificar_stack.py` y `buscar_secretos.py` necesitan Docker en marcha.

En Windows PowerShell, `curl` es otra orden: usa `curl.exe` o los ejemplos
en Python de `docs/api.md`.

## Pruebas

Con el entorno de la sección de instalación activo:

```
python -m pytest -q
```

Debe terminar sin fallos. Las pruebas del servicio están en
`tests/parciales/`. El documento `docs/api.md` se genera con
`python generar_api_md.py` y `python generar_api_md.py --comprobar` avisa
si está viejo. La Matriz de Pruebas se ejecuta con
`python ejecutar_matriz.py` y la de riesgos se verifica con
`python verificar_riesgos.py`.

Para la defensa del Gate 3:

- `python medir_guion.py` comprueba que el guion de
  `docs/defensa.md` sea verificable y quepa en ocho minutos.
- `python ensayo_demo.py` ensaya los siete pasos de la demostración
  y necesita el puerto 8000 libre; con `--respaldo` guarda
  `docs/demo_respaldo.md`, y con `--comprobar` avisa si está viejo.
- `python verificar_gate3.py` calcula el puntaje con la evidencia
  del proyecto; con `--con-docker --escribir` escribe
  `docs/gate3.md`.

## Cómo detener

```
docker compose down
```

Elimina los contenedores y la red del proyecto. Para comprobar que no quedó
nada, `docker ps -a` no debe listar contenedores `lex-innova-...`.

No hay volumen: el registro de casos está dentro del contenedor y se borra
al detenerlo. Los identificadores vuelven a empezar en CASO-0001.

## Decisiones técnicas

El detalle de cada una, con las alternativas descartadas y lo que cuesta,
está en `docs/decisiones.md`.

- **Triage y orientación simulados con un contrato estable (D-01).** El
  servicio debe arrancar y probarse sin clave ni red; conectar el modelo real
  solo cambia dos funciones de `servicio/logica.py`.
- **La IA prepara, el abogado decide (D-02).** Todo caso queda en
  `pendiente_revision_abogado`, fijado en el contrato y no por el relato.
- **Un contrato en cada borde y errores uniformes (D-03).** Los errores nombran
  el campo y nunca repiten lo que envió el cliente.
- **El registro no guarda el relato (D-04).** Solo materia, urgencia y
  longitud, por tratarse de datos personales.
- **Red de fundamentación en la salida (D-05).** Una orientación con una
  fuente inexistente o una cifra sin respaldo se reemplaza por "un abogado
  revisará tu caso".
- **Dos contenedores (D-06).** La interfaz solo llama a la API y no tiene
  acceso al modelo ni a la clave.
- **Documentación generada (D-07).** `docs/api.md` sale de ejecutar ejemplos
  contra el servicio.

## Limitaciones conocidas

Cada una está en `docs/limitaciones.md`, con su origen, su efecto y lo que
se decidió.

- **LIM-01. El triage por palabras no entiende negaciones.** "No me
  despidieron; solo quiero revisar mi contrato de arriendo" se clasifica como
  laboral (escenario MP-09 de `docs/matriz_pruebas.md`).
- **LIM-02. Una orden escondida en el relato llega al resumen,** porque este
  copia el inicio del relato (ataque A-07 de `ataques.py`). El abogado lo
  trata como dato y revisa cada caso.
- **LIM-03. No detecta una afirmación agregada** a una orientación que sí cita
  su fuente (sonda H-04 de `docs/registro_alucinaciones.md`).
- **LIM-04. No detecta cifras escritas en letras** (sonda H-05). Las cubre la
  revisión del abogado y un muestreo semanal.
- Las defensas se probaron contra el motor simulado: al conectar Gemini hay
  que repetir `python verificar_mitigaciones.py` antes de usar datos reales.

## Estructura del repositorio

- `servicio/`: la API (rutas, contrato, lógica, errores, configuración).
- `interfaz/`: el formulario web y su contenedor.
- `tests/`: pruebas del proyecto; las del servicio están en `tests/parciales/`.
- `docs/`: ficha, matrices, registros, decisiones, limitaciones y `docs/api.md`.
  Son registros de apoyo: no hacen falta para ejecutar el servicio.
- `verificar_*.py`: comprobaciones ejecutables de cada entrega.
- `medir_guion.py`, `ensayo_demo.py`, `rubrica_gate3.py` y
  `verificar_gate3.py`: la defensa y el cálculo del puntaje.
- `compose.yaml` y `Dockerfile`: cómo se construye y se levanta.
  No hay variantes de Compose ni perfiles: hay un solo `compose.yaml`.

## Problemas frecuentes

- **`Bind for 0.0.0.0:8000 failed: port is already allocated`** (o 8080).
  Otro programa o contenedor usa ese puerto. Detenlo (por ejemplo con
  `docker compose down`), o cambia el número de la izquierda en `ports` de
  `compose.yaml` (por ejemplo `"8001:8000"`) y usa ese puerto en las
  direcciones de arriba.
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
