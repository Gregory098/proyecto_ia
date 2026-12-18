# Verificación cruzada - Bloque 38

Revisor: Gregory Beltran Tapia (autorrevisión)
Repositorio revisado: proyecto_ia de Gregory098 (rama main), commit 8870cf9
Fecha: 2026-12-18
Se siguió únicamente: README.md

## Contexto

No hubo compañero de curso disponible (la invitación no tuvo respuesta), por lo
que se hizo una autorrevisión diferida. El README quedó congelado en el commit
8870cf9 el 2026-12-17 a las 01:59. El clon limpio se hizo el 2026-12-17 a las
21:52 (unas 20 horas después) y la ejecución con evidencia completa fue el
2026-12-18 entre las 14:47 y las 15:28 (unas 37 horas después), en una terminal
del sistema sin entorno virtual activo (`venv activo: []`). Entorno: Ubuntu
24.04, Linux 6.8.0-155-generic, Docker 29.1.3, Docker Compose 2.40.3.

Además, Víctor Muñoz Cáceres (autorizó ser nombrado) hizo una lectura documental
del commit 829cc58, sin ejecutar nada. De ahí salen los hallazgos 1 a 5.

## Resultado por criterio

- VC-1 (clon limpio): PASA - `git clone https://github.com/Gregory098/proyecto_ia.git revision-limpia`; `git log --oneline -1` mostró 8870cf9 (HEAD -> main, origin/main).
- VC-2 (configuración documentada): PASA - `cp .env.example .env` bastó; con `GEMINI_API_KEY` vacía `/salud` respondió "modelo":"sin clave", como dice el README.
- VC-3 (arranque con un comando): PASA - `docker compose up -d --build` construyó y arrancó los dos servicios en 21 s (`real 0m21,047s`).
- VC-4 (servicios sanos y alcanzables): PASA - a los 26 s `docker compose ps` mostró api `Up 26 seconds (healthy)` e interfaz `Up 20 seconds (healthy)`; `curl -s localhost:8000/salud` devolvió {"estado":"ok","entorno":"desarrollo","modelo":"sin clave"} y `curl -s localhost:8080/salud` devolvió {"estado":"ok","api":"http://api:8000"}. Observación menor en el hallazgo 6.
- VC-5 (comportamiento verificable): FALLA - los pasos 1 a 4 funcionan, pero el paso 5 no se pudo seguir tal como estaba escrito: `pip install httpx2==2.16.2` fuera de un entorno virtual falló con `error: externally-managed-environment` y `which python python3` solo encontró /usr/bin/python3 (no existe `python`). Con un entorno creado fuera del README (`python3 -m venv .venv-verif`) los verificadores sí pasaron: verificar_stack 7 de 7 (17 de 17 casos y CASO-0005 enviado por la interfaz), verificar_dockerfile 7 de 7, buscar_secretos 5 de 5 y verificar_entrega 5 de 7 (faltaba este registro). Después se comprobó la versión fijada httpx2==2.16.2 y verificar_stack también dio 7 de 7. Ver hallazgo 7.
- VC-6 (sin secretos y apagado limpio): PASA - `python buscar_secretos.py lex-innova/api:0.2` dio 5 de 5; `docker compose down` y luego `docker ps -a` no mostraron ningún contenedor (STK-7 también: "no queda ningún contenedor del proyecto").

## Hallazgos

- Hallazgo 1 (VC-4): compose.yaml hace que la interfaz dependa de una API "healthy", pero el healthcheck no se ve en compose.yaml (lectura de Víctor Muñoz Cáceres, commit 829cc58).
  Decisión: aceptado - el healthcheck está en el Dockerfile raíz y Compose mostró "Healthy"; se agregó un comentario que lo explica.
- Hallazgo 2 (VC-2): el README documentaba GEMINI_MODEL pero compose no la pasaba al contenedor (Víctor Muñoz Cáceres).
  Decisión: aceptado - se agregó GEMINI_MODEL en compose.yaml.
- Hallazgo 3 (VC-3): `COPY main.py interfaz/main.py` en interfaz/Dockerfile es confuso sin explicación (Víctor Muñoz Cáceres).
  Decisión: aceptado - se agregó un comentario que explica la ruta.
- Hallazgo 4 (VC-5): el README no aclaraba que los verificadores son opcionales ni qué pasa sin httpx2 (Víctor Muñoz Cáceres).
  Decisión: aceptado - el paso 5 del README ahora dice que es opcional y qué error aparece sin la librería.
- Hallazgo 5 (VC-2): posible conflicto de puertos o lentitud por antivirus en un Windows 11 corporativo (observación del asistente de IA de Víctor Muñoz Cáceres).
  Decisión: rechazado - es una conjetura sin síntoma observado; el README ya explica cómo cambiar el puerto y cuánto puede tardar el arranque.
- Hallazgo 6 (VC-4): `docker compose up -d --build` devuelve el control a los 21 s, pero justo después `docker compose ps` mostró la interfaz en `health: starting`; pasó a `healthy` hacia los 26 s. El README no decía cuánto esperar.
  Decisión: aceptado - el paso 4 del README ahora indica repetir `docker compose ps` unos 20 s hasta ver `healthy`.
- Hallazgo 7 (VC-5): el README pide instalar `httpx2==2.16.2` "dentro de un entorno virtual" sin decir cómo crearlo. Seguido tal cual en Ubuntu 24.04 falló con `externally-managed-environment`, y el comando `python` de los verificadores no existe fuera del entorno (solo `python3`).
  Decisión: aceptado - el README ahora trae los tres comandos (python3 -m venv .venv, source .venv/bin/activate, pip install httpx2==2.16.2) y aclara lo de `python`.

## Notas y limitaciones

- Soy el autor del repositorio: la revisión compensa eso con evidencia de comandos, no con impresiones, pero no es independiente.
- Los hallazgos 6 y 7 se corrigieron solo en el texto del README. Los comandos nuevos del paso 5 se ejecutaron y funcionaron, pero no se repitió la revisión completa desde un clon nuevo por falta de tiempo antes de la entrega.
- El curso pide dejar pasar al menos un día entre congelar el README y revisarlo; aquí pasaron unas 37 horas hasta la ejecución con evidencia.
