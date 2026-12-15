"""Casos de prueba de las estructuras y del sistema integrado.

Ejecutar desde la carpeta del proyecto:
    python -m unittest discover -s pruebas -v

Cada resultado se compara contra una solución "a fuerza bruta" (recorrer
toda la lista), que es lenta pero obviamente correcta.
"""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from persona import Persona                       # noqa: E402
from estructuras import ArbolAVL, Trie, MaxHeap   # noqa: E402
from sistema import MotorBusqueda                 # noqa: E402

APELLIDOS = ["García Torres", "Garay Soto", "Garrido Paz", "Quispe Mamani",
             "Quispe López", "Huamán Tito", "Gamarra Cruz", "López Ríos"]


def persona(c, apellidos="García Torres", puntaje=500):
    return Persona(c, "Juan", apellidos, 30, "Andahuaylas", puntaje)


def personas_azar(n, semilla=1):
    rnd = random.Random(semilla)
    cods = rnd.sample(range(1, 10 * n), n)
    return [persona(c, rnd.choice(APELLIDOS), rnd.randint(0, 1000)) for c in cods]


def es_avl_valido(nodo, minimo=None, maximo=None):
    """Comprueba orden BST, alturas correctas y |balance| <= 1. Devuelve altura."""
    if nodo is None:
        return 0
    c = nodo.persona.codigo
    assert minimo is None or c > minimo, "orden BST roto"
    assert maximo is None or c < maximo, "orden BST roto"
    hi = es_avl_valido(nodo.izq, minimo, c)
    hd = es_avl_valido(nodo.der, c, maximo)
    assert abs(hi - hd) <= 1, "AVL desbalanceado"
    assert nodo.altura == 1 + max(hi, hd), "altura mal guardada"
    return nodo.altura


class TestAVL(unittest.TestCase):
    def test_insertar_ordenado_queda_balanceado(self):
        t = ArbolAVL()
        for c in range(1, 1024):            # peor caso para un BST normal
            t.insertar(persona(c))
        es_avl_valido(t.raiz)
        self.assertEqual(t.altura(), 10)    # 1023 nodos -> altura mínima 10

    def test_duplicado(self):
        t = ArbolAVL()
        self.assertTrue(t.insertar(persona(5)))
        self.assertFalse(t.insertar(persona(5)))
        self.assertEqual(t.cantidad, 1)

    def test_buscar_rango_recorrido_eliminar(self):
        ps = personas_azar(2000)
        t = ArbolAVL()
        for p in ps:
            t.insertar(p)
        cods = [p.codigo for p in ps]
        for c in cods[:200]:
            self.assertEqual(t.buscar(c).codigo, c)
        self.assertIsNone(t.buscar(-1))
        # rango contra fuerza bruta
        a, b = 3000, 6000
        esperado = [c for c in cods if a <= c <= b]
        obtenido = [p.codigo for p in t.rango(a, b)]
        self.assertEqual(len(obtenido), len(esperado))
        self.assertTrue(all(obtenido[i] < obtenido[i + 1] for i in range(len(obtenido) - 1)))
        # recorrido ascendente/descendente
        asc = [p.codigo for p in t.recorrido()]
        self.assertTrue(all(asc[i] < asc[i + 1] for i in range(len(asc) - 1)))
        self.assertEqual([p.codigo for p in t.recorrido(False)], asc[::-1])
        # eliminar la mitad y verificar invariantes
        for c in cods[:1000]:
            self.assertIsNotNone(t.eliminar(c))
        es_avl_valido(t.raiz)
        self.assertEqual(t.cantidad, 1000)
        self.assertIsNone(t.buscar(cods[0]))
        self.assertIsNone(t.eliminar(cods[0]))


class TestTrie(unittest.TestCase):
    def test_prefijos_contra_fuerza_bruta(self):
        ps = personas_azar(1500)
        tr = Trie()
        for p in ps:
            tr.insertar(p)
        for pre in ["Gar", "gar", "Qui", "Quispe M", "H", "Z", ""]:
            esperado = sorted(p.codigo for p in ps if p.apellidos.lower().startswith(pre.lower()))
            obtenido = sorted(p.codigo for p in tr.buscar_prefijo(pre))
            self.assertEqual(obtenido, esperado, pre)

    def test_eliminar_y_podar(self):
        tr = Trie()
        a, b = persona(1, "Garay Soto"), persona(2, "Garrido Paz")
        tr.insertar(a)
        tr.insertar(b)
        nodos_antes = tr.nodos
        self.assertTrue(tr.eliminar(b))
        self.assertLess(tr.nodos, nodos_antes)          # se podaron nodos
        self.assertEqual([p.codigo for p in tr.buscar_prefijo("Gar")], [1])
        self.assertFalse(tr.eliminar(b))


