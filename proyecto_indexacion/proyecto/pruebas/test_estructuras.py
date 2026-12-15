"""Pruebas unitarias de AVL, Trie, Heap y del sistema integrado.
Ejecutar desde la raíz del proyecto:  python -m unittest discover -s pruebas -v
"""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from motor.registro import Registro
from motor.arbol_avl import ArbolAVL
from motor.trie import Trie, coincide_prefijo
from motor.heap_max import HeapMaximo
from motor.sistema import Sistema, ErrorValidacion
from motor.ordenamiento import merge_sort, mejor_puntaje


def reg(codigo, apellidos="Perez Lopez", puntaje=0):
    return Registro(codigo, "N", apellidos, 30, "Lima", puntaje)


def forma(nodo):
    """Representación anidada (clave, izq, der) para comparar estructuras."""
    if nodo is None:
        return None
    return (nodo.clave, forma(nodo.izq), forma(nodo.der))


def avl_de(claves):
    t = ArbolAVL()
    for c in claves:
        assert t.insertar(c, reg(c))
        t.verificar()
    return t


class PruebasAVL(unittest.TestCase):
    # ---- Ronda 1: rotaciones simples ----
    def test_LL(self):
        t = avl_de([30, 20, 10])
        self.assertEqual(forma(t.raiz), (20, (10, None, None), (30, None, None)))
        self.assertEqual(t.rotaciones, 1)

    def test_RR(self):
        t = avl_de([10, 20, 30])
        self.assertEqual(forma(t.raiz), (20, (10, None, None), (30, None, None)))
        self.assertEqual(t.rotaciones, 1)

    # ---- Ronda 2: rotaciones dobles ----
    def test_LR(self):
        t = avl_de([30, 10, 20])
        self.assertEqual(forma(t.raiz), (20, (10, None, None), (30, None, None)))
        self.assertEqual(t.rotaciones, 2)

    def test_RL(self):
        t = avl_de([10, 30, 20])
        self.assertEqual(forma(t.raiz), (20, (10, None, None), (30, None, None)))
        self.assertEqual(t.rotaciones, 2)

    def test_ejemplo_del_informe(self):
        """50,30,70,20,10,80,90 -> LL en 30 al insertar 10, RR en 70 al insertar 90."""
        t = avl_de([50, 30, 70, 20, 10, 80, 90])
        esperado = (50, (20, (10, None, None), (30, None, None)),
                    (80, (70, None, None), (90, None, None)))
        self.assertEqual(forma(t.raiz), esperado)
        self.assertEqual(t.reestructuraciones, 2)
        self.assertEqual(t.altura(), 3)

    # ---- Ronda 3: eliminaciones ----
    def test_borrado_dos_hijos_usa_predecesor(self):
        t = avl_de([50, 30, 70, 20, 10, 80, 90])
        t.eliminar(50)             # predecesor = 30
        t.verificar()
        self.assertEqual(t.raiz.clave, 30)
        self.assertEqual(forma(t.raiz),
                         (30, (20, (10, None, None), None),
                          (80, (70, None, None), (90, None, None))))

    def test_borrado_provoca_rebalanceo(self):
        t = avl_de([50, 30, 70, 20, 40, 60, 80, 10])
        t.eliminar(80)             # 70 queda con hijo izq solo; 50 se mantiene
        t.verificar()
        t.eliminar(60)             # 70 sin hijos -> 50 desbalanceado a la izquierda
        t.verificar()
        self.assertEqual(t.n, 6)

    def test_propagacion_hacia_arriba(self):
        """Árbol de Fibonacci: borrar en el lado corto fuerza varias reestructuraciones."""
        t = avl_de([8, 5, 11, 3, 7, 10, 12, 2, 4, 6, 9, 1])
        antes = t.reestructuraciones
        t.eliminar(12)
        t.verificar()
        self.assertGreaterEqual(t.reestructuraciones, antes + 1)

    def test_aleatorio_contra_referencia(self):
        rnd = random.Random(1)
        t = ArbolAVL()
        ref = set()
        for _ in range(4000):
            c = rnd.randint(1, 600)
            if rnd.random() < 0.55:
                ok = t.insertar(c, reg(c))
                self.assertEqual(ok, c not in ref)
                ref.add(c)
            else:
                r = t.eliminar(c)
                self.assertEqual(r is not None, c in ref)
                ref.discard(c)
            if _ % 50 == 0:
                t.verificar()
        t.verificar()
        self.assertEqual([r.codigo for r in t.recorrer()], sorted(ref))
        self.assertEqual([r.codigo for r in t.recorrer(False)], sorted(ref, reverse=True))
        for _ in range(200):
            lo = rnd.randint(1, 600)
            hi = lo + rnd.randint(0, 80)
            self.assertEqual([r.codigo for r in t.rango(lo, hi)],
                             [c for c in sorted(ref) if lo <= c <= hi])

    def test_altura_logaritmica_con_orden_ascendente(self):
        t = avl_de(range(1, 2049))
        self.assertLessEqual(t.altura(), 12)       # 2048 nodos -> altura mínima 12
        self.assertLessEqual(t.altura(), int(1.45 * 11) + 1)


