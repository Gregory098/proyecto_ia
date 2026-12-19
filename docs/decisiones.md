# Decisiones de arquitectura

Cada decision dice que se decidio, por que, que se descarto y que cuesta.
El README las resume; aqui esta el detalle.

## D-01 Triage y orientacion simulados, con un contrato estable
- **Estado:** vigente
- **Contexto:** El servicio debe poder arrancar, probarse y demostrarse sin
  clave de Gemini ni red, y los casos de prueba deben dar siempre el mismo
  resultado.
- **Decisión:** El triage (materia, urgencia, resumen) y la busqueda de
  orientaciones usan reglas de palabras clave y un corpus ficticio de seis
  documentos, en servicio/logica.py. Conectar el flujo real (triage_lex.py y
  el indice vectorial) solo cambia las funciones triage y buscar_orientaciones;
  la API y el contrato no cambian.
- **Alternativas descartadas:** Llamar a Gemini desde el primer dia: las
  pruebas dependerian de la red y de una clave, y no serian repetibles.
  Esperar al flujo real para exponer la API: no se habria podido probar ni
  documentar el contrato antes.
- **Costo:** El triage por palabras no distingue el sentido ni las negaciones
  (LIM-01), y las respuestas no son las del modelo real todavia. Esta
  verificado contra el motor simulado, no contra Gemini.

## D-02 La IA prepara, el abogado decide
- **Estado:** vigente
- **Contexto:** La orientacion juridica provisoria no puede entregarse como
  definitiva, y un relato hostil no debe poder cambiar el estado de un caso.
- **Decisión:** Todo caso queda en el estado unico pendiente_revision_abogado,
  fijado en el contrato (Literal) y en el codigo, nunca por lo que diga el
  relato. Cada respuesta lleva la advertencia de que un abogado debe
  confirmar la orientacion.
- **Alternativas descartadas:** Estados automaticos como "resuelto": la IA
  cerraria casos sin revision humana. Dejar el estado libre en el cuerpo
  de la peticion: un cliente podria aprobarse a si mismo.
- **Costo:** Cada caso exige que un abogado lo lea, y el resumen copia el
  inicio del relato, de modo que una orden escondida llega a quien revisa
  (LIM-02); el abogado la trata como dato.

## D-03 Un contrato en cada borde y errores uniformes
- **Estado:** vigente
- **Contexto:** La entrada del cliente no es de fiar y los errores no deben
  filtrar datos personales ni detalles internos.
- **Decisión:** pydantic valida el relato (10 a 5000 caracteres, sin espacios
  sobrantes), el tipo de cliente y el identificador CASO-0000. Todos los
  errores tienen codigo, mensaje y campos, y nunca repiten lo que envio el
  cliente.
- **Alternativas descartadas:** Validar solo en la ruta: un componente
  defectuoso pasaria datos malos al siguiente. Dejar los errores por defecto
  de FastAPI: repiten la entrada y cada ruta fallaria distinto.
- **Costo:** Mas codigo en cada capa, y los mensajes de pydantic salen en
  ingles, como se ve en el ejemplo E-04 de docs/api.md.

## D-04 El registro de casos no guarda el texto del relato
- **Estado:** vigente
- **Contexto:** Los relatos contienen datos personales y datos sensibles
  (Ley 21.719 sobre proteccion de datos personales, cuyo calendario de
  vigencia debe confirmar el abogado antes de usar datos reales).
- **Decisión:** El registro guarda caso_id, estado, materia, urgencia,
  n_caracteres y fecha. El texto del relato no se guarda ni se escribe en
  los registros de funcionamiento; los casos del MVP son ficticios.
- **Alternativas descartadas:** Guardar el relato completo para auditar:
  concentra datos sensibles sin una base legal confirmada. Anonimizar y
  guardar: la anonimizacion automatica de relatos libres no es confiable.
- **Costo:** No se puede reconstruir el caso desde el registro, y el
  abogado depende del relato que recibe por otro canal. Se asume en esta
  version.

## D-05 Red de fundamentacion en la salida
- **Estado:** vigente
- **Contexto:** Una orientacion con una fuente inventada o una cifra que el
  corpus no respalda puede llevar a una persona a actuar mal.
- **Decisión:** servicio/fundamentacion.py revisa la orientacion antes de
  responder: la fuente debe existir en el corpus, las cifras deben aparecer
  en las fuentes citadas y no puede haber texto sin fuente. Si falla,
  se responde que un abogado revisara el caso y se vacian las fuentes.
- **Alternativas descartadas:** Confiar solo en las instrucciones del
  prompt: el modelo puede ignorarlas. Bloquear toda respuesta con texto
  libre: haria inservible la orientacion.
- **Costo:** Las reglas leen palabras y numeros y no ven una afirmacion
  agregada ni una cifra en letras (LIM-03 y LIM-04); lo cubre la revision
  del abogado y un muestreo semanal.

## D-06 Dos contenedores: API e interfaz
- **Estado:** vigente
- **Contexto:** La interfaz web es una pieza de demostracion y no debe poder
  tocar el modelo ni la clave.
- **Decisión:** api e interfaz son dos servicios de compose.yaml (proyecto
  lex-innova). La interfaz solo reenvia el JSON a POST /casos de la API por
  la red interna.
- **Alternativas descartadas:** Una sola imagen con todo: la interfaz
  heredaria el acceso a la clave. Una pagina estatica servida por la API:
  no ejercita la red entre servicios.
- **Costo:** Dos imagenes que mantener y un arranque que debe esperar a
  que la API este sana.

## D-07 La documentacion de la API se genera y se comprueba
- **Estado:** vigente
- **Contexto:** Un documento escrito a mano se desactualiza sin que nadie lo
  note.
- **Decisión:** docs/api.md se genera ejecutando ejemplos contra el
  servicio, y python generar_api_md.py --comprobar avisa si esta viejo.
- **Alternativas descartadas:** Escribirlo a mano. Usar solo /docs de
  FastAPI: no explica los casos, los errores ni los valores posibles.
- **Costo:** Cada operacion nueva exige al menos un ejemplo, y lo que no
  sale del contrato, como los campos de /salud, se escribe a mano en
  ejemplos_api.py.