class TestHeap(unittest.TestCase):
    def test_extraer_en_orden(self):
        h = MaxHeap()
        rnd = random.Random(3)
        valores = [rnd.randint(0, 1000) for _ in range(500)]
        h.construir([(v, i) for i, v in enumerate(valores)])
        salida = [h.extraer_max()[0] for _ in range(500)]
        self.assertTrue(all(salida[i] >= salida[i + 1] for i in range(499)))

    def test_top_k_no_destruye_el_heap(self):
        h = MaxHeap()
        for i, v in enumerate([5, 9, 1, 7, 3]):
            h.insertar(v, i)
        self.assertEqual([p for p, _ in h.top_k(3, lambda p, c: True)], [9, 7, 5])
        self.assertEqual(len(h), 5)


class TestSistemaIntegrado(unittest.TestCase):
    def setUp(self):
        self.ps = personas_azar(3000, semilla=9)
        self.m = MotorBusqueda()
        self.m.construir(self.ps)

    def test_top_k_contra_fuerza_bruta(self):
        for k in [1, 10, 100]:
            esperado = sorted(((p.puntaje, p.codigo) for p in self.ps), reverse=True)[:k]
            obtenido = [(p.puntaje, p.codigo) for p in self.m.mejores(k)]
            self.assertEqual(obtenido, esperado)

    def test_insertar_actualizar_eliminar_consistentes(self):
        m = self.m
        nuevo = persona(99999999, "Zapata Ruiz", 1000)
        self.assertTrue(m.insertar(nuevo))
        self.assertFalse(m.insertar(persona(99999999)))            # duplicado
        self.assertEqual(m.mejores(1)[0].codigo, 99999999)
        self.assertEqual(m.buscar_prefijo("Zapata")[0].codigo, 99999999)

        # actualizar apellido y puntaje -> se mueve en Trie y Heap
        self.assertTrue(m.actualizar(99999999, apellidos="Arguedas Oré", puntaje=0))
        self.assertEqual(m.buscar_prefijo("Zapata"), [])
        self.assertEqual(m.buscar_prefijo("Arguedas Or")[0].codigo, 99999999)
        self.assertNotEqual(m.mejores(1)[0].codigo, 99999999)

        # eliminar -> desaparece de las tres estructuras
        self.assertTrue(m.eliminar(99999999))
        self.assertIsNone(m.buscar(99999999))
        self.assertEqual(m.buscar_prefijo("Arguedas Or"), [])
        self.assertNotIn(99999999, [p.codigo for p in m.mejores(3001)])
        self.assertEqual(m.avl.cantidad, m.trie.cantidad)

    def test_muchas_operaciones_al_azar(self):
        """1000 operaciones mezcladas; al final se compara con una lista modelo."""
        m, rnd = self.m, random.Random(4)
        modelo = list(self.ps)
        for _ in range(1000):
            op = rnd.random()
            if op < 0.4 and modelo:                    # eliminar
                p = modelo.pop(rnd.randrange(len(modelo)))
                self.assertTrue(m.eliminar(p.codigo))
            elif op < 0.7 and modelo:                  # actualizar
                p = modelo[rnd.randrange(len(modelo))]
                m.actualizar(p.codigo, apellidos=rnd.choice(APELLIDOS),
                             puntaje=rnd.randint(0, 1000))
            else:                                      # insertar
                p = persona(rnd.randint(-10**6, -1), rnd.choice(APELLIDOS),
                            rnd.randint(0, 1000))
                if m.insertar(p):
                    modelo.append(p)
        self.assertEqual(m.avl.cantidad, len(modelo))
        self.assertEqual(m.trie.cantidad, len(modelo))
        es_avl_valido(m.avl.raiz)
        esperado = sorted(((p.puntaje, p.codigo) for p in modelo), reverse=True)[:50]
        self.assertEqual([(p.puntaje, p.codigo) for p in m.mejores(50)], esperado)
        esperado_pre = sorted(p.codigo for p in modelo if p.apellidos.startswith("Qui"))
        self.assertEqual(sorted(p.codigo for p in m.buscar_prefijo("Qui")), esperado_pre)


if __name__ == "__main__":
    unittest.main()