class PruebasTrie(unittest.TestCase):
    def test_prefijos_y_normalizacion(self):
        t = Trie()
        datos = ["García Torres", "Garay Rojas", "Garrido López", "Gómez Paz",
                 "garcia Soto", "Quispe Ramos"]
        for i, a in enumerate(datos):
            t.insertar(reg(i + 1, a))
        t.verificar()
        self.assertEqual(len(t.buscar_prefijo("Gar")), 4)
        self.assertEqual(len(t.buscar_prefijo("garcía")), 2)
        self.assertEqual(len(t.buscar_prefijo("G")), 5)
        self.assertEqual(len(t.buscar_prefijo("Zzz")), 0)
        self.assertEqual(len(t.buscar_prefijo("")), 6)
        self.assertEqual(len(t.buscar_prefijo("Quispe Ramos")), 1)

    def test_eliminar_O1(self):
        t = Trie()
        rs = [reg(i, "Garcia Lopez") for i in range(5)]
        for r in rs:
            t.insertar(r)
        t.eliminar(rs[2])
        t.eliminar(rs[0])
        t.verificar()
        self.assertEqual(sorted(r.codigo for r in t.buscar_prefijo("Gar")), [1, 3, 4])

    def test_contra_busqueda_secuencial(self):
        rnd = random.Random(3)
        silabas = ["ga", "ra", "ri", "do", "qui", "pe", "ñu", "ña", "co", "mi"]
        t = Trie()
        rs = []
        for i in range(800):
            ap = "".join(rnd.choice(silabas) for _ in range(rnd.randint(1, 4)))
            ap += " " + "".join(rnd.choice(silabas) for _ in range(2))
            r = reg(i, ap)
            rs.append(r)
            t.insertar(r)
        for pref in ["g", "ga", "gara", "qui", "ñ", "co m", "zz", ""]:
            esperado = sorted(r.codigo for r in rs if coincide_prefijo(r.apellidos, pref))
            self.assertEqual(sorted(r.codigo for r in t.buscar_prefijo(pref)), esperado)


class PruebasHeap(unittest.TestCase):
    def test_top_k_contra_ordenamiento(self):
        rnd = random.Random(5)
        rs = [reg(i, puntaje=rnd.randint(0, 50)) for i in range(1, 501)]   # muchos empates
        h = HeapMaximo()
        h.construir(rs)
        h.verificar()
        orden = merge_sort(rs, mejor_puntaje)
        for k in (1, 5, 37, 500, 900):
            self.assertEqual([r.codigo for r in h.top_k(k)],
                             [r.codigo for r in orden[:k]])
        h.verificar()            # top_k no altera el heap

    def test_eliminar_y_actualizar(self):
        rnd = random.Random(8)
        rs = [reg(i, puntaje=rnd.randint(0, 1000)) for i in range(1, 301)]
        h = HeapMaximo()
        for r in rs:
            h.insertar(r)
        h.verificar()
        vivos = list(rs)
        for _ in range(150):
            r = rnd.choice(vivos)
            if rnd.random() < 0.5:
                h.eliminar(r)
                vivos.remove(r)
            else:
                h.actualizar_puntaje(r, rnd.randint(0, 1000))
            h.verificar()
        orden = merge_sort(vivos, mejor_puntaje)
        self.assertEqual([r.codigo for r in h.top_k(len(vivos))], [r.codigo for r in orden])


