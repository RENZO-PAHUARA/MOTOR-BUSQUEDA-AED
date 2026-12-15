"""Genera los gráficos PNG a partir de los CSV de resultados/.

Uso: python experimentos/graficos.py
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RAIZ, "resultados")
AZUL, NARANJA, AQUA, AMARILLO = "#257de0", "#f47230", "#00b894", "#f2a600"
TEXTO, TEXTO2 = "#191919", "#666666"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#cccccc",
    "axes.labelcolor": TEXTO, "xtick.color": TEXTO2, "ytick.color": TEXTO2,
    "axes.grid": True, "grid.color": "#eeeeee", "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "lines.linewidth": 2, "lines.markersize": 7, "legend.frameon": False,
})


def leer(nombre):
    with open(os.path.join(RES, nombre), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def guardar(fig, nombre):
    fig.tight_layout()
    fig.savefig(os.path.join(RES, nombre), dpi=160)
    plt.close(fig)
    print("  ->", nombre)


def eje_n(ax):
    ax.set_xscale("log")
    ax.set_xlabel("Cantidad de registros (n, escala log)")


def construccion():
    f = leer("construccion.csv")
    n = [int(r["n"]) for r in f]
    fig, ax = plt.subplots(figsize=(7, 4))
    for col, nom, color, mk in (("avl_s", "AVL", AZUL, "o"), ("trie_s", "Trie", NARANJA, "s"),
                                ("heap_s", "Heap (heapify)", AQUA, "^"),
                                ("lectura_s", "Lectura CSV", AMARILLO, "D")):
        ax.plot(n, [float(r[col]) for r in f], marker=mk, color=color, label=nom)
    eje_n(ax)
    ax.set_yscale("log")
    ax.set_ylabel("Tiempo (s, escala log)")
    ax.set_title("Tiempo de construcción de cada estructura", loc="left")
    ax.legend()
    guardar(fig, "g1_construccion.png")


def busqueda():
    f = leer("busquedas.csv")
    fig, axs = plt.subplots(1, 2, figsize=(10, 4))
    for ax, tipo in zip(axs, ("existente", "inexistente")):
        filas = [r for r in f if r["tipo"] == tipo]
        n = [int(r["n"]) for r in filas]
        ax.plot(n, [float(r["avl_us"]) for r in filas], marker="o", color=AZUL, label="AVL")
        ax.plot(n, [float(r["secuencial_us"]) for r in filas], marker="s", color=NARANJA,
                label="Secuencial")
        eje_n(ax)
        ax.set_yscale("log")
        ax.set_ylabel("Tiempo por búsqueda (µs, log)")
        ax.set_title(f"Búsqueda exacta: código {tipo}", loc="left")
        ax.legend()
    guardar(fig, "g2_busqueda_exacta.png")


def comparaciones():
    f = leer("busquedas.csv")
    c = leer("construccion.csv")
    filas = [r for r in f if r["tipo"] == "existente"]
    n = [int(r["n"]) for r in filas]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(n, [float(r["comp_avl"]) for r in filas], marker="o", color=AZUL,
            label="Comparaciones promedio AVL")
    ax.plot(n, [int(r["altura_avl"]) for r in c], marker="s", color=NARANJA,
            label="Altura del AVL")
    ax.plot(n, [float(r["log2n"]) for r in c], marker="^", color=AQUA, linestyle="--",
            label="log2(n)")
    eje_n(ax)
    ax.set_ylabel("Cantidad")
    ax.set_title("Comparaciones por búsqueda frente a log2(n)", loc="left")
    ax.legend()
    guardar(fig, "g3_comparaciones.png")


def comparativas():
    f = leer("comparativas.csv")
    ops = []
    for r in f:
        if r["operacion"] not in ops:
            ops.append(r["operacion"])
    fig, axs = plt.subplots(2, 3, figsize=(12, 7))
    axs = [a for fila in axs for a in fila]
    for ax, op in zip(axs, ops):
        filas = [r for r in f if r["operacion"] == op]
        n = [int(r["n"]) for r in filas]
        ax.plot(n, [float(r["indice_ms"]) for r in filas], marker="o", color=AZUL,
                label="Con estructura")
        ax.plot(n, [float(r["convencional_ms"]) for r in filas], marker="s", color=NARANJA,
                label="Convencional")
        eje_n(ax)
        ax.set_yscale("log")
        ax.set_ylabel("ms (log)")
        ax.set_title(op, loc="left", fontsize=9.5)
        ax.legend(fontsize=8)
    axs[-1].axis("off")
    guardar(fig, "g4_comparativas.png")


def memoria():
    f = leer("memoria.csv")
    n = [int(r["n"]) for r in f]
    fig, ax = plt.subplots(figsize=(7, 4))
    for col, nom, color, mk in (("personas_mb", "Objetos Persona", AMARILLO, "D"),
                                ("avl_mb", "Nodos AVL", AZUL, "o"),
                                ("trie_mb", "Trie", NARANJA, "s"),
                                ("heap_mb", "Heap", AQUA, "^")):
        ax.plot(n, [float(r[col]) for r in f], marker=mk, color=color, label=nom)
    eje_n(ax)
    ax.set_yscale("log")
    ax.set_ylabel("Memoria (MB, log)")
    ax.set_title("Memoria de cada estructura", loc="left")
    ax.legend()
    guardar(fig, "g5_memoria.png")


def orden():
    f = [r for r in leer("orden_insercion.csv") if r["abb_altura"] != ""]
    fig, ax = plt.subplots(figsize=(7, 4))
    for orden_, color_abb, mk in (("aleatorio", AQUA, "^"), ("ascendente", NARANJA, "s")):
        filas = [r for r in f if r["orden"] == orden_]
        n = [int(r["n"]) for r in filas]
        ax.plot(n, [int(r["abb_altura"]) for r in filas], marker=mk, color=color_abb,
                label=f"ABB sin balanceo, orden {orden_}")
    filas = [r for r in f if r["orden"] == "ascendente"]
    ax.plot([int(r["n"]) for r in filas], [int(r["avl_altura"]) for r in filas],
            marker="o", color=AZUL, label="AVL, orden ascendente")
    ax.set_xlabel("Cantidad de registros (n)")
    ax.set_yscale("log")
    ax.set_ylabel("Altura del árbol (log)")
    ax.set_title("Efecto del orden de inserción en la altura", loc="left")
    ax.legend()
    guardar(fig, "g6_orden_insercion.png")


if __name__ == "__main__":
    construccion()
    busqueda()
    comparaciones()
    comparativas()
    memoria()
    orden()
