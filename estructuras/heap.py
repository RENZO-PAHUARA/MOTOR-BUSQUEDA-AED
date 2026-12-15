"""Montículo máximo (Max-Heap) por PUNTAJE.

Resuelve:
  RF05 los K mejores puntajes -> top_k(k)   O(K log n), sin ordenar todo

Idea clave: es un árbol binario completo guardado en un arreglo.
  padre(i) = (i-1)//2    hijo_izq(i) = 2i+1    hijo_der(i) = 2i+2
La única regla: cada padre es >= que sus hijos, así el máximo está en [0].

Cada elemento es una tupla (puntaje, codigo). A igual puntaje gana el
código mayor (Python compara tuplas campo por campo).

Eliminación perezosa (lazy deletion): cuando una persona se borra o cambia
su puntaje NO se busca su tupla dentro del heap (eso costaría O(n)).
La tupla vieja queda como "obsoleta" y se descarta cuando aparece en top_k.
"""


class MaxHeap:
    def __init__(self):
        self.datos = []          # lista usada como arreglo indexado
        self.comparaciones = 0
        self.obsoletos = 0       # tuplas viejas que aún están dentro

    def __len__(self):
        return len(self.datos)

    def _mayor(self, i, j):
        self.comparaciones += 1
        return self.datos[i] > self.datos[j]

    def _intercambiar(self, i, j):
        self.datos[i], self.datos[j] = self.datos[j], self.datos[i]

    def _subir(self, i):
        while i > 0:
            padre = (i - 1) // 2
            if self._mayor(i, padre):
                self._intercambiar(i, padre)
                i = padre
            else:
                break

    def _bajar(self, i):
        n = len(self.datos)
        while True:
            izq, der, mayor = 2 * i + 1, 2 * i + 2, i
            if izq < n and self._mayor(izq, mayor):
                mayor = izq
            if der < n and self._mayor(der, mayor):
                mayor = der
            if mayor == i:
                return
            self._intercambiar(i, mayor)
            i = mayor

    # ---------------- operaciones básicas ----------------
    def insertar(self, puntaje, codigo):
        """Se agrega al final y 'sube' mientras sea mayor que su padre."""
        self.datos.append((puntaje, codigo))
        self._subir(len(self.datos) - 1)

    def extraer_max(self):
        """Saca la raíz, pone el último en su lugar y lo 'hunde'."""
        if not self.datos:
            return None
        maximo = self.datos[0]
        ultimo = self.datos.pop()
        if self.datos:
            self.datos[0] = ultimo
            self._bajar(0)
        return maximo

    def construir(self, pares):
        """Heapify de Floyd: O(n). Hunde cada nodo interno desde el último."""
        self.datos = list(pares)
        self.obsoletos = 0
        for i in range(len(self.datos) // 2 - 1, -1, -1):
            self._bajar(i)

    # ---------------- RF05 ----------------
    def top_k(self, k, es_valido):
        """Extrae hasta tener K tuplas válidas y luego las vuelve a insertar.
        es_valido(puntaje, codigo) lo provee el sistema (consulta el AVL).
        Las tuplas obsoletas se descartan para siempre (limpieza)."""
        validos = []
        while len(validos) < k and self.datos:
            p, c = self.extraer_max()
            repetido = False
            for (_, c2) in validos:          # K es pequeño: revisión lineal
                if c2 == c:
                    repetido = True
                    break
            if not repetido and es_valido(p, c):
                validos.append((p, c))
            else:
                self.obsoletos -= 1          # basura eliminada
        for p, c in validos:                 # devolverlos al heap
            self.insertar(p, c)
        return validos
