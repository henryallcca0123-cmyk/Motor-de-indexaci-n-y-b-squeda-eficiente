"""Trie (árbol de prefijos) para búsqueda por prefijo de apellidos (RF04).

Alfabeto de 29 símbolos: a-z (0-25), ñ (26), espacio (27), otros (28).
Las comparaciones ignoran mayúsculas y tildes (García == garcia).

Cada nodo terminal guarda una lista doblemente enlazada de los registros
cuyo apellido completo termina allí (enlaces dentro del propio Registro),
de modo que eliminar un registro concreto es O(1) una vez ubicado su nodo.
"""

ALFABETO = 29


def indice_caracter(ch):
    o = ord(ch)
    if 97 <= o <= 122:
        return o - 97
    if 65 <= o <= 90:
        return o - 65
    if ch in "áàäâÁÀÄÂ":
        return 0
    if ch in "éèëêÉÈËÊ":
        return 4
    if ch in "íìïîÍÌÏÎ":
        return 8
    if ch in "óòöôÓÒÖÔ":
        return 14
    if ch in "úùüûÚÙÜÛ":
        return 20
    if ch in "ñÑ":
        return 26
    if ch == " ":
        return 27
    return 28


def coincide_prefijo(texto, prefijo):
    """Comparación carácter a carácter con la MISMA normalización del trie.
    La usa la solución secuencial de referencia (línea base)."""
    if len(prefijo) > len(texto):
        return False
    for i in range(len(prefijo)):
        if indice_caracter(texto[i]) != indice_caracter(prefijo[i]):
            return False
    return True


class NodoTrie:
    __slots__ = ("hijos", "cabeza", "cantidad")

    def __init__(self):
        self.hijos = None      # lista de 29 posiciones, creada de forma perezosa
        self.cabeza = None     # primer Registro de la lista enlazada
        self.cantidad = 0      # registros cuyo apellido termina exactamente aquí


class Trie:
    def __init__(self):
        self.raiz = NodoTrie()
        self.n = 0
        self.nodos = 1
        self.pasos = 0          # nodos visitados (indicador de rendimiento)

    def __len__(self):
        return self.n

    def reiniciar_contadores(self):
        self.pasos = 0

    def insertar(self, reg):
        nodo = self.raiz
        for ch in reg.apellidos:
            i = indice_caracter(ch)
            self.pasos += 1
            if nodo.hijos is None:
                nodo.hijos = [None] * ALFABETO
            hijo = nodo.hijos[i]
            if hijo is None:
                hijo = NodoTrie()
                nodo.hijos[i] = hijo
                self.nodos += 1
            nodo = hijo
        # insertar al inicio de la lista enlazada del nodo
        reg.t_prev = None
        reg.t_next = nodo.cabeza
        if nodo.cabeza is not None:
            nodo.cabeza.t_prev = reg
        nodo.cabeza = reg
        nodo.cantidad += 1
        reg.t_nodo = nodo
        self.n += 1

    def eliminar(self, reg):
        """Retira el registro del trie en O(1) usando sus enlaces."""
        nodo = reg.t_nodo
        if nodo is None:
            return False
        if reg.t_prev is not None:
            reg.t_prev.t_next = reg.t_next
        else:
            nodo.cabeza = reg.t_next
        if reg.t_next is not None:
            reg.t_next.t_prev = reg.t_prev
        reg.t_prev = reg.t_next = reg.t_nodo = None
        nodo.cantidad -= 1
        self.n -= 1
        return True

    def _nodo_prefijo(self, prefijo):
        nodo = self.raiz
        for ch in prefijo:
            self.pasos += 1
            if nodo.hijos is None:
                return None
            nodo = nodo.hijos[indice_caracter(ch)]
            if nodo is None:
                return None
        return nodo

    def buscar_prefijo(self, prefijo, limite=None):
        """Registros cuyo apellido comienza con `prefijo`.
        Costo O(|prefijo| + nodos del subárbol + m): nunca recorre todos los registros."""
        nodo = self._nodo_prefijo(prefijo)
        resultado = []
        if nodo is None:
            return resultado
        pila = [nodo]
        while pila:
            actual = pila.pop()
            self.pasos += 1
            r = actual.cabeza
            while r is not None:
                resultado.append(r)
                if limite is not None and len(resultado) >= limite:
                    return resultado
                r = r.t_next
            if actual.hijos is not None:
                # se apilan en orden inverso para visitar en orden alfabético
                for j in range(ALFABETO - 1, -1, -1):
                    h = actual.hijos[j]
                    if h is not None:
                        pila.append(h)
        return resultado

    def contar_prefijo(self, prefijo):
        return len(self.buscar_prefijo(prefijo))

    def verificar(self):
        """Suma de cantidades == n y las listas enlazadas son coherentes."""
        total = 0
        pila = [self.raiz]
        while pila:
            nodo = pila.pop()
            contador = 0
            r = nodo.cabeza
            previo = None
            while r is not None:
                assert r.t_nodo is nodo, "registro apunta a otro nodo"
                assert r.t_prev is previo, "enlace prev incorrecto"
                previo = r
                r = r.t_next
                contador += 1
            assert contador == nodo.cantidad, "cantidad de nodo incorrecta"
            total += contador
            if nodo.hijos is not None:
                for h in nodo.hijos:
                    if h is not None:
                        pila.append(h)
        assert total == self.n, "n del trie incorrecto"
        return total
