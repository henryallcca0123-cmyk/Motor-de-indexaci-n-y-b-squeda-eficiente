"""Registro de persona. Los campos pos_heap, t_prev, t_next y t_nodo son
"ganchos" de integración: permiten que el heap y el trie eliminen/actualicen
un registro en O(log n) / O(1) sin necesitar diccionarios."""


class Registro:
    __slots__ = ("codigo", "nombres", "apellidos", "edad", "ciudad",
                 "puntaje", "pos_heap", "t_prev", "t_next", "t_nodo")

    def __init__(self, codigo, nombres, apellidos, edad, ciudad, puntaje):
        self.codigo = codigo
        self.nombres = nombres
        self.apellidos = apellidos
        self.edad = edad
        self.ciudad = ciudad
        self.puntaje = puntaje
        self.pos_heap = -1     # posición en el heap (mantenida por HeapMaximo)
        self.t_prev = None     # enlace anterior en la lista del nodo del trie
        self.t_next = None     # enlace siguiente en la lista del nodo del trie
        self.t_nodo = None     # nodo del trie que contiene este registro

    def como_fila(self):
        return "%d,%s,%s,%d,%s,%d" % (self.codigo, self.nombres, self.apellidos,
                                     self.edad, self.ciudad, self.puntaje)

    def __str__(self):
        return "%-7d %-22s %-24s %3d %-12s %4d" % (
            self.codigo, self.nombres, self.apellidos, self.edad,
            self.ciudad, self.puntaje)