class PruebasSistema(unittest.TestCase):
    def setUp(self):
        self.s = Sistema()
        self.s.cargar_csv(os.path.join(os.path.dirname(__file__), "..", "datos",
                                       "muestra_1000.csv"))

    def test_carga_consistente(self):
        self.assertEqual(self.s.verificar_consistencia(), 1000)

    def test_insertar_duplicado(self):
        with self.assertRaises(ErrorValidacion):
            self.s.insertar(100001, "A", "B", 20, "Lima", 10)
        self.assertEqual(self.s.verificar_consistencia(), 1000)

    def test_insertar_valida_campos(self):
        with self.assertRaises(ErrorValidacion):
            self.s.insertar(999999, "A", "B", 20, "Lima", 1001)
        self.assertEqual(self.s.verificar_consistencia(), 1000)

    def test_insertar_y_consultar(self):
        self.s.insertar(500000, "Ana", "Zzyzx Test", 20, "Lima", 1000)
        self.assertEqual(self.s.buscar(500000).apellidos, "Zzyzx Test")
        self.assertEqual(self.s.prefijo("Zzy")[0].codigo, 500000)
        self.assertIn(500000, [r.codigo for r in self.s.top_k(200)])
        self.assertEqual(self.s.verificar_consistencia(), 1001)

    def test_actualizar_apellido_y_puntaje(self):
        r = self.s.buscar(100100)
        self.s.actualizar(100100, apellidos="Xylofon Nuevo", puntaje=1000)
        self.assertEqual(self.s.prefijo("Xylo")[0].codigo, 100100)
        self.assertIn(r, self.s.top_k(50))
        self.assertEqual(self.s.top_k(1)[0].puntaje, 1000)
        self.s.verificar_consistencia()
        self.s.actualizar(100100, puntaje=0)
        self.assertNotIn(r, self.s.top_k(50))
        self.s.verificar_consistencia()

    def test_actualizar_invalido_no_modifica(self):
        r = self.s.buscar(100200)
        antes = (r.apellidos, r.puntaje)
        with self.assertRaises(ErrorValidacion):
            self.s.actualizar(100200, apellidos="Nuevo Apellido", puntaje=5000)
        self.assertEqual((r.apellidos, r.puntaje), antes)
        self.s.verificar_consistencia()

    def test_eliminar_en_todas_las_estructuras(self):
        r = self.s.buscar(100300)
        self.s.eliminar(100300)
        self.assertIsNone(self.s.buscar(100300))
        self.assertNotIn(r, self.s.prefijo(r.apellidos))
        self.assertNotIn(r, self.s.top_k(1000))
        self.assertNotIn(r, self.s.rango(100299, 100301))
        self.assertEqual(self.s.verificar_consistencia(), 999)
        with self.assertRaises(ErrorValidacion):
            self.s.eliminar(100300)

    def test_operaciones_mixtas_aleatorias(self):
        rnd = random.Random(11)
        siguiente = 700000
        for _ in range(600):
            op = rnd.random()
            if op < 0.35:
                self.s.insertar(siguiente, "N", rnd.choice(["Gar", "Qui", "Zor"]) + " Pe",
                                30, "Lima", rnd.randint(0, 1000))
                siguiente += 1
            elif op < 0.65:
                try:
                    self.s.eliminar(rnd.randint(100001, 101000))
                except ErrorValidacion:
                    pass
            else:
                try:
                    self.s.actualizar(rnd.randint(100001, 101000),
                                      apellidos=rnd.choice(["Gar", "Qui", "Zor"]) + " Xx",
                                      puntaje=rnd.randint(0, 1000))
                except ErrorValidacion:
                    pass
        self.s.verificar_consistencia()

    def test_resultados_igual_que_secuencial(self):
        todos = self.s.ordenados()
        self.assertEqual([r.codigo for r in todos], sorted(r.codigo for r in todos))
        esperado = [r for r in todos if 100200 <= r.codigo <= 100260]
        self.assertEqual(self.s.rango(100200, 100260), esperado)


if __name__ == "__main__":
    unittest.main()
