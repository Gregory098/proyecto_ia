"""Interfaz minima de Lex Innova: un formulario para ingresar un caso.

La pagina envia el relato a este servicio (/enviar) y este lo reenvia a la
API (POST /casos), devolviendo tal cual lo que la API contesto, errores
incluidos. No guarda ni registra el texto del relato.
"""
import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.environ.get("API_URL", "http://api:8000")
LIMITE_CUERPO = 20_000  # bytes; el relato admite 5000 caracteres
app = FastAPI(title="Interfaz de Lex Innova")

PAGINA = """<!doctype html>
<html lang="es">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lex Innova - Ingreso de caso</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 720px; margin: 2rem auto; padding: 0 1rem; color: #1f2933; }
  h1 { font-size: 1.5rem; margin-bottom: .25rem; }
  .aviso { background: #fff8e1; border-left: 4px solid #f0b429; padding: .6rem .9rem; margin: 1rem 0; font-size: .92rem; }
  label { display: block; font-weight: 600; margin: 1rem 0 .3rem; }
  textarea, select { width: 100%; box-sizing: border-box; padding: .6rem; font: inherit; border: 1px solid #9aa5b1; border-radius: 6px; }
  textarea { min-height: 9rem; }
  button { margin-top: 1rem; padding: .65rem 1.2rem; font: inherit; font-weight: 600; background: #1f4e79; color: #fff; border: 0; border-radius: 6px; cursor: pointer; }
  button:disabled { opacity: .6; cursor: wait; }
  #resultado { margin-top: 1.5rem; }
  .tarjeta { border: 1px solid #cbd2d9; border-radius: 8px; padding: 1rem 1.2rem; }
  .error { border-color: #d64545; background: #fdeaea; }
  dt { font-weight: 600; margin-top: .7rem; }
  dd { margin: .15rem 0 0 0; }
  .estado { display: inline-block; background: #e3f0fb; padding: .15rem .6rem; border-radius: 99px; font-size: .85rem; }
</style>
<h1>Lex Innova: cu&eacute;ntanos tu caso</h1>
<p>Escribe tu situaci&oacute;n con tus palabras. La IA la ordena y un abogado la revisa antes de cualquier respuesta definitiva.</p>
<div class="aviso">Demostraci&oacute;n con datos ficticios. No escribas datos personales reales (nombres, RUT, direcciones).</div>
<form id="f">
  <label for="relato">Relato del caso</label>
  <textarea id="relato" name="relato" maxlength="5000" placeholder="Ej.: Me despidieron sin pagarme el finiquito..."></textarea>
  <label for="tipo">Soy</label>
  <select id="tipo" name="tipo_cliente">
    <option value="persona">Una persona</option>
    <option value="empresa">Una empresa</option>
  </select>
  <button id="b" type="submit">Enviar caso</button>
</form>
<div id="resultado" aria-live="polite"></div>
<script>
const $ = (id) => document.getElementById(id);
function fila(dl, titulo, valor) {
  const dt = document.createElement("dt"); dt.textContent = titulo;
  const dd = document.createElement("dd"); dd.textContent = valor;
  dl.append(dt, dd);
}
function mostrar(estadoHttp, datos) {
  const caja = $("resultado"); caja.replaceChildren();
  const t = document.createElement("div"); t.className = "tarjeta";
  const dl = document.createElement("dl");
  if (estadoHttp >= 400) {
    t.classList.add("error");
    fila(dl, "No se pudo registrar el caso", datos.mensaje || "Error " + estadoHttp);
    (datos.campos || []).forEach((c) => fila(dl, "Campo: " + c.campo, c.problema));
  } else {
    fila(dl, "Caso", datos.caso_id);
    fila(dl, "Materia", datos.materia);
    fila(dl, "Urgencia", datos.urgencia);
    fila(dl, "Resumen", datos.resumen);
    fila(dl, "Orientación provisoria", datos.orientacion_provisoria);
    fila(dl, "Fuentes", (datos.fuentes || []).join(", ") || "(sin fuente en el corpus)");
    fila(dl, "Advertencia", datos.advertencia);
    fila(dl, "Estado", datos.estado);
  }
  t.append(dl); caja.append(t);
}
$("f").addEventListener("submit", async (e) => {
  e.preventDefault();
  $("b").disabled = true;
  try {
    const r = await fetch("/enviar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ relato: $("relato").value, tipo_cliente: $("tipo").value }),
    });
    mostrar(r.status, await r.json());
  } catch (err) {
    mostrar(502, { mensaje: "No se pudo contactar al servicio." });
  } finally { $("b").disabled = false; }
});
</script>
</html>"""


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


@app.post("/enviar")
async def enviar(request: Request):
    cuerpo = await request.body()
    if len(cuerpo) > LIMITE_CUERPO:
        return JSONResponse(
            status_code=413,
            content={"codigo": "cuerpo_muy_grande", "mensaje": "El texto enviado es demasiado largo.", "campos": None},
        )
    pedido = urllib.request.Request(
        API_URL + "/casos",
        data=cuerpo,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(pedido, timeout=10) as respuesta:
            return JSONResponse(status_code=respuesta.status, content=json.loads(respuesta.read()))
    except urllib.error.HTTPError as error:
        # La API respondio con un error (p. ej. 422): se transmite sin cambios.
        try:
            contenido = json.loads(error.read())
        except ValueError:
            contenido = {"codigo": "error_api", "mensaje": "La API respondio con un error.", "campos": None}
        return JSONResponse(status_code=error.code, content=contenido)
    except (urllib.error.URLError, TimeoutError, OSError):
        return JSONResponse(
            status_code=502,
            content={"codigo": "api_no_disponible", "mensaje": "No se pudo contactar a la API.", "campos": None},
        )
