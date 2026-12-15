"""Sistema integrado: AVL (código) + Trie (apellidos) + Heap máximo (puntaje).

Invariante de consistencia: un registro está en LAS TRES estructuras o en
ninguna. Todas las operaciones de modificación validan antes de tocar nada.
"""

import csv
import time

from .registro import Registro
from .arbol_avl import ArbolAVL
from .trie import Trie
from .heap_max import HeapMaximo


class ErrorValidacion(Exception):
    pass


class TiemposCarga:
    """Tiempos (segundos) de la última carga: lectura y construcción de cada índice."""
    __slots__ = ("registros", "lectura_s", "avl_s", "trie_s", "heap_s")

    def __init__(self):
        self.registros = 0
        self.lectura_s = 0.0
        self.avl_s = 0.0
        self.trie_s = 0.0
        self.heap_s = 0.0

    @property
    def indices_s(self):
        return self.avl_s + self.trie_s + self.heap_s

    @property
    def total_s(self):
        return self.lectura_s + self.indices_s


def validar_campos(codigo, nombres, apellidos, edad, ciudad, puntaje):
    if not isinstance(codigo, int) or codigo <= 0:
        raise ErrorValidacion("El código debe ser un entero positivo")
    if not nombres or not nombres.strip():
        raise ErrorValidacion("Los nombres no pueden estar vacíos")
    if not apellidos or not apellidos.strip():
        raise ErrorValidacion("Los apellidos no pueden estar vacíos")
    if not isinstance(edad, int) or edad < 0 or edad > 120:
        raise ErrorValidacion("La edad debe estar entre 0 y 120")
    if not ciudad or not ciudad.strip():
        raise ErrorValidacion("La ciudad no puede estar vacía")
    if not isinstance(puntaje, int) or puntaje < 0 or puntaje > 1000:
        raise ErrorValidacion("El puntaje debe estar entre 0 y 1000")


