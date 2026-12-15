"""Algoritmos auxiliares propios para las SOLUCIONES CONVENCIONALES de
referencia usadas en la evaluación experimental (no para el motor)."""

from .trie import coincide_prefijo


def merge_sort(lista, antes):
    """Ordenamiento por mezcla, estable, O(n log n). `antes(x, y)` indica si x va antes que y.
    Versión ascendente iterativa (bottom-up) con un arreglo auxiliar."""
    n = len(lista)
    origen = list(lista)
    destino = [None] * n
    ancho = 1
    while ancho < n:
        i = 0
        while i < n:
            medio = i + ancho
            if medio > n:
                medio = n
            fin = i + 2 * ancho
            if fin > n:
                fin = n
            p, q, k = i, medio, i
            while p < medio and q < fin:
                if antes(origen[q], origen[p]):
                    destino[k] = origen[q]
                    q += 1
                else:
                    destino[k] = origen[p]
                    p += 1
                k += 1
            while p < medio:
                destino[k] = origen[p]
                p += 1
                k += 1
            while q < fin:
                destino[k] = origen[q]
                q += 1
                k += 1
            i = fin
        origen, destino = destino, origen
        ancho *= 2
    return origen


def mejor_puntaje(r1, r2):
    """Mismo orden total que el heap: mayor puntaje; empate -> menor código."""
    if r1.puntaje != r2.puntaje:
        return r1.puntaje > r2.puntaje
    return r1.codigo < r2.codigo


def busqueda_secuencial(registros, codigo):
    for r in registros:
        if r.codigo == codigo:
            return r
    return None


def rango_secuencial(registros, minimo, maximo):
    return [r for r in registros if minimo <= r.codigo <= maximo]


def prefijo_secuencial(registros, prefijo):
    return [r for r in registros if coincide_prefijo(r.apellidos, prefijo)]


def top_k_ordenando_todo(registros, k):
    ordenados = merge_sort(registros, mejor_puntaje)
    return ordenados[:k]
