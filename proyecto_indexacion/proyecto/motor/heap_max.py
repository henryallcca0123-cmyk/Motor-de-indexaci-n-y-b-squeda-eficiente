"""Heap binario máximo por puntaje (RF05: los K mejores puntajes).

* Almacenamiento: lista de Python usada solo como arreglo indexado.
* Orden total: mayor puntaje primero; ante empate, menor código primero
  (así los resultados son deterministas).
* Cada Registro guarda su posición actual (pos_heap) -> eliminar y
  actualizar un registro concreto cuesta O(log n) sin búsqueda previa.
* construir() usa heapify de Floyd en O(n).
* top_k() NO modifica el heap ni ordena todo: explora el heap con una
  "frontera" (otro heap auxiliar de índices). Costo O(K log K).
"""


class HeapMaximo:
    def __init__(self):
        self.a = []
        self.comparaciones = 0
        self.intercambios = 0

    def __len__(self):
        return len(self.a)

    def reiniciar_contadores(self):
        self.comparaciones = 0
        self.intercambios = 0

    @staticmethod
    def _mejor(r1, r2):
        """True si r1 debe estar por encima de r2."""
        if r1.puntaje != r2.puntaje:
            return r1.puntaje > r2.puntaje
        return r1.codigo < r2.codigo

    def _subir(self, i):
        a = self.a
        reg = a[i]
        while i > 0:
            p = (i - 1) >> 1
            self.comparaciones += 1
            if self._mejor(reg, a[p]):
                a[i] = a[p]
                a[i].pos_heap = i
                self.intercambios += 1
                i = p
            else:
                break
        a[i] = reg
        reg.pos_heap = i

    def _bajar(self, i):
        a = self.a
        n = len(a)
        reg = a[i]
        while True:
            h = 2 * i + 1
            if h >= n:
                break
            if h + 1 < n:
                self.comparaciones += 1
                if self._mejor(a[h + 1], a[h]):
                    h += 1
            self.comparaciones += 1
            if self._mejor(a[h], reg):
                a[i] = a[h]
                a[i].pos_heap = i
                self.intercambios += 1
                i = h
            else:
                break
        a[i] = reg
        reg.pos_heap = i

    def insertar(self, reg):
        self.a.append(reg)
        reg.pos_heap = len(self.a) - 1
        self._subir(len(self.a) - 1)

    def construir(self, registros):
        """Heapify de Floyd: O(n). `registros` es una secuencia de Registro."""
        self.a = list(registros)
        for i, r in enumerate(self.a):
            r.pos_heap = i
        for i in range(len(self.a) // 2 - 1, -1, -1):
            self._bajar(i)

    def maximo(self):
        return self.a[0] if self.a else None

    def eliminar(self, reg):
        """Elimina un registro concreto usando su pos_heap. O(log n)."""
        i = reg.pos_heap
        if i < 0 or i >= len(self.a) or self.a[i] is not reg:
            return False
        ultimo = self.a.pop()
        reg.pos_heap = -1
        if ultimo is reg:
            return True
        self.a[i] = ultimo
        ultimo.pos_heap = i
        self._subir(i)
        self._bajar(ultimo.pos_heap)
        return True

    def actualizar_puntaje(self, reg, nuevo):
        """Cambia el puntaje y restablece el orden del heap. O(log n)."""
        reg.puntaje = nuevo
        i = reg.pos_heap
        self._subir(i)
        self._bajar(reg.pos_heap)

    def top_k(self, k):
        """Los K registros de mayor puntaje, de mejor a peor, sin alterar el heap."""
        a = self.a
        n = len(a)
        if k > n:
            k = n
        resultado = []
        if k <= 0:
            return resultado
        frontera = [0]     # heap auxiliar de ÍNDICES del heap principal
        while len(resultado) < k:
            # extraer el mejor de la frontera
            top = frontera[0]
            resultado.append(a[top])
            ult = frontera.pop()
            if frontera:
                frontera[0] = ult
                self._bajar_frontera(frontera, 0)
            for h in (2 * top + 1, 2 * top + 2):
                if h < n:
                    frontera.append(h)
                    self._subir_frontera(frontera, len(frontera) - 1)
        return resultado

    def _subir_frontera(self, f, i):
        a = self.a
        x = f[i]
        while i > 0:
            p = (i - 1) >> 1
            self.comparaciones += 1
            if self._mejor(a[x], a[f[p]]):
                f[i] = f[p]
                i = p
            else:
                break
        f[i] = x

    def _bajar_frontera(self, f, i):
        a = self.a
        n = len(f)
        x = f[i]
        while True:
            h = 2 * i + 1
            if h >= n:
                break
            if h + 1 < n:
                self.comparaciones += 1
                if self._mejor(a[f[h + 1]], a[f[h]]):
                    h += 1
            self.comparaciones += 1
            if self._mejor(a[f[h]], a[x]):
                f[i] = f[h]
                i = h
            else:
                break
        f[i] = x

    def verificar(self):
        a = self.a
        for i in range(len(a)):
            assert a[i].pos_heap == i, "pos_heap desincronizado"
            if i > 0:
                p = (i - 1) >> 1
                assert not self._mejor(a[i], a[p]), "propiedad de heap violada"
        return len(a)
