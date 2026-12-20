# Entrega U3.7: Gate 3, Lex Innova Consultores

Repositorio: https://github.com/Gregory098/proyecto_ia (rama main, commit 8efcf58)

## Qué es

Servicio que recibe el relato de un cliente de un estudio jurídico, lo ordena
(materia, urgencia, resumen), entrega una orientación general con su fuente y
deja el caso pendiente de revisión del abogado. La IA prepara, el abogado decide.

## Los cinco entregables

| Entregable | Dónde está |
|---|---|
| Código y contenedor | FastAPI en `servicio/`, `Dockerfile`, `docker-compose.yml` (interfaz y API) |
| README | `README.md`, con los comandos para ejecutar y verificar |
| Matrices de pruebas y de riesgos | `docs/matriz_pruebas.md`, `docs/matriz_riesgos.md`, `docs/limitaciones.md` |
| Demo en vivo | `python ensayo_demo.py` (7 pasos); respaldo en `docs/demo_respaldo.md` |
| Presentación ejecutiva | 6 diapositivas; guion en `docs/defensa.md` |

## Evidencia

- Verificador del Gate: `python verificar_gate3.py --con-docker --escribir`, resultado en `docs/gate3.md`.
  Resultado de la última corrida: APRUEBA, 99,6 de 100 sobre la rúbrica del curso.
  Los criterios no compensables (ejecución contenerizada, endpoints validados, sin credenciales ni datos reales) pasan.
- 449 pruebas automáticas pasan.
- Registro de ejecución en contenedores: `docs/registro_ejecucion.md` (6 de 6).
- Guion de la defensa medido: `python medir_guion.py` (9 de 9).
- Decisiones de arquitectura: `docs/decisiones.md` (D-01 a D-07).

## Video explicativo

Video de 2 minutos, sin voz y con subtítulos: https://drive.google.com/file/d/1sw48KRljYMlMMrDoS68BV9wtYX0U0CwH/view?usp=drive_link

Es un complemento: la evidencia del Gate está en el repositorio.

## Lo que no hace, declarado

- El triage es simulado (reglas por palabras clave) y el corpus tiene seis documentos ficticios.
  No hay datos reales de clientes.
- Prueba de transferencia del README: 5 de 6. El criterio TRA-2 (cero preguntas) no se cumple:
  la lectora fue una IA y hizo 8 preguntas. No se bajó la meta para que pase.
- Cuatro limitaciones declaradas (LIM-01 a LIM-04). El riesgo residual más alto es R-06.
- La cifra de un abogado sobre el tiempo de respuesta es un solo testimonio, no una medición.

## Para ejecutarlo

    docker compose up -d --build
    python verificar_gate3.py --con-docker --escribir
