"""Árbol AVL con las convenciones del capítulo 11 del PDF del curso.

* Altura medida en NODOS: hoja = 1, subárbol nulo = 0.
* Un nodo está balanceado si |h(izq) - h(der)| <= 1.
* Rebalanceo mediante restructure(x) (reestructuración trinodo):
    z = primer ancestro desbalanceado, y = hijo más alto de z,
    x = hijo más alto de y (si hay empate, el del mismo lado que y).
* Eliminación de un nodo con dos hijos: se usa el PREDECESOR
  (nodo más a la derecha del subárbol izquierdo).
* Tras una inserción basta UNA reestructuración; tras una eliminación
  el rebalanceo puede propagarse hacia la raíz.

Todo es iterativo (pila de ruta explícita), sin recursión.
"""


class NodoAVL:
    __slots__ = ("clave", "reg", "izq", "der", "altura")

    def __init__(self, clave, reg):
        self.clave = clave
        self.reg = reg
        self.izq = None
        self.der = None
        self.altura = 1


class ArbolAVL:
    def __init__(self):
        self.raiz = None
        self.n = 0
        # indicadores de rendimiento (RF10)
        self.comparaciones = 0
        self.reestructuraciones = 0   # llamadas a restructure
        self.rotaciones = 0           # rotaciones elementales (simple=1, doble=2)

    def __len__(self):
        return self.n

    def altura(self):
        return self.raiz.altura if self.raiz is not None else 0

    def reiniciar_contadores(self):
        self.comparaciones = 0
        self.reestructuraciones = 0
        self.rotaciones = 0

    # ------------------------------------------------------------------
    # utilidades internas
    # ------------------------------------------------------------------
    @staticmethod
    def _recalcular(nodo):
        hi = nodo.izq.altura if nodo.izq is not None else 0
        hd = nodo.der.altura if nodo.der is not None else 0
        nodo.altura = 1 + (hi if hi > hd else hd)

    @staticmethod
    def _hijo_alto(nodo, lado_preferido_izq=None):
        """Hijo de mayor altura. En empate usa el lado preferido."""
        hi = nodo.izq.altura if nodo.izq is not None else 0
        hd = nodo.der.altura if nodo.der is not None else 0
        if hi > hd:
            return nodo.izq
        if hd > hi:
            return nodo.der
        return nodo.izq if lado_preferido_izq else nodo.der

    def _reestructurar(self, z):
        """restructure(x) del PDF. Devuelve la nueva raíz del subárbol."""
        y = self._hijo_alto(z)
        y_es_izq = (y is z.izq)
        x = self._hijo_alto(y, y_es_izq)
        x_es_izq = (x is y.izq)
        self.reestructuraciones += 1
        if y_es_izq and x_es_izq:            # caso LL: rotación simple a la derecha
            a, b, c = x, y, z
            t0, t1, t2, t3 = x.izq, x.der, y.der, z.der
            self.rotaciones += 1
        elif y_es_izq and not x_es_izq:      # caso LR: rotación doble
            a, b, c = y, x, z
            t0, t1, t2, t3 = y.izq, x.izq, x.der, z.der
            self.rotaciones += 2
        elif (not y_es_izq) and (not x_es_izq):   # caso RR: simple a la izquierda
            a, b, c = z, y, x
            t0, t1, t2, t3 = z.izq, y.izq, x.izq, x.der
            self.rotaciones += 1
        else:                                # caso RL: rotación doble
            a, b, c = z, x, y
            t0, t1, t2, t3 = z.izq, x.izq, x.der, y.der
            self.rotaciones += 2
        a.izq, a.der = t0, t1
        c.izq, c.der = t2, t3
        b.izq, b.der = a, c
        self._recalcular(a)
        self._recalcular(c)
        self._recalcular(b)
        return b

    def _rebalancear(self, ruta):
        """Sube por la ruta actualizando alturas y reestructurando.
        Se detiene cuando la altura de un subárbol no cambia."""
        i = len(ruta) - 1
        while i >= 0:
            nodo = ruta[i][0]
            h_antes = nodo.altura
            self._recalcular(nodo)
            hi = nodo.izq.altura if nodo.izq is not None else 0
            hd = nodo.der.altura if nodo.der is not None else 0
            dif = hi - hd
            if dif > 1 or dif < -1:
                nuevo = self._reestructurar(nodo)
                if i == 0:
                    self.raiz = nuevo
                else:
                    padre, por_izq = ruta[i - 1]
                    if por_izq:
                        padre.izq = nuevo
                    else:
                        padre.der = nuevo
                if nuevo.altura == h_antes:
                    return
            elif nodo.altura == h_antes:
                return
            i -= 1

    # ------------------------------------------------------------------
    # operaciones
    # ------------------------------------------------------------------
    def insertar(self, clave, reg):
        """Devuelve False si la clave ya existe."""
        ruta = []
        actual = self.raiz
        while actual is not None:
            self.comparaciones += 1
            if clave == actual.clave:
                return False
            if clave < actual.clave:
                ruta.append((actual, True))
                actual = actual.izq
            else:
                ruta.append((actual, False))
                actual = actual.der
        nuevo = NodoAVL(clave, reg)
        if not ruta:
            self.raiz = nuevo
        else:
            padre, por_izq = ruta[-1]
            if por_izq:
                padre.izq = nuevo
            else:
                padre.der = nuevo
        self.n += 1
        self._rebalancear(ruta)
        return True

    def buscar(self, clave):
        """Devuelve el registro o None. O(log n)."""
        actual = self.raiz
        while actual is not None:
            self.comparaciones += 1
            if clave == actual.clave:
                return actual.reg
            actual = actual.izq if clave < actual.clave else actual.der
        return None

    def eliminar(self, clave):
        """Elimina la clave y devuelve el registro eliminado (o None)."""
        ruta = []
        actual = self.raiz
        while actual is not None:
            self.comparaciones += 1
            if clave == actual.clave:
                break
            if clave < actual.clave:
                ruta.append((actual, True))
                actual = actual.izq
            else:
                ruta.append((actual, False))
                actual = actual.der
        if actual is None:
            return None
        eliminado = actual.reg
        if actual.izq is not None and actual.der is not None:
            # dos hijos: sustituir por el PREDECESOR (máximo del subárbol izquierdo)
            ruta.append((actual, True))
            pred = actual.izq
            while pred.der is not None:
                self.comparaciones += 1
                ruta.append((pred, False))
                pred = pred.der
            actual.clave = pred.clave
            actual.reg = pred.reg
            hijo = pred.izq
            padre, por_izq = ruta[-1]
            if por_izq:
                padre.izq = hijo
            else:
                padre.der = hijo
        else:
            hijo = actual.izq if actual.izq is not None else actual.der
            if not ruta:
                self.raiz = hijo
            else:
                padre, por_izq = ruta[-1]
                if por_izq:
                    padre.izq = hijo
                else:
                    padre.der = hijo
        self.n -= 1
        self._rebalancear(ruta)
        return eliminado

    def rango(self, minimo, maximo, limite=None):
        """Registros con minimo <= clave <= maximo, en orden ascendente.
        Poda subárboles fuera del intervalo: O(log n + m)."""
        resultado = []
        pila = []
        actual = self.raiz
        while pila or actual is not None:
            while actual is not None:
                self.comparaciones += 1
                if actual.clave >= minimo:
                    pila.append(actual)
                    actual = actual.izq
                else:
                    actual = actual.der      # todo el subárbol izquierdo es menor
            if not pila:
                break
            nodo = pila.pop()
            if nodo.clave > maximo:
                break
            resultado.append(nodo.reg)
            if limite is not None and len(resultado) >= limite:
                break
            actual = nodo.der
        return resultado

    def recorrer(self, ascendente=True, limite=None):
        """Recorrido inorden (o inorden inverso) con tope opcional. O(h + m)."""
        resultado = []
        pila = []
        actual = self.raiz
        while pila or actual is not None:
            while actual is not None:
                pila.append(actual)
                actual = actual.izq if ascendente else actual.der
            nodo = pila.pop()
            resultado.append(nodo.reg)
            if limite is not None and len(resultado) >= limite:
                break
            actual = nodo.der if ascendente else nodo.izq
        return resultado

    def minimo(self):
        n = self.raiz
        while n is not None and n.izq is not None:
            n = n.izq
        return n.reg if n is not None else None

    def maximo(self):
        n = self.raiz
        while n is not None and n.der is not None:
            n = n.der
        return n.reg if n is not None else None

    # ------------------------------------------------------------------
    # verificación de invariantes (para pruebas)
    # ------------------------------------------------------------------
    def verificar(self):
        """Comprueba orden BST, alturas correctas y balance en todos los nodos.
        Devuelve la cantidad de nodos. Lanza AssertionError si algo falla."""
        if self.raiz is None:
            assert self.n == 0
            return 0
        # recorrido postorden iterativo
        cuenta = 0
        pila = [(self.raiz, False)]
        previo = None
        # 1) alturas y balance (postorden)
        while pila:
            nodo, visitado = pila.pop()
            if nodo is None:
                continue
            if not visitado:
                pila.append((nodo, True))
                pila.append((nodo.der, False))
                pila.append((nodo.izq, False))
            else:
                hi = nodo.izq.altura if nodo.izq is not None else 0
                hd = nodo.der.altura if nodo.der is not None else 0
                assert nodo.altura == 1 + max(hi, hd), "altura incorrecta"
                assert abs(hi - hd) <= 1, "nodo desbalanceado"
                cuenta += 1
        # 2) orden estricto (inorden)
        pila = []
        actual = self.raiz
        while pila or actual is not None:
            while actual is not None:
                pila.append(actual)
                actual = actual.izq
            nodo = pila.pop()
            if previo is not None:
                assert previo < nodo.clave, "violación del orden BST"
            assert nodo.clave == nodo.reg.codigo, "clave distinta del código"
            previo = nodo.clave
            actual = nodo.der
        assert cuenta == self.n, "contador n incorrecto"
        return cuenta

    def a_texto(self, max_nivel=6):
        """Dibujo ASCII (rotado 90°) con alturas, útil para seguimientos manuales."""
        lineas = []

        def rec(nodo, nivel):
            if nodo is None or nivel > max_nivel:
                return
            rec(nodo.der, nivel + 1)
            lineas.append("    " * nivel + "%s(h=%d)" % (nodo.clave, nodo.altura))
            rec(nodo.izq, nivel + 1)
        rec(self.raiz, 0)
        return "\n".join(lineas)
