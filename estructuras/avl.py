"""Árbol AVL ordenado por CÓDIGO.

Resuelve:
  RF02 búsqueda exacta     -> buscar(codigo)          O(log n)
  RF03 búsqueda por rango  -> rango(a, b)             O(log n + k)
  RF06 recorrido ordenado  -> recorrido(ascendente)   O(n)
  RF07/08/09 insertar / eliminar con rebalanceo       O(log n)

Idea clave: es un árbol binario de búsqueda (izquierda < nodo < derecha)
que después de cada inserción o eliminación revisa el "factor de balance"
(altura izquierda - altura derecha). Si llega a +2 o -2 aplica rotaciones,
así la altura nunca pasa de ~1.44·log2(n) y nunca se vuelve una lista.
"""


class NodoAVL:
    __slots__ = ("persona", "izq", "der", "altura")

    def __init__(self, persona):
        self.persona = persona   # el registro completo vive aquí
        self.izq = None
        self.der = None
        self.altura = 1          # una hoja tiene altura 1


class ArbolAVL:
    def __init__(self):
        self.raiz = None
        self.cantidad = 0
        self.comparaciones = 0   # contador para RF10
        self.rotaciones = 0

    # ---------------- utilidades ----------------
    def _altura(self, nodo):
        return nodo.altura if nodo else 0

    def _actualizar_altura(self, nodo):
        hi = self._altura(nodo.izq)
        hd = self._altura(nodo.der)
        nodo.altura = 1 + (hi if hi > hd else hd)

    def _balance(self, nodo):
        return self._altura(nodo.izq) - self._altura(nodo.der)

    #       y                x
    #      / \              / \
    #     x   C    --->    A   y
    #    / \                  / \
    #   A   B                B   C
    def _rotar_derecha(self, y):
        x = y.izq
        y.izq = x.der
        x.der = y
        self._actualizar_altura(y)
        self._actualizar_altura(x)
        self.rotaciones += 1
        return x

    #     x                    y
    #    / \                  / \
    #   A   y      --->      x   C
    #      / \              / \
    #     B   C            A   B
    def _rotar_izquierda(self, x):
        y = x.der
        x.der = y.izq
        y.izq = x
        self._actualizar_altura(x)
        self._actualizar_altura(y)
        self.rotaciones += 1
        return y

    def _rebalancear(self, nodo):
        """Aplica uno de los 4 casos: LL, RR, LR, RL."""
        self._actualizar_altura(nodo)
        b = self._balance(nodo)
        if b > 1:                                  # cargado a la izquierda
            if self._balance(nodo.izq) < 0:        # caso LR
                nodo.izq = self._rotar_izquierda(nodo.izq)
            return self._rotar_derecha(nodo)       # caso LL
        if b < -1:                                 # cargado a la derecha
            if self._balance(nodo.der) > 0:        # caso RL
                nodo.der = self._rotar_derecha(nodo.der)
            return self._rotar_izquierda(nodo)     # caso RR
        return nodo

    # ---------------- inserción ----------------
    def insertar(self, persona):
        """Devuelve True si se insertó, False si el código ya existía."""
        self._insertado = False
        self.raiz = self._insertar(self.raiz, persona)
        if self._insertado:
            self.cantidad += 1
        return self._insertado

    def _insertar(self, nodo, persona):
        if nodo is None:
            self._insertado = True
            return NodoAVL(persona)
        self.comparaciones += 1
        if persona.codigo < nodo.persona.codigo:
            nodo.izq = self._insertar(nodo.izq, persona)
        elif persona.codigo > nodo.persona.codigo:
            nodo.der = self._insertar(nodo.der, persona)
        else:
            return nodo            # duplicado: no se inserta
        return self._rebalancear(nodo)

    # ---------------- búsqueda exacta ----------------
    def buscar(self, codigo):
        """Baja por un solo camino: a lo más 'altura' comparaciones."""
        nodo = self.raiz
        while nodo is not None:
            self.comparaciones += 1
            if codigo == nodo.persona.codigo:
                return nodo.persona
            nodo = nodo.izq if codigo < nodo.persona.codigo else nodo.der
        return None

    # ---------------- eliminación ----------------
    def eliminar(self, codigo):
        """Devuelve la persona eliminada o None si no existía."""
        self._eliminado = None
        self.raiz = self._eliminar(self.raiz, codigo)
        if self._eliminado is not None:
            self.cantidad -= 1
        return self._eliminado

    def _eliminar(self, nodo, codigo):
        if nodo is None:
            return None
        self.comparaciones += 1
        if codigo < nodo.persona.codigo:
            nodo.izq = self._eliminar(nodo.izq, codigo)
        elif codigo > nodo.persona.codigo:
            nodo.der = self._eliminar(nodo.der, codigo)
        else:
            if self._eliminado is None:
                self._eliminado = nodo.persona
            # Caso 1 y 2: 0 o 1 hijo -> se reemplaza por el hijo
            if nodo.izq is None:
                return nodo.der
            if nodo.der is None:
                return nodo.izq
            # Caso 3: 2 hijos -> se copia el sucesor (mínimo del subárbol
            # derecho) y luego se elimina ese sucesor del subárbol derecho
            sucesor = nodo.der
            while sucesor.izq is not None:
                sucesor = sucesor.izq
            nodo.persona = sucesor.persona
            nodo.der = self._eliminar(nodo.der, sucesor.persona.codigo)
        return self._rebalancear(nodo)

    # ---------------- búsqueda por rango ----------------
    def rango(self, a, b):
        """Registros con a <= código <= b, ya ordenados.
        Solo entra a las ramas que pueden tener códigos del intervalo (poda)."""
        resultado = []
        self._rango(self.raiz, a, b, resultado)
        return resultado

    def _rango(self, nodo, a, b, resultado):
        if nodo is None:
            return
        c = nodo.persona.codigo
        self.comparaciones += 1
        if a < c:                       # puede haber valores a la izquierda
            self._rango(nodo.izq, a, b, resultado)
        if a <= c <= b:
            resultado.append(nodo.persona)
        if c < b:                       # puede haber valores a la derecha
            self._rango(nodo.der, a, b, resultado)

    # ---------------- recorrido ordenado ----------------
    def recorrido(self, ascendente=True, limite=None):
        """Inorden (izq, nodo, der) = orden ascendente.
        Inorden inverso (der, nodo, izq) = orden descendente."""
        resultado = []
        self._inorden(self.raiz, ascendente, limite, resultado)
        return resultado

    def _inorden(self, nodo, asc, limite, resultado):
        if nodo is None or (limite is not None and len(resultado) >= limite):
            return
        primero, segundo = (nodo.izq, nodo.der) if asc else (nodo.der, nodo.izq)
        self._inorden(primero, asc, limite, resultado)
        if limite is None or len(resultado) < limite:
            resultado.append(nodo.persona)
        self._inorden(segundo, asc, limite, resultado)

    # ---------------- información ----------------
    def altura(self):
        return self._altura(self.raiz)
