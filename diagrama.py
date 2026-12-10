"""Dibuja docs/diagrama_arquitectura.png (Bloque 33, seccion 3 de la ficha).

REGLA CLAVE: el nombre propio de cada componente tiene que escribirse igual
en la seccion 3 de la ficha y en el rotulo de su caja. Por eso los rotulos
estan en ETIQUETAS y una prueba automatica los compara con la ficha.
Uso (desde la raiz del repositorio):  python diagrama.py
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

SALIDA = "docs/diagrama_arquitectura.png"

# nombre propio (como aparece en la seccion 3) -> rotulo de la caja
ETIQUETAS = {
    "Gemini": "Gemini (API)",
    "Chroma": "Chroma (vectorstore/)",
    "Orquestación": "Orquestación (LangChain)",
    "LangGraph": "Revisión del abogado (LangGraph)",
    "FastAPI": "Servicio FastAPI",
    "Docker": "Contenedor Docker (frontera)",
    ".env": ".env (clave de API)",
}
ROTULO_USUARIO = "Cliente (persona o empresa)"
ROTULO_REGISTROS = "Registros JSON (trace_id)"

TINTA = "#222222"
GRIS = "#666666"
ACENTO = "#1f6feb"


def caja(ax, cx, cy, ancho, texto, destacada=False):
    alto = 0.9
    ax.add_patch(
        FancyBboxPatch(
            (cx - ancho / 2, cy - alto / 2), ancho, alto,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            linewidth=2.0 if destacada else 1.2,
            edgecolor=ACENTO if destacada else TINTA,
            facecolor="#eaf2ff" if destacada else "white",
        )
    )
    ax.text(cx, cy, texto, ha="center", va="center", fontsize=10.5,
            fontweight="bold" if destacada else "normal", color=TINTA)


def flecha(ax, x0, y0, x1, y1, doble=False):
    ax.annotate(
        "", xy=(x1, y1), xytext=(x0, y0),
        arrowprops=dict(arrowstyle="<|-|>" if doble else "-|>",
                        color=TINTA, lw=1.2, shrinkA=0, shrinkB=0),
    )


def nota(ax, x, y, texto, ha="center"):
    ax.text(x, y, texto, ha=ha, va="center", fontsize=8.8, color=GRIS)


def main():
    fig, ax = plt.subplots(figsize=(16, 8))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 8)
    ax.axis("off")

    ax.text(0.3, 7.6, "Arquitectura de la solución: triage de casos con revisión del abogado",
            fontsize=14, fontweight="bold", color=TINTA, va="center")

    # frontera del contenedor
    ax.add_patch(Rectangle((3.3, 0.5), 7.8, 6.5, fill=False, linestyle="--",
                           linewidth=1.6, edgecolor=ACENTO))
    ax.text(3.45, 6.78, ETIQUETAS["Docker"], fontsize=10, color=ACENTO,
            fontweight="bold", va="center")

    # cajas fuera del contenedor
    caja(ax, 1.5, 6.1, 2.6, "Cliente\n(persona o empresa)")
    caja(ax, 1.5, 4.0, 2.6, ETIQUETAS[".env"])
    caja(ax, 14.4, 4.0, 2.4, ETIQUETAS["Gemini"])
    # cajas dentro del contenedor
    caja(ax, 7.2, 6.1, 3.0, ETIQUETAS["FastAPI"])
    caja(ax, 7.2, 4.0, 3.4, ETIQUETAS["Orquestación"], destacada=True)
    caja(ax, 4.6, 1.7, 2.3, ETIQUETAS["Chroma"])
    caja(ax, 7.2, 1.7, 2.5, ROTULO_REGISTROS)
    caja(ax, 9.8, 1.7, 2.1, "Revisión del abogado\n(LangGraph)")

    # usuario <-> FastAPI
    flecha(ax, 2.8, 6.35, 5.7, 6.35)
    nota(ax, 4.5, 6.55, "relato del caso")
    flecha(ax, 5.7, 5.85, 2.8, 5.85)
    nota(ax, 4.55, 5.5, "respuesta JSON\n(pendiente de abogado)")
    # FastAPI <-> Orquestación
    flecha(ax, 6.9, 5.65, 6.9, 4.45)
    nota(ax, 6.8, 5.05, "relato", ha="right")
    flecha(ax, 7.5, 4.45, 7.5, 5.65)
    nota(ax, 7.6, 5.05, "caso ordenado", ha="left")
    # .env -> Orquestación (cruza la frontera)
    flecha(ax, 2.8, 4.0, 5.5, 4.0)
    nota(ax, 4.4, 4.0, "clave por variable\nde entorno")
    ax.texts[-1].set_bbox(dict(facecolor="white", edgecolor="none", pad=1.5))
    # Orquestación <-> Gemini
    flecha(ax, 8.9, 4.25, 13.1, 4.25)
    nota(ax, 12.0, 4.7, "relato y\norientaciones")
    flecha(ax, 13.1, 3.75, 8.9, 3.75)
    nota(ax, 12.0, 3.3, "triage y\norientación")
    # Orquestación <-> Chroma
    flecha(ax, 6.0, 3.55, 4.8, 2.15, doble=True)
    nota(ax, 4.35, 3.0, "consulta y\norientaciones con fuente")
    nota(ax, 4.6, 1.0, "índice montado como volumen")
    # Orquestación -> Registros
    flecha(ax, 7.2, 3.55, 7.2, 2.15)
    nota(ax, 7.1, 2.6, "eventos sin\ntexto crudo", ha="right")
    # Orquestación <-> Aprobación humana
    flecha(ax, 8.2, 3.55, 9.6, 2.15, doble=True)
    nota(ax, 9.05, 3.05, "caso pendiente\n(fase siguiente)", ha="left")

    nota(ax, 14.4, 2.9, "fuera del contenedor:\nel modelo se usa por API")

    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    fig.savefig(SALIDA, dpi=130, bbox_inches="tight", facecolor="white")
    print("Diagrama guardado en", SALIDA)


if __name__ == "__main__":
    main()