class Sistema:
    def __init__(self):
        self.avl = ArbolAVL()
        self.trie = Trie()
        self.heap = HeapMaximo()
        self.tiempos = TiemposCarga()   # tiempos de la última carga (RF01)

    def __len__(self):
        return self.avl.n

    # ---------------- RF01: carga e indexación ----------------
    @staticmethod
    def leer_csv(ruta):
        """Fase 1: lectura y parseo. Devuelve una lista de Registro."""
        registros = []
        with open(ruta, newline="", encoding="utf-8") as f:
            lector = csv.reader(f)
            next(lector, None)           # encabezado
            for fila in lector:
                registros.append(Registro(int(fila[0]), fila[1], fila[2],
                                          int(fila[3]), fila[4], int(fila[5])))
        return registros

    def indexar(self, registros):
        """Fase 2: construcción de las tres estructuras, cronometrada por separado."""
        t = TiemposCarga()
        t0 = time.perf_counter()
        for r in registros:
            if not self.avl.insertar(r.codigo, r):
                raise ErrorValidacion("Código duplicado en el CSV: %d" % r.codigo)
        t.avl_s = time.perf_counter() - t0
        t0 = time.perf_counter()
        for r in registros:
            self.trie.insertar(r)
        t.trie_s = time.perf_counter() - t0
        t0 = time.perf_counter()
        self.heap.construir(registros)
        t.heap_s = time.perf_counter() - t0
        t.registros = len(registros)
        return t

    def cargar_csv(self, ruta):
        t0 = time.perf_counter()
        registros = self.leer_csv(ruta)
        lectura = time.perf_counter() - t0
        t = self.indexar(registros)
        t.lectura_s = lectura
        self.tiempos = t
        return t

    # ---------------- RF02 - RF06: consultas ----------------
    def buscar(self, codigo):                       # RF02
        return self.avl.buscar(codigo)

    def rango(self, minimo, maximo, limite=None):   # RF03
        return self.avl.rango(minimo, maximo, limite)

    def prefijo(self, prefijo, limite=None):        # RF04
        return self.trie.buscar_prefijo(prefijo, limite)

    def top_k(self, k):                             # RF05
        return self.heap.top_k(k)

    def ordenados(self, ascendente=True, limite=None):   # RF06
        return self.avl.recorrer(ascendente, limite)

    # ---------------- RF07: inserción ----------------
    def insertar(self, codigo, nombres, apellidos, edad, ciudad, puntaje):
        validar_campos(codigo, nombres, apellidos, edad, ciudad, puntaje)
        reg = Registro(codigo, nombres.strip(), apellidos.strip(), edad,
                       ciudad.strip(), puntaje)
        if not self.avl.insertar(codigo, reg):
            raise ErrorValidacion("Ya existe un registro con el código %d" % codigo)
        self.trie.insertar(reg)
        self.heap.insertar(reg)
        return reg

    # ---------------- RF08: actualización ----------------
    def actualizar(self, codigo, nombres=None, apellidos=None, edad=None,
                   ciudad=None, puntaje=None):
        """Modifica los campos indicados (None = sin cambio). El código es la
        clave primaria y no se modifica (para eso: eliminar + insertar)."""
        reg = self.avl.buscar(codigo)
        if reg is None:
            raise ErrorValidacion("No existe el código %d" % codigo)
        n2 = reg.nombres if nombres is None else nombres
        a2 = reg.apellidos if apellidos is None else apellidos
        e2 = reg.edad if edad is None else edad
        c2 = reg.ciudad if ciudad is None else ciudad
        p2 = reg.puntaje if puntaje is None else puntaje
        validar_campos(codigo, n2, a2, e2, c2, p2)     # valida ANTES de modificar
        reg.nombres = n2.strip()
        reg.edad = e2
        reg.ciudad = c2.strip()
        if a2.strip() != reg.apellidos:                # trie: reubicar
            self.trie.eliminar(reg)
            reg.apellidos = a2.strip()
            self.trie.insertar(reg)
        if p2 != reg.puntaje:                          # heap: reordenar
            self.heap.actualizar_puntaje(reg, p2)
        return reg

    # ---------------- RF09: eliminación ----------------
    def eliminar(self, codigo):
        reg = self.avl.eliminar(codigo)
        if reg is None:
            raise ErrorValidacion("No existe el código %d" % codigo)
        self.trie.eliminar(reg)
        self.heap.eliminar(reg)
        return reg

    # ---------------- RF10: información de rendimiento ----------------
    def reiniciar_contadores(self):
        self.avl.reiniciar_contadores()
        self.trie.reiniciar_contadores()
        self.heap.reiniciar_contadores()

    def informe_rendimiento(self):
        """Lista de pares (indicador, valor) para mostrar en el menú (RF10)."""
        t = self.tiempos
        return [
            ("Elementos en el AVL", self.avl.n),
            ("Elementos en el Trie", self.trie.n),
            ("Elementos en el Heap", len(self.heap)),
            ("Altura del AVL (nodos)", self.avl.altura()),
            ("Nodos del Trie", self.trie.nodos),
            ("AVL: comparaciones acumuladas", self.avl.comparaciones),
            ("AVL: reestructuraciones", self.avl.reestructuraciones),
            ("AVL: rotaciones elementales", self.avl.rotaciones),
            ("Trie: nodos visitados", self.trie.pasos),
            ("Heap: comparaciones", self.heap.comparaciones),
            ("Heap: intercambios", self.heap.intercambios),
            ("Última carga: registros", t.registros),
            ("Última carga: lectura CSV (s)", "%.4f" % t.lectura_s),
            ("Última carga: construcción AVL (s)", "%.4f" % t.avl_s),
            ("Última carga: construcción Trie (s)", "%.4f" % t.trie_s),
            ("Última carga: construcción Heap (s)", "%.4f" % t.heap_s),
        ]

    def verificar_consistencia(self):
        """Comprueba invariantes de las tres estructuras y su coherencia mutua."""
        na = self.avl.verificar()
        nt = self.trie.verificar()
        nh = self.heap.verificar()
        assert na == nt == nh, "las estructuras tienen distinta cantidad de registros"
        return na
