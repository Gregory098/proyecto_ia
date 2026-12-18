"""Ejecuta un defecto por componente con verificar_defectos.py y escribe
docs/pruebas_parciales.md con lo que REALMENTE paso (si/no en 'Detectado').

Uso, desde la raiz del repositorio:
    python generar_plan_parciales.py
"""
import contextlib
import io
from pathlib import Path

import verificar_defectos

SALIDA = Path("docs/pruebas_parciales.md")

# (componente, entrada, salida, doble, archivo de pruebas, archivo a romper,
#  texto actual, texto nuevo, descripcion del defecto)
COMPONENTES = [
    ("triage", "relato (texto)",
     "tupla (materia, urgencia, resumen)", "ninguno",
     "tests/parciales/test_parcial_triage.py", "servicio/logica.py",
     'materia, urgencia = "otra", "baja"',
     'materia, urgencia = "otra", "media"',
     "un texto no juridico queda con urgencia media en lugar de baja"),
    ("buscar_orientaciones", "relato (texto)",
     "lista de entradas con fuente y texto", "ninguno",
     "tests/parciales/test_parcial_recuperar.py", "servicio/logica.py",
     '"fuente": "orientacion_despido_finiquito.md",',
     '"origen": "orientacion_despido_finiquito.md",',
     'la clave "fuente" de una entrada del corpus renombrada a "origen"'),
    ("orientar", "materia y entradas encontradas",
     "tupla (texto, lista de fuentes)", "entradas escritas a mano",
     "tests/parciales/test_parcial_orientar.py", "servicio/logica.py",
     '[e["fuente"] for e in encontradas]',
     '[e["fuente"] for e in CORPUS]',
     "cita todo el corpus aunque no lo haya recuperado"),
    ("registro de casos", "materia, urgencia, n de caracteres",
     "fila con caso_id, estado, materia, urgencia, n_caracteres, fecha",
     "carpeta temporal y monkeypatch",
     "tests/parciales/test_parcial_registro.py", "servicio/logica.py",
     'caso_id = f"CASO-{len(_leer_registro()) + 1:04d}"',
     'caso_id = f"CASO-{len(_leer_registro()):04d}"',
     "la numeracion empieza en CASO-0000 en lugar de CASO-0001"),
    ("configuracion", "variables de entorno",
     "entorno, estado del modelo y clave", "monkeypatch con valores falsos",
     "tests/parciales/test_parcial_config.py", "servicio/config.py",
     "if not clave:", "if False:",
     "pedir la clave sin tenerla ya no falla"),
    ("normalizar y contiene", "texto y palabras",
     "texto normalizado; booleano", "ninguno",
     "tests/parciales/test_parcial_texto.py", "servicio/logica.py",
     'r"\\b" + re.escape(p)', "re.escape(p)",
     "la palabra se busca tambien en medio de otra (iva en activa)"),
]


def main():
    filas, comandos = [], []
    for (comp, ent, sal, doble, prueba, archivo, viejo, nuevo,
         defecto) in COMPONENTES:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            codigo = verificar_defectos.main(archivo, viejo, nuevo, prueba)
        print(f"--- {comp} ---")
        print(buffer.getvalue().rstrip())
        detectado = "sí" if codigo == 0 else "no"
        filas.append(
            f"| {comp} | {ent} | {sal} | {doble} | {prueba} | {defecto} "
            f"| {detectado} |"
        )
        comandos.append(
            f"python verificar_defectos.py {archivo} \\\n"
            f"  '{viejo}' \\\n  '{nuevo}' \\\n  {prueba}"
        )
    texto = (
        "# Plan de pruebas parciales\n\n"
        "Cada fila es una pieza de la cadena de Lex Innova que tiene logica "
        "propia. La columna Detectado se escribio a partir del resultado "
        "real de `verificar_defectos.py` (generar_plan_parciales.py), no de "
        "lo esperado.\n\n"
        "| Componente | Entrada | Salida | Doble | Archivo "
        "| Defecto introducido | Detectado |\n"
        "|---|---|---|---|---|---|---|\n"
        + "\n".join(filas)
        + "\n\n## Comandos usados\n\n"
        "Se ejecutan desde la raiz del repositorio y trabajan sobre una "
        "copia, asi que el codigo no se modifica.\n\n```\n"
        + "\n\n".join(comandos)
        + "\n```\n"
    )
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"\nPlan escrito en {SALIDA}")


if __name__ == "__main__":
    main()
