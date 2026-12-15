"""Efecto del orden de inserción: AVL vs BST sin balancear.

    python experimentos/orden_insercion.py
Genera resultados/orden_insercion.json
"""
import json
import os
import random
import sys
import time

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, RAIZ)
from motor.arbol_avl import ArbolAVL   # noqa: E402


class NodoBST:
    __slots__ = ("clave", "izq", "der")

    def __init__(self, clave):
        self.clave = clave
        self.izq = None
        self.der = None


class BSTSimple:
    """Árbol binario de búsqueda SIN balanceo (solo para comparar)."""

    def __init__(self):
        self.raiz = None
        self.comparaciones = 0
        self.altura_max = 0

    def insertar(self, clave):
        if self.raiz is None:
            self.raiz = NodoBST(clave)
            self.altura_max = 1
            return
        actual = self.raiz
        prof = 1
        while True:
            self.comparaciones += 1
            prof += 1
            if clave < actual.clave:
                if actual.izq is None:
                    actual.izq = NodoBST(clave)
                    break
                actual = actual.izq
            else:
                if actual.der is None:
                    actual.der = NodoBST(clave)
                    break
                actual = actual.der
        if prof > self.altura_max:
            self.altura_max = prof


def secuencia(n, orden):
    claves = list(range(1, n + 1))
    if orden == "aleatorio":
        random.Random(99).shuffle(claves)
    elif orden == "descendente":
        claves.reverse()
    return claves


def main():
    filas = []
    for n in (1000, 5000, 10000, 100000, 500000, 1000000):
        for orden in ("aleatorio", "ascendente", "descendente"):
            claves = secuencia(n, orden)
            t = ArbolAVL()
            t0 = time.perf_counter()
            for c in claves:
                t.insertar(c, None)
            dt = time.perf_counter() - t0
            fila = {"n": n, "orden": orden, "estructura": "AVL", "tiempo_s": dt,
                    "altura": t.altura(), "comparaciones": t.comparaciones,
                    "rotaciones": t.rotaciones}
            filas.append(fila)
            print(fila, flush=True)
            if n <= 5000:          # el BST degenerado es O(n^2): solo tamaños pequeños
                b = BSTSimple()
                t0 = time.perf_counter()
                for c in claves:
                    b.insertar(c)
                dt = time.perf_counter() - t0
                fila = {"n": n, "orden": orden, "estructura": "BST sin balancear",
                        "tiempo_s": dt, "altura": b.altura_max,
                        "comparaciones": b.comparaciones, "rotaciones": 0}
                filas.append(fila)
                print(fila, flush=True)
    with open(os.path.join(RAIZ, "resultados", "orden_insercion.json"), "w") as f:
        json.dump(filas, f, indent=2)


if __name__ == "__main__":
    main()
