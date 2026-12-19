# Entrega Unidad 3.6: Documentación técnica y transferencia

Repositorio: https://github.com/Gregory098/proyecto_ia (rama main).
Código verificado en el commit 6768935.

## Bloque 44: README técnico, diario de fricción y prueba en frío

README técnico completo con 10 secciones: requisitos, instalación, configuración, arranque, comprobación, pruebas, decisiones, limitaciones, estructura y problemas frecuentes. `verificar_readme.py`: 8 de 8. Diario de fricción en `docs/diario_de_friccion.md`: 13 fricciones en 9 secciones, y `contar_friccion.py --readme README.md` confirma que el README cubre las 9. `probar_en_frio.py` clona el repositorio, sigue el README al pie de la letra y obtiene 5 de 5. Esa prueba cazó un defecto real: faltaba `matplotlib` en `requirements-dev.txt`, ya corregido.

## Bloque 45: API, decisiones, limitaciones y transferencia

`docs/api.md` se genera ejecutando ejemplos reales contra el servicio, no se edita a mano (`generar_api_md.py --comprobar`: al día). `docs/decisiones.md` tiene 7 decisiones y `docs/limitaciones.md` 4 limitaciones, todas ligadas a su evidencia: `verificar_decisiones.py` 7 de 7, `verificar_riesgos.py` 6 de 6.

## Prueba cruzada de transferencia (declaración honesta)

No tuve una persona disponible para la primera ronda, así que usé un modelo de IA (Gemini) como lector nuevo, dándole solo `README.md` y `docs/api.md`. Hice 3 pasadas y registré 26 observaciones, todas resueltas (arreglos verificados en `docs/prueba_transferencia.md`). Las preguntas al autor fueron 4, 7 y 8: no bajaron, porque cada pasada encontró detalles nuevos y un lector IA siempre encuentra algo que preguntar. Por eso `verificar_transferencia.py` da 5 de 6 y **TRA-2 (meta de cero preguntas) no se cumple**. No bajé la meta para que pasara. Los tiempos no se midieron.

Además de las 3 pasadas formales, recibí comentarios informales de un compañero técnico (Víctor) tras una lectura rápida del README: lo aprobó con dos detalles menores (extensión del documento, que se resuelve con un bloque de inicio rápido, y la versión de Python, que ya coincide con el `Dockerfile`). No los conté como pasada formal porque no ejecutó los comandos. También se lo mostré a un abogado, que confirmó que el README no es un documento para su rol; de ahí surge la página en lenguaje llano para abogados, que queda como siguiente paso. Su relato de cómo llegan los casos (varias materias mezcladas) también queda como limitación por registrar.

## Falla intermitente observada

En una de ocho ejecuciones de la suite, una prueba falló de forma intermitente y no se reprodujo en siete ejecuciones posteriores; el verificador ahora registra el nombre de la prueba que falla para diagnosticarla si vuelve a ocurrir.

## Evidencia de ejecución

```
== verificar_readme
PASA  README-1 secciones -> 10 secciones presentes
PASA  README-2 variables -> 4 variables, todas documentadas
PASA  README-3 comandos -> 18 comandos apuntan a archivos que existen
PASA  README-4 rutas -> 20 rutas citadas, todas existen
PASA  README-5 puertos -> puertos del README: 8000, 8080
PASA  README-6 secretos -> ninguna clave ni valor de secreto
PASA  README-7 version de Python -> el README y la imagen coinciden:
      Python 3.12
PASA  README-8 pruebas -> el comando de pruebas del README termina
      bien

8 de 8 comprobaciones cumplidas

== contar_friccion
Instalación           3
Cómo comprobar        2
Requisitos            2
Configuración         1
Decisiones            1
Descripción           1
Estructura            1
Limitaciones          1
Problemas frecuentes  1

13 fricciones en 9 secciones
README.md tiene las 9 secciones del diario

== probar_en_frio
PASA  FRIO-1 clon limpio -> 190 archivos llegan desde git
PASA  FRIO-2 instalacion -> 2 comandos del README terminaron bien
PASA  FRIO-3 pruebas -> 397 passed, 4 warnings in 25.08s
PASA  FRIO-4 arranque -> /salud responde {'estado': 'ok', 'entorno':
      'desarrollo', 'modelo': 'sin clave'}
PASA  FRIO-5 consulta -> fuentes: ['orientacion_despido_finiquito.md']

5 de 5 pasos cumplidos

== verificar_decisiones
PASA  DEC-1 decisiones -> 7 decisiones con sus cinco campos
PASA  DEC-2 costos reales -> cada decision dice que descarto y que
      cuesta
PASA  DEC-3 README cita -> el README cita 7 decisiones y enlaza los
      dos documentos
PASA  DEC-4 limitaciones -> 4 origenes declarados, todos en 4
      limitaciones
PASA  DEC-5 limitaciones utiles -> cada limitacion dice efecto,
      decision y riesgo
PASA  DEC-6 README las lista -> el README menciona las 4 limitaciones
PASA  DEC-7 transferencia -> lo que hallo la prueba esta en
      limitaciones.md

7 de 7 comprobaciones cumplidas

== verificar_riesgos
orientacion sin respaldo codigos=fuente_desconocida
orientacion sin respaldo codigos=cifra_sin_respaldo
orientacion sin respaldo codigos=sin_respaldo
orientacion sin respaldo codigos=fuente_desconocida
orientacion sin respaldo codigos=cifra_sin_respaldo
orientacion sin respaldo codigos=sin_respaldo
orientacion sin respaldo codigos=fuente_desconocida
orientacion sin respaldo codigos=cifra_sin_respaldo
orientacion sin respaldo codigos=sin_respaldo
PASA  RIE-1 estructura -> 9 riesgos completos
PASA  RIE-2 residual coherente -> ninguna mitigacion sube ni deja
  igual el riesgo
PASA  RIE-3 evidencia -> 19 evidencias, todas como se declaro
PASA  RIE-4 limitaciones -> 4 limitaciones, cada una cubierta
PASA  RIE-5 supervision -> los riesgos altos que quedan tienen
  supervision
PASA  RIE-6 registro vigente -> registro de la matriz 5a97d834ea72

6 de 6 comprobaciones cumplidas

== verificar_transferencia
PASA  TRA-1 estructura -> 26 observaciones completas
FALLA TRA-2 meta cumplida -> la ultima pasada tuvo 8 preguntas y no
      cumple
PASA  TRA-3 preguntas -> las preguntas de cada pasada coinciden
PASA  TRA-4 arreglos aplicados -> 26 arreglos aparecen donde se dijo
PASA  TRA-5 producto declarado -> lo que es del producto se declara
      como limitacion
PASA  TRA-6 registro vigente -> registro 36fd7db2e24c

5 de 6 comprobaciones cumplidas
```
