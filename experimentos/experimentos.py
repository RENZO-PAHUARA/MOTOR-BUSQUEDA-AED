"""Evaluación experimental (escenarios E01-E05) y comparación con soluciones
convencionales. Escribe tablas CSV en resultados/.

Uso (desde la carpeta del proyecto):
    python experimentos/experimentos.py            # completo (~10 min)
    python experimentos/experimentos.py --rapido   # solo 1 000 y 10 000

Condiciones: mismas consultas para ambas soluciones, R repeticiones y se
reporta el PROMEDIO. Se separan: lectura del CSV, construcción de índices
y ejecución de consultas.
"""
import csv
import gc
import math
import os
import random
import sys
import time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "experimentos"))

from generador import generar                                   # noqa: E402
from persona import Persona                                     # noqa: E402
from sistema import MotorBusqueda                               # noqa: E402
from estructuras import ArbolAVL                                # noqa: E402
from convencional import ListaSecuencial, ABBSimple             # noqa: E402

R = 3                      # repeticiones por medición
Q = 100                    # consultas de búsqueda exacta (existentes e inexistentes)
ANCHO_RANGO = 300          # ≈100 resultados (densidad de códigos = 1/3)
PREFIJOS = ["Gar", "Qui", "Hua", "Pa", "Sot", "Mam", "Ccar", "Yup"]
RES = os.path.join(RAIZ, "resultados")


def cronometrar(funcion, repeticiones=R):
    """Promedio en segundos de 'repeticiones' ejecuciones."""
    total = 0.0
    for _ in range(repeticiones):
        gc.collect()
        t0 = time.perf_counter()
        funcion()
        total += time.perf_counter() - t0
    return total / repeticiones


def guardar(nombre, filas):
    ruta = os.path.join(RES, nombre)
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    print("  ->", ruta)


# ---------------------------------------------------------------- memoria
def memoria_estructuras(m):
    """Tamaño de los CONTENEDORES de cada estructura (sys.getsizeof).
    No se cuentan los objetos Persona porque son compartidos."""
    sz = sys.getsizeof
    avl = 0
    pila = [m.avl.raiz] if m.avl.raiz else []
    while pila:
        n = pila.pop()
        avl += sz(n)
        if n.izq: pila.append(n.izq)
        if n.der: pila.append(n.der)
    trie = 0
    pila = [m.trie.raiz]
    while pila:
        n = pila.pop()
        trie += sz(n) + sz(n.hijos) + sz(n.personas)
        pila.extend(n.hijos)
    heap = sz(m.heap.datos) + sum(sz(t) for t in m.heap.datos)
    personas = 0
    for p in m.avl.recorrido():
        personas += sz(p)
    mb = 1024 * 1024
    return personas / mb, avl / mb, trie / mb, heap / mb


