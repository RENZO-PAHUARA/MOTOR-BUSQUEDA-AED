"""Trie (árbol de prefijos) sobre los APELLIDOS.

Resuelve:
  RF04 búsqueda por prefijo -> buscar_prefijo("Gar")   O(m·σ + r)
       m = largo del prefijo, σ = hijos revisados por nivel, r = tamaño del subárbol

Idea clave: cada nodo representa una letra; el camino desde la raíz forma
un texto. Todos los apellidos que empiezan con "gar" cuelgan del MISMO nodo,
así que basta bajar 3 niveles y recoger ese subárbol, sin mirar el resto.

Restricción del curso: no se usa dict. Los hijos de cada nodo se guardan en
una lista ordenada alfabéticamente y se buscan recorriéndola. Como solo hay
~30 letras posibles, esa búsqueda es pequeña y acotada.
"""


class NodoTrie:
    __slots__ = ("letra", "hijos", "personas")

    def __init__(self, letra=""):
        self.letra = letra
        self.hijos = []        # lista de NodoTrie ordenada por letra
        self.personas = []     # personas cuyo apellido TERMINA en este nodo


class Trie:
    def __init__(self):
        self.raiz = NodoTrie()
        self.cantidad = 0        # personas almacenadas
        self.nodos = 1
        self.comparaciones = 0

    @staticmethod
    def _clave(texto):
        return texto.lower()     # "García" y "garcía" se tratan igual

    def _buscar_hijo(self, nodo, letra):
        for hijo in nodo.hijos:
            self.comparaciones += 1
            if hijo.letra == letra:
                return hijo
        return None

    def _hijo_o_crear(self, nodo, letra):
        """Busca el hijo; si no existe lo crea en su posición alfabética."""
        i = 0
        while i < len(nodo.hijos) and nodo.hijos[i].letra < letra:
            self.comparaciones += 1
            i += 1
        if i < len(nodo.hijos) and nodo.hijos[i].letra == letra:
            return nodo.hijos[i]
        nuevo = NodoTrie(letra)
        nodo.hijos.insert(i, nuevo)
        self.nodos += 1
        return nuevo

    # ---------------- inserción ----------------
    def insertar(self, persona):
        nodo = self.raiz
        for letra in self._clave(persona.apellidos):
            nodo = self._hijo_o_crear(nodo, letra)
        nodo.personas.append(persona)
        self.cantidad += 1

    # ---------------- búsqueda por prefijo ----------------
    def buscar_prefijo(self, prefijo, limite=None):
        # 1) bajar letra por letra
        nodo = self.raiz
        for letra in self._clave(prefijo):
            nodo = self._buscar_hijo(nodo, letra)
            if nodo is None:
                return []                    # nadie tiene ese prefijo
        # 2) recoger todo el subárbol (DFS) -> sale en orden alfabético
        resultado = []
        self._recolectar(nodo, resultado, limite)
        return resultado

    def _recolectar(self, nodo, resultado, limite):
        if limite is not None and len(resultado) >= limite:
            return
        for p in nodo.personas:
            if limite is not None and len(resultado) >= limite:
                return
            resultado.append(p)
        for hijo in nodo.hijos:
            self._recolectar(hijo, resultado, limite)

    # ---------------- eliminación ----------------
    def eliminar(self, persona):
        """Quita a la persona y poda los nodos que quedan vacíos."""
        camino = [self.raiz]
        nodo = self.raiz
        for letra in self._clave(persona.apellidos):
            nodo = self._buscar_hijo(nodo, letra)
            if nodo is None:
                return False
            camino.append(nodo)
        # quitar la persona de la lista del nodo final
        lista = nodo.personas
        encontrado = False
        for i in range(len(lista)):
            if lista[i].codigo == persona.codigo:
                lista.pop(i)
                self.cantidad -= 1
                encontrado = True
                break
        if not encontrado:
            return False
        # poda: de abajo hacia arriba, borrar nodos sin personas ni hijos
        for k in range(len(camino) - 1, 0, -1):
            hijo = camino[k]
            if hijo.personas or hijo.hijos:
                break
            camino[k - 1].hijos.remove(hijo)
            self.nodos -= 1
        return True
