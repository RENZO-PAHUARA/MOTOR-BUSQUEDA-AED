"""Motor de indexación: integra las 3 estructuras y mantiene la consistencia.

    AVL  (por código)    -> guarda los objetos Persona. Es la "fuente de verdad".
    Trie (por apellidos) -> guarda REFERENCIAS a los mismos objetos Persona.
    Heap (por puntaje)   -> guarda tuplas (puntaje, código).

Como el AVL y el Trie apuntan al mismo objeto, si se cambia la edad o la
ciudad de una persona el cambio se ve en ambos sin hacer nada más.
Solo hay que reacomodar una estructura cuando cambia SU clave:
  apellidos -> sacar y volver a meter en el Trie
  puntaje   -> meter una tupla nueva en el Heap (la vieja queda obsoleta)
"""
import csv
import time

from persona import Persona
from estructuras import ArbolAVL, Trie, MaxHeap


class MotorBusqueda:
    def __init__(self):
        self.avl = ArbolAVL()
        self.trie = Trie()
        self.heap = MaxHeap()
        self.tiempos = {}          # RF01 / RF10
        self.ultima_operacion = {}

    # ------------------------------------------------------------------
    # RF01 Carga e indexación
    # ------------------------------------------------------------------
    @staticmethod
    def leer_csv(ruta, limite=None):
        personas = []
        with open(ruta, encoding="utf-8") as f:
            lector = csv.reader(f)
            next(lector)                       # saltar encabezado
            for fila in lector:
                if limite is not None and len(personas) >= limite:
                    break
                personas.append(Persona(*fila))
        return personas

    def cargar(self, ruta, limite=None):
        t0 = time.perf_counter()
        personas = self.leer_csv(ruta, limite)
        self.tiempos["lectura CSV"] = time.perf_counter() - t0
        self.construir(personas)
        return len(personas)

    def construir(self, personas):
        self.avl, self.trie, self.heap = ArbolAVL(), Trie(), MaxHeap()

        t0 = time.perf_counter()
        repetidos = 0
        for p in personas:
            if not self.avl.insertar(p):
                repetidos += 1
        self.tiempos["construcción AVL"] = time.perf_counter() - t0

        t0 = time.perf_counter()
        unicos = self.avl.recorrido()          # solo los no repetidos
        for p in unicos:
            self.trie.insertar(p)
        self.tiempos["construcción Trie"] = time.perf_counter() - t0

        t0 = time.perf_counter()
        self.heap.construir([(p.puntaje, p.codigo) for p in unicos])
        self.tiempos["construcción Heap"] = time.perf_counter() - t0
        self.repetidos_en_carga = repetidos

    # ------------------------------------------------------------------
    # Consultas
    # ------------------------------------------------------------------
    def _medir(self, nombre, estructura, funcion, *args):
        """Ejecuta una consulta y guarda tiempo y comparaciones (RF10)."""
        c0 = estructura.comparaciones
        t0 = time.perf_counter()
        resultado = funcion(*args)
        self.ultima_operacion = {
            "operación": nombre,
            "tiempo (ms)": (time.perf_counter() - t0) * 1000,
            "comparaciones": estructura.comparaciones - c0,
        }
        return resultado

    def buscar(self, codigo):                                   # RF02
        return self._medir("búsqueda exacta", self.avl, self.avl.buscar, codigo)

    def buscar_rango(self, a, b):                               # RF03
        if a > b:
            a, b = b, a
        return self._medir("búsqueda por rango", self.avl, self.avl.rango, a, b)

    def buscar_prefijo(self, prefijo, limite=None):             # RF04
        return self._medir("búsqueda por prefijo", self.trie,
                           self.trie.buscar_prefijo, prefijo, limite)

    def mejores(self, k):                                       # RF05
        def es_valido(puntaje, codigo):
            p = self.avl.buscar(codigo)
            return p is not None and p.puntaje == puntaje
        pares = self._medir("top K", self.heap, self.heap.top_k, k, es_valido)
        return [self.avl.buscar(c) for (_, c) in pares]

    def ordenados(self, ascendente=True, limite=None):          # RF06
        return self._medir("recorrido ordenado", self.avl,
                           self.avl.recorrido, ascendente, limite)

    # ------------------------------------------------------------------
    # Modificaciones (mantienen las 3 estructuras consistentes)
    # ------------------------------------------------------------------
    def insertar(self, persona):                                # RF07
        if not 0 <= persona.puntaje <= 1000:
            raise ValueError("El puntaje debe estar entre 0 y 1000")
        if not self.avl.insertar(persona):     # verifica duplicado en O(log n)
            return False
        self.trie.insertar(persona)
        self.heap.insertar(persona.puntaje, persona.codigo)
        return True

    def actualizar(self, codigo, nombres=None, apellidos=None, edad=None,
                   ciudad=None, puntaje=None):                  # RF08
        p = self.avl.buscar(codigo)
        if p is None:
            return False
        if puntaje is not None and not 0 <= puntaje <= 1000:
            raise ValueError("El puntaje debe estar entre 0 y 1000")
        if apellidos is not None and apellidos != p.apellidos:
            self.trie.eliminar(p)              # sale con el apellido viejo
            p.apellidos = apellidos
            self.trie.insertar(p)              # entra con el nuevo
        if puntaje is not None and puntaje != p.puntaje:
            p.puntaje = puntaje
            self.heap.insertar(puntaje, codigo)
            self.heap.obsoletos += 1           # la tupla anterior ya no vale
        if nombres is not None:
            p.nombres = nombres
        if edad is not None:
            p.edad = edad
        if ciudad is not None:
            p.ciudad = ciudad
        self._limpiar_heap_si_hace_falta()
        return True

    def eliminar(self, codigo):                                 # RF09
        p = self.avl.eliminar(codigo)
        if p is None:
            return False
        self.trie.eliminar(p)
        self.heap.obsoletos += 1               # eliminación perezosa
        self._limpiar_heap_si_hace_falta()
        return True

    def _limpiar_heap_si_hace_falta(self):
        """Si más de la mitad del heap es basura, se reconstruye en O(n)."""
        if self.heap.obsoletos > len(self.heap) // 2 and len(self.heap) > 0:
            vivos = self.avl.recorrido()
            self.heap.construir([(p.puntaje, p.codigo) for p in vivos])

    # ------------------------------------------------------------------
    # RF10 Información de rendimiento
    # ------------------------------------------------------------------
    def estadisticas(self):
        import math
        n = self.avl.cantidad
        return {
            "registros (AVL)": n,
            "altura AVL": self.avl.altura(),
            "altura mínima teórica ⌈log2(n+1)⌉": math.ceil(math.log2(n + 1)) if n else 0,
            "rotaciones AVL acumuladas": self.avl.rotaciones,
            "comparaciones AVL acumuladas": self.avl.comparaciones,
            "personas en Trie": self.trie.cantidad,
            "nodos del Trie": self.trie.nodos,
            "comparaciones Trie acumuladas": self.trie.comparaciones,
            "tuplas en Heap": len(self.heap),
            "tuplas obsoletas en Heap": self.heap.obsoletos,
            "comparaciones Heap acumuladas": self.heap.comparaciones,
        }