# ---------------------------------------------------------------- escenario
def escenario(nombre, n, filas_c, filas_b, filas_cmp, filas_mem):
    print(f"\n=== {nombre}: {n} registros ===")
    ruta = os.path.join(RAIZ, "datos", f"exp_{n}.csv")
    generar(n, ruta, semilla=n)
    rnd = random.Random(2026)

    # --- construcción (lectura + índices), promedio de R ---
    acum = {}
    for _ in range(R):
        gc.collect()
        m = MotorBusqueda()
        m.cargar(ruta)
        for k, v in m.tiempos.items():
            acum[k] = acum.get(k, 0) + v / R
    filas_c.append({"escenario": nombre, "n": n,
                    "lectura_s": acum["lectura CSV"],
                    "avl_s": acum["construcción AVL"],
                    "trie_s": acum["construcción Trie"],
                    "heap_s": acum["construcción Heap"],
                    "altura_avl": m.avl.altura(),
                    "log2n": math.log2(n),
                    "nodos_trie": m.trie.nodos})
    personas = m.avl.recorrido()
    lista = ListaSecuencial(personas)
    pm, ma, mt, mh = memoria_estructuras(m)
    filas_mem.append({"escenario": nombre, "n": n, "personas_mb": pm,
                      "avl_mb": ma, "trie_mb": mt, "heap_mb": mh})

    # --- consultas comunes para ambas soluciones ---
    existe = [False] * (3 * n)
    for p in personas:
        existe[p.codigo - 100000] = True
    existentes = [personas[rnd.randrange(n)].codigo for _ in range(Q)]
    inexistentes = []
    while len(inexistentes) < Q:
        c = rnd.randrange(100000, 100000 + 3 * n)
        if not existe[c - 100000]:
            inexistentes.append(c)
    rangos = []
    for _ in range(20):
        a = rnd.randrange(100000, 100000 + 3 * n - ANCHO_RANGO)
        rangos.append((a, a + ANCHO_RANGO))

    # --- búsqueda exacta: tiempo y comparaciones ---
    for tipo, consultas in (("existente", existentes), ("inexistente", inexistentes)):
        m.avl.comparaciones = 0
        t_avl = cronometrar(lambda: [m.avl.buscar(c) for c in consultas]) / Q
        comp_avl = m.avl.comparaciones / (R * Q)
        lista.comparaciones = 0
        t_seq = cronometrar(lambda: [lista.buscar(c) for c in consultas]) / Q
        comp_seq = lista.comparaciones / (R * Q)
        filas_b.append({"escenario": nombre, "n": n, "tipo": tipo,
                        "avl_us": t_avl * 1e6, "secuencial_us": t_seq * 1e6,
                        "comp_avl": comp_avl, "comp_secuencial": comp_seq})

    def fila(op, t_ind, t_conv, resultados):
        filas_cmp.append({"escenario": nombre, "n": n, "operacion": op,
                          "indice_ms": t_ind * 1000, "convencional_ms": t_conv * 1000,
                          "aceleracion": t_conv / t_ind if t_ind else 0,
                          "resultados_prom": resultados})

    # --- RF03 rango ---
    t1 = cronometrar(lambda: [m.avl.rango(a, b) for a, b in rangos]) / len(rangos)
    t2 = cronometrar(lambda: [lista.rango(a, b) for a, b in rangos]) / len(rangos)
    tot = sum(len(m.avl.rango(a, b)) for a, b in rangos) / len(rangos)
    fila("rango (AVL vs secuencial)", t1, t2, tot)

    # --- RF04 prefijo ---
    t1 = cronometrar(lambda: [m.trie.buscar_prefijo(p) for p in PREFIJOS]) / len(PREFIJOS)
    t2 = cronometrar(lambda: [lista.prefijo(p) for p in PREFIJOS]) / len(PREFIJOS)
    tot = sum(len(m.trie.buscar_prefijo(p)) for p in PREFIJOS) / len(PREFIJOS)
    fila("prefijo (Trie vs secuencial)", t1, t2, tot)

    # --- RF05 top K ---
    for k in (10, 100):
        t1 = cronometrar(lambda: m.mejores(k))
        t2 = cronometrar(lambda: lista.top_k(k))
        fila(f"top {k} (Heap vs merge sort)", t1, t2, k)

    # --- RF06 recorrido ordenado completo ---
    t1 = cronometrar(lambda: m.avl.recorrido())
    t2 = cronometrar(lambda: lista.ordenados())
    fila("orden completo (AVL inorden vs merge sort)", t1, t2, n)

    # --- RF07 / RF09 inserción y eliminación en el sistema integrado ---
    nuevos = [Persona(-(i + 1), "Nuevo", "Prueba Uno", 30, "Lima",
                      rnd.randint(0, 1000)) for i in range(500)]
    gc.collect()
    t0 = time.perf_counter()
    for p in nuevos:
        m.insertar(p)
    t_ins = (time.perf_counter() - t0) / len(nuevos)
    t0 = time.perf_counter()
    for p in nuevos:
        m.eliminar(p.codigo)
    t_del = (time.perf_counter() - t0) / len(nuevos)
    filas_b.append({"escenario": nombre, "n": n, "tipo": "insercion (3 estructuras)",
                    "avl_us": t_ins * 1e6, "secuencial_us": "", "comp_avl": "",
                    "comp_secuencial": ""})
    filas_b.append({"escenario": nombre, "n": n, "tipo": "eliminacion (3 estructuras)",
                    "avl_us": t_del * 1e6, "secuencial_us": "", "comp_avl": "",
                    "comp_secuencial": ""})
    os.remove(ruta)                 # no se guardan los CSV grandes
    print("  listo")


# ---------------------------------------------------------------- orden de inserción
def orden_insercion(filas):
    print("\n=== Orden de inserción ===")
    for n in (1000, 2000, 4000, 8000, 100000):
        base = list(range(1, n + 1))
        rnd = random.Random(n)
        azar = list(base)
        rnd.shuffle(azar)
        ordenes = {"aleatorio": azar, "ascendente": base, "descendente": base[::-1]}
        for nombre, codigos in ordenes.items():
            gente = [Persona(c, "A", "B", 1, "C", 0) for c in codigos]
            t = ArbolAVL()
            gc.collect()
            t0 = time.perf_counter()
            for p in gente:
                t.insertar(p)
            t_avl = time.perf_counter() - t0
            fila = {"n": n, "orden": nombre, "avl_s": t_avl, "avl_altura": t.altura(),
                    "avl_comparaciones": t.comparaciones, "avl_rotaciones": t.rotaciones,
                    "abb_s": "", "abb_altura": "", "abb_comparaciones": ""}
            if n <= 8000:                     # el ABB degenerado es O(n^2)
                a = ABBSimple()
                t0 = time.perf_counter()
                for c in codigos:
                    a.insertar(c)
                fila.update({"abb_s": time.perf_counter() - t0,
                             "abb_altura": a.altura(),
                             "abb_comparaciones": a.comparaciones})
            filas.append(fila)
        print("  n =", n)


def main():
    os.makedirs(RES, exist_ok=True)
    tamanos = [("E01", 1000), ("E02", 10000), ("E03", 100000),
               ("E04", 500000), ("E05", 1000000)]
    if "--rapido" in sys.argv:
        tamanos = tamanos[:2]
    filas_c, filas_b, filas_cmp, filas_mem, filas_o = [], [], [], [], []
    for nombre, n in tamanos:
        escenario(nombre, n, filas_c, filas_b, filas_cmp, filas_mem)
        # se guarda tras cada escenario por si se interrumpe
        guardar("construccion.csv", filas_c)
        guardar("busquedas.csv", filas_b)
        guardar("comparativas.csv", filas_cmp)
        guardar("memoria.csv", filas_mem)
    orden_insercion(filas_o)
    guardar("orden_insercion.csv", filas_o)


if __name__ == "__main__":
    main()
