"""Soluciones CONVENCIONALES usadas como línea base en los experimentos.

Todas trabajan sobre una lista simple de personas, sin índices.
Sirven para comparar contra AVL, Trie y Heap con las mismas consultas.
"""


class ListaSecuencial:
    def __init__(self, personas):
        self.datos = list(personas)
        self.comparaciones = 0

    def buscar(self, codigo):                       # O(n)
        for p in self.datos:
            self.comparaciones += 1
            if p.codigo == codigo:
                return p
        return None

    def rango(self, a, b):                          # O(n), resultado sin ordenar
        return [p for p in self.datos if a <= p.codigo <= b]

    def prefijo(self, prefijo):                     # O(n·m)
        pre = prefijo.lower()
        return [p for p in self.datos if p.apellidos.lower().startswith(pre)]

    def top_k(self, k):                             # O(n log n) cada vez
        pares = [(p.puntaje, p.codigo) for p in self.datos]
        return merge_sort_desc(pares)[:k]

    def ordenados(self):                            # O(n log n) cada vez
        return merge_sort_desc([(p.codigo, p) for p in self.datos])[::-1]


def merge_sort_desc(a):
    """Merge sort propio (no se permite sorted/sort). Orden descendente."""
    n = len(a)
    if n <= 1:
        return a
    tam = 1
    origen = list(a)
    while tam < n:                                  # versión iterativa
        destino = []
        for ini in range(0, n, 2 * tam):
            i, fin_i = ini, min(ini + tam, n)
            j, fin_j = fin_i, min(ini + 2 * tam, n)
            while i < fin_i and j < fin_j:
                if origen[i][0] >= origen[j][0]:
                    destino.append(origen[i]); i += 1
                else:
                    destino.append(origen[j]); j += 1
            destino.extend(origen[i:fin_i])
            destino.extend(origen[j:fin_j])
        origen = destino
        tam *= 2
    return origen


class NodoABB:
    __slots__ = ("codigo", "izq", "der")

    def __init__(self, codigo):
        self.codigo, self.izq, self.der = codigo, None, None


class ABBSimple:
    """Árbol binario de búsqueda SIN balanceo (solo para el experimento de
    orden de inserción). Inserción iterativa para no desbordar la pila
    cuando el árbol degenera en una lista."""

    def __init__(self):
        self.raiz = None
        self.comparaciones = 0

    def insertar(self, codigo):
        if self.raiz is None:
            self.raiz = NodoABB(codigo)
            return
        nodo = self.raiz
        while True:
            self.comparaciones += 1
            if codigo < nodo.codigo:
                if nodo.izq is None:
                    nodo.izq = NodoABB(codigo); return
                nodo = nodo.izq
            else:
                if nodo.der is None:
                    nodo.der = NodoABB(codigo); return
                nodo = nodo.der

    def altura(self):
        """Altura por niveles (BFS) sin recursión."""
        if self.raiz is None:
            return 0
        nivel, h = [self.raiz], 0
        while nivel:
            h += 1
            siguiente = []
            for n in nivel:
                if n.izq: siguiente.append(n.izq)
                if n.der: siguiente.append(n.der)
            nivel = siguiente
        return h
