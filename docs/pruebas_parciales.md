# Plan de pruebas parciales

Cada fila es una pieza de la cadena de Lex Innova que tiene logica propia. La columna Detectado se escribio a partir del resultado real de `verificar_defectos.py` (generar_plan_parciales.py), no de lo esperado.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| triage | relato (texto) | tupla (materia, urgencia, resumen) | ninguno | tests/parciales/test_parcial_triage.py | un texto no juridico queda con urgencia media en lugar de baja | sí |
| buscar_orientaciones | relato (texto) | lista de entradas con fuente y texto | ninguno | tests/parciales/test_parcial_recuperar.py | la clave "fuente" de una entrada del corpus renombrada a "origen" | sí |
| orientar | materia y entradas encontradas | tupla (texto, lista de fuentes) | entradas escritas a mano | tests/parciales/test_parcial_orientar.py | cita todo el corpus aunque no lo haya recuperado | sí |
| registro de casos | materia, urgencia, n de caracteres | fila con caso_id, estado, materia, urgencia, n_caracteres, fecha | carpeta temporal y monkeypatch | tests/parciales/test_parcial_registro.py | la numeracion empieza en CASO-0000 en lugar de CASO-0001 | sí |
| configuracion | variables de entorno | entorno, estado del modelo y clave | monkeypatch con valores falsos | tests/parciales/test_parcial_config.py | pedir la clave sin tenerla ya no falla | sí |
| normalizar y contiene | texto y palabras | texto normalizado; booleano | ninguno | tests/parciales/test_parcial_texto.py | la palabra se busca tambien en medio de otra (iva en activa) | sí |

## Comandos usados

Se ejecutan desde la raiz del repositorio y trabajan sobre una copia, asi que el codigo no se modifica.

```
python verificar_defectos.py servicio/logica.py \
  'materia, urgencia = "otra", "baja"' \
  'materia, urgencia = "otra", "media"' \
  tests/parciales/test_parcial_triage.py

python verificar_defectos.py servicio/logica.py \
  '"fuente": "orientacion_despido_finiquito.md",' \
  '"origen": "orientacion_despido_finiquito.md",' \
  tests/parciales/test_parcial_recuperar.py

python verificar_defectos.py servicio/logica.py \
  '[e["fuente"] for e in encontradas]' \
  '[e["fuente"] for e in CORPUS]' \
  tests/parciales/test_parcial_orientar.py

python verificar_defectos.py servicio/logica.py \
  'caso_id = f"CASO-{len(_leer_registro()) + 1:04d}"' \
  'caso_id = f"CASO-{len(_leer_registro()):04d}"' \
  tests/parciales/test_parcial_registro.py

python verificar_defectos.py servicio/config.py \
  'if not clave:' \
  'if False:' \
  tests/parciales/test_parcial_config.py

python verificar_defectos.py servicio/logica.py \
  'r"\b" + re.escape(p)' \
  're.escape(p)' \
  tests/parciales/test_parcial_texto.py
```
