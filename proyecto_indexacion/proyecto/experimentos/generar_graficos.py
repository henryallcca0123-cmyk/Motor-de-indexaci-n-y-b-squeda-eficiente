"""Lee resultados/*.json y produce:
   * resultados/resumen_*.csv   (tablas de las mediciones)
   * informe/figuras/*.png      (gráficos y diagramas del informe)
    python experimentos/generar_graficos.py
"""
import csv
import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle   # noqa: E402

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RES = os.path.join(RAIZ, "resultados")
FIG = os.path.join(RAIZ, "informe", "figuras")
os.makedirs(FIG, exist_ok=True)
NS = [1000, 10000, 100000, 500000, 1000000]
NOMB = {1000: "E01", 10000: "E02", 100000: "E03", 500000: "E04", 1000000: "E05"}
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False})
AZUL, NARANJA, VERDE, ROJO, GRIS = "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#7f7f7f"


def cargar():
    return {n: json.load(open(os.path.join(RES, "escenario_%d.json" % n))) for n in NS}


def guardar(fig, nombre):
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, nombre), dpi=170)
    plt.close(fig)


def loglog(ax, titulo, ylabel):
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Cantidad de registros (n)")
    ax.set_ylabel(ylabel)
    ax.set_title(titulo, fontsize=10)
    ax.legend(fontsize=8)


# ----------------------------------------------------------------------------- CSV
def escribir_csv(D):
    def w(nombre, cab, filas):
        with open(os.path.join(RES, nombre), "w", newline="", encoding="utf-8") as f:
            cw = csv.writer(f)
            cw.writerow(cab)
            cw.writerows(filas)

    w("resumen_construccion.csv",
      ["escenario", "n", "lectura_s", "avl_s", "trie_s", "heap_s", "indices_s", "reps",
       "altura_avl", "nodos_trie", "avl_comparaciones", "avl_rotaciones", "heap_comparaciones",
       "mem_registros_MB", "mem_avl_MB", "mem_trie_MB", "mem_heap_MB"],
      [[NOMB[n], n, "%.4f" % D[n]["lectura_s"], "%.4f" % D[n]["avl_s"], "%.4f" % D[n]["trie_s"],
        "%.4f" % D[n]["heap_s"], "%.4f" % D[n]["indices_s"], D[n]["reps_construccion"],
        D[n]["altura_avl"], D[n]["nodos_trie"], D[n]["avl_comparaciones_construccion"],
        D[n]["avl_rotaciones_construccion"], D[n]["heap_comparaciones_construccion"],
        "%.1f" % D[n]["mem_registros_mb"], "%.1f" % D[n]["mem_avl_mb"], "%.1f" % D[n]["mem_trie_mb"],
        "%.1f" % D[n]["mem_heap_mb"]] for n in NS])
    w("resumen_consultas.csv",
      ["escenario", "n", "busq_exist_avl_us", "busq_exist_avl_comp", "busq_exist_seq_us",
       "busq_inexist_avl_us", "busq_inexist_seq_us", "rango100_avl_us", "rango100_avl_comp",
       "rango100_seq_us", "orden1000_avl_us", "orden_completo_avl_s", "orden_completo_sort_s"],
      [[NOMB[n], n, "%.2f" % D[n]["busq_existente_avl_us"], "%.1f" % D[n]["busq_existente_avl_comparaciones"],
        "%.1f" % D[n]["busq_existente_seq_us"], "%.2f" % D[n]["busq_inexistente_avl_us"],
        "%.1f" % D[n]["busq_inexistente_seq_us"], "%.1f" % D[n]["rango_avl_us"],
        "%.1f" % D[n]["rango_avl_comparaciones"], "%.1f" % D[n]["rango_seq_us"],
        "%.1f" % D[n]["orden_primeros1000_avl_us"], "%.4f" % D[n]["orden_completo_avl_s"],
        "%.4f" % D[n]["orden_completo_sort_s"]] for n in NS])
    filas = []
    for n in NS:
        for p in D[n]["prefijos"]:
            filas.append([NOMB[n], n, p["prefijo"], p["resultados"], "%.1f" % p["trie_us"],
                          "%.1f" % p["seq_us"], "%.0f" % p["trie_pasos"]])
    w("resumen_prefijos.csv", ["escenario", "n", "prefijo", "resultados", "trie_us", "secuencial_us",
                               "nodos_visitados_trie"], filas)
    filas = []
    for n in NS:
        for t in D[n]["topk"]:
            filas.append([NOMB[n], n, t["k"], "%.1f" % t["heap_us"], "%.0f" % t["heap_comparaciones"],
                          "%.1f" % t["ordenar_todo_us"]])
    w("resumen_topk.csv", ["escenario", "n", "K", "heap_us", "heap_comparaciones",
                           "ordenar_todo_us"], filas)
    w("resumen_actualizaciones.csv",
      ["escenario", "n", "insercion_us", "actualizacion_us", "eliminacion_us",
       "insercion_avl_comp", "eliminacion_avl_comp", "eliminacion_rotaciones_por_op",
       "verificacion_consistencia_s"],
      [[NOMB[n], n, "%.1f" % D[n]["insercion_us"], "%.1f" % D[n]["actualizacion_us"],
        "%.1f" % D[n]["eliminacion_us"], "%.1f" % D[n]["insercion_avl_comparaciones"],
        "%.1f" % D[n]["eliminacion_avl_comparaciones"], "%.2f" % D[n]["eliminacion_rotaciones_por_op"],
        "%.2f" % D[n]["verificacion_consistencia_s"]] for n in NS])
    ords = json.load(open(os.path.join(RES, "orden_insercion.json")))
    w("resumen_orden_insercion.csv", ["n", "orden", "estructura", "tiempo_s", "altura",
                                      "comparaciones", "rotaciones"],
      [[o["n"], o["orden"], o["estructura"], "%.4f" % o["tiempo_s"], o["altura"], o["comparaciones"],
        o["rotaciones"]] for o in ords])
    return ords


# ----------------------------------------------------------------------------- gráficos
def graficos(D, ords):
    # 1 construcción
    fig, ax = plt.subplots(figsize=(5.2, 3.5))
    ax.plot(NS, [D[n]["avl_s"] for n in NS], "o-", label="AVL (n inserciones)", color=AZUL)
    ax.plot(NS, [D[n]["trie_s"] for n in NS], "s-", label="Trie (n inserciones)", color=NARANJA)
    ax.plot(NS, [D[n]["heap_s"] for n in NS], "^-", label="Heap (heapify, O(n))", color=VERDE)
    ax.plot(NS, [D[n]["lectura_s"] for n in NS], "d--", label="Lectura del CSV", color=GRIS)
    loglog(ax, "Tiempo de construcción de las estructuras", "segundos")
    guardar(fig, "g_construccion.png")

    # 2 búsqueda exacta
    fig, ax = plt.subplots(figsize=(5.2, 3.5))
    ax.plot(NS, [D[n]["busq_existente_avl_us"] for n in NS], "o-", label="AVL, existente", color=AZUL)
    ax.plot(NS, [D[n]["busq_inexistente_avl_us"] for n in NS], "o--", label="AVL, inexistente", color=AZUL, alpha=.6)
    ax.plot(NS, [D[n]["busq_existente_seq_us"] for n in NS], "s-", label="Secuencial, existente", color=ROJO)
    ax.plot(NS, [D[n]["busq_inexistente_seq_us"] for n in NS], "s--", label="Secuencial, inexistente", color=ROJO, alpha=.6)
    loglog(ax, "RF02 · Búsqueda exacta por código", "µs por consulta")
    guardar(fig, "g_busqueda.png")

    # 3 comparaciones de búsqueda vs log2 n
    fig, ax = plt.subplots(figsize=(5.2, 3.5))
    ax.plot(NS, [D[n]["busq_existente_avl_comparaciones"] for n in NS], "o-", label="Comparaciones medidas (AVL)", color=AZUL)
    ax.plot(NS, [math.log2(n) for n in NS], "k--", label="log₂ n")
    ax.plot(NS, [1.44 * math.log2(n) for n in NS], ":", color=GRIS, label="1,44 · log₂ n (cota AVL)")
    ax.set_xscale("log")
    ax.set_xlabel("Cantidad de registros (n)")
    ax.set_ylabel("comparaciones por búsqueda")
    ax.set_title("Comparaciones del AVL frente a log₂ n", fontsize=10)
    ax.legend(fontsize=8)
    guardar(fig, "g_comparaciones.png")

    # 4 rango
    fig, ax = plt.subplots(figsize=(5.2, 3.5))
    ax.plot(NS, [D[n]["rango_avl_us"] for n in NS], "o-", label="AVL (poda por intervalo)", color=AZUL)
    ax.plot(NS, [D[n]["rango_seq_us"] for n in NS], "s-", label="Secuencial", color=ROJO)
    loglog(ax, "RF03 · Intervalo de 101 códigos", "µs por consulta")
    guardar(fig, "g_rango.png")

    # 5 prefijos (Gar, Ma)
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.4), sharey=True)
    for ax, pref in zip(axs, ("Garc", "García T")):
        t = [next(p for p in D[n]["prefijos"] if p["prefijo"] == pref) for n in NS]
        ax.plot(NS, [x["trie_us"] for x in t], "o-", label="Trie", color=AZUL)
        ax.plot(NS, [x["seq_us"] for x in t], "s-", label="Secuencial", color=ROJO)
        loglog(ax, "Prefijo «%s»" % pref, "µs por consulta")
    axs[1].set_ylabel("")
    fig.suptitle("RF04 · Búsqueda por prefijo de apellidos", fontsize=10)
    guardar(fig, "g_prefijo.png")

    # 6 top-K
    fig, ax = plt.subplots(figsize=(5.2, 3.5))
    for k, mk, col in ((10, "o", AZUL), (100, "^", VERDE), (1000, "d", NARANJA)):
        ax.plot(NS, [next(t for t in D[n]["topk"] if t["k"] == k)["heap_us"] for n in NS],
                mk + "-", label="Heap, K=%d" % k, color=col)
    ax.plot(NS, [D[n]["topk"][0]["ordenar_todo_us"] for n in NS], "s-", label="Ordenar todo (merge sort)", color=ROJO)
    loglog(ax, "RF05 · Los K mejores puntajes", "µs por consulta")
    guardar(fig, "g_topk.png")

    # 7 recuperación ordenada completa
    fig, ax = plt.subplots(figsize=(5.2, 3.5))
    ax.plot(NS, [D[n]["orden_completo_avl_s"] for n in NS], "o-", label="Recorrido inorden del AVL", color=AZUL)
    ax.plot(NS, [D[n]["orden_completo_sort_s"] for n in NS], "s-", label="Ordenar todo (merge sort)", color=ROJO)
    loglog(ax, "RF06 · Listado completo ordenado por código", "segundos")
    guardar(fig, "g_orden.png")

    # 8 memoria
    fig, ax = plt.subplots(figsize=(5.2, 3.5))
    base = [0] * len(NS)
    partes = (("mem_registros_mb", "Registros (datos)", GRIS), ("mem_avl_mb", "AVL", AZUL),
              ("mem_trie_mb", "Trie", NARANJA), ("mem_heap_mb", "Heap", VERDE))
    xs = range(len(NS))
    for clave, nombre, col in partes:
        vals = [max(0, D[n][clave]) for n in NS]
        ax.bar(xs, vals, bottom=base, label=nombre, color=col)
        base = [b + v for b, v in zip(base, vals)]
    ax.set_xticks(list(xs))
    ax.set_xticklabels(["%s\n%s" % (NOMB[n], format(n, ",").replace(",", " ")) for n in NS], fontsize=8)
    ax.set_ylabel("MB (incremento de memoria residente)")
    ax.set_title("Consumo de memoria por componente", fontsize=10)
    ax.legend(fontsize=8)
    guardar(fig, "g_memoria.png")

    # 9 inserción / actualización / eliminación
    fig, ax = plt.subplots(figsize=(5.2, 3.5))
    ax.plot(NS, [D[n]["insercion_us"] for n in NS], "o-", label="Inserción (AVL+Trie+Heap)", color=AZUL)
    ax.plot(NS, [D[n]["actualizacion_us"] for n in NS], "^-", label="Actualización", color=VERDE)
    ax.plot(NS, [D[n]["eliminacion_us"] for n in NS], "s-", label="Eliminación (AVL+Trie+Heap)", color=ROJO)
    loglog(ax, "RF07-RF09 · Costo por operación", "µs por operación")
    guardar(fig, "g_actualizaciones.png")

    # 10 orden de inserción: altura
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.4))
    for orden, mk, col in (("aleatorio", "o", AZUL), ("ascendente", "s", ROJO)):
        sel = [o for o in ords if o["estructura"] == "AVL" and o["orden"] == orden]
        axs[0].plot([o["n"] for o in sel], [o["altura"] for o in sel], mk + "-", color=col, label="AVL, " + orden)
    sel = [o for o in ords if o["estructura"] == "BST sin balancear" and o["orden"] == "ascendente"]
    axs[0].plot([o["n"] for o in sel], [o["altura"] for o in sel], "x--", color="k", label="BST sin balancear, ascendente")
    sel = [o for o in ords if o["estructura"] == "BST sin balancear" and o["orden"] == "aleatorio"]
    axs[0].plot([o["n"] for o in sel], [o["altura"] for o in sel], "+--", color=GRIS, label="BST sin balancear, aleatorio")
    loglog(axs[0], "Altura final del árbol", "altura (nodos)")
    for orden, mk, col in (("aleatorio", "o", AZUL), ("ascendente", "s", ROJO), ("descendente", "^", VERDE)):
        sel = [o for o in ords if o["estructura"] == "AVL" and o["orden"] == orden]
        axs[1].plot([o["n"] for o in sel], [o["tiempo_s"] for o in sel], mk + "-", color=col, label="AVL, " + orden)
    sel = [o for o in ords if o["estructura"] == "BST sin balancear" and o["orden"] == "ascendente"]
    axs[1].plot([o["n"] for o in sel], [o["tiempo_s"] for o in sel], "x--", color="k", label="BST sin balancear, ascendente")
    loglog(axs[1], "Tiempo de construcción", "segundos")
    fig.suptitle("Comportamiento ante distintos órdenes de inserción", fontsize=10)
    guardar(fig, "g_orden_insercion.png")


# ----------------------------------------------------------------------------- diagramas
def calcular_altura(t):
    return 0 if t is None else 1 + max(calcular_altura(t[1]), calcular_altura(t[2]))


def dibujar_arbol(ax, arbol, marcas=None, titulo="", mostrar_h=True, xoff=0.0):
    """arbol = (clave, izq, der). marcas = {clave: color}. Posición x = rango inorden."""
    marcas = marcas or {}
    pos = {}
    cont = [0]

    def rec(t, prof):
        if t is None:
            return
        rec(t[1], prof + 1)
        pos[t[0]] = (cont[0] + xoff, -prof)
        cont[0] += 1
        rec(t[2], prof + 1)
    rec(arbol, 0)

    def aristas(t):
        if t is None:
            return
        for h in (t[1], t[2]):
            if h is not None:
                x1, y1 = pos[t[0]]
                x2, y2 = pos[h[0]]
                ax.plot([x1, x2], [y1, y2], "-", color="#555", lw=1, zorder=1)
                aristas(h)
    aristas(arbol)

    def nodos(t):
        if t is None:
            return
        x, y = pos[t[0]]
        col = marcas.get(t[0], "#ffffff")
        ax.add_patch(Circle((x, y), 0.36, facecolor=col, edgecolor="#222", lw=1.2, zorder=2))
        ax.text(x, y, str(t[0]), ha="center", va="center", fontsize=9, zorder=3, fontweight="bold")
        if mostrar_h:
            ax.text(x + 0.42, y + 0.30, "h=%d" % calcular_altura(t), fontsize=6.5, color="#a00", zorder=3)
        nodos(t[1])
        nodos(t[2])
    nodos(arbol)
    ax.set_title(titulo, fontsize=8.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(xoff - 0.8, xoff + cont[0] - 0.2)
    prof_max = calcular_altura(arbol)
    ax.set_ylim(-prof_max + 0.4, 0.8)


def diagramas_avl():
    H = lambda c, i=None, d=None: (c, i, d)
    # secuencia de ejemplo del informe: 50, 30, 70, 20, 10, 80, 90
    a = H(50, H(30, H(20, H(10))), H(70))
    b = H(50, H(20, H(10), H(30)), H(70))
    c = H(50, H(20, H(10), H(30)), H(70, None, H(80, None, H(90))))
    d = H(50, H(20, H(10), H(30)), H(80, H(70), H(90)))
    AM, VE = "#ffd966", "#b6d7a8"
    fig, axs = plt.subplots(1, 4, figsize=(10, 2.9))
    dibujar_arbol(axs[0], a, {30: "#f4b6b6", 20: AM, 10: AM}, "① Tras insertar 10\nz=30 (FE=+2), y=20, x=10")
    dibujar_arbol(axs[1], b, {20: VE}, "② Rotación simple derecha en 30 (LL)\nnueva raíz del subárbol: 20")
    dibujar_arbol(axs[2], c, {70: "#f4b6b6", 80: AM, 90: AM}, "③ Tras insertar 90\nz=70 (FE=−2), y=80, x=90")
    dibujar_arbol(axs[3], d, {80: VE}, "④ Rotación simple izquierda en 70 (RR)\nárbol final")
    guardar(fig, "d_avl_traza.png")

    antes = H(50, H(20, H(10), H(30)), H(80, H(70), H(90)))
    despues = H(30, H(20, H(10)), H(80, H(70), H(90)))
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9))
    dibujar_arbol(axs[0], antes, {50: "#f4b6b6", 30: AM}, "Eliminar 50 (dos hijos)\npredecesor = 30 (máximo del subárbol izq.)")
    dibujar_arbol(axs[1], despues, {30: VE}, "Resultado: 30 ocupa el lugar de 50\nalturas ya balanceadas, sin rotación")
    guardar(fig, "d_avl_borrado.png")


def diagrama_trie():
    palabras = ["garay", "garcia", "garrido", "gomez", "quispe", "quiroz"]
    raiz = {}
    for p in palabras:
        n = raiz
        for ch in p:
            n = n.setdefault(ch, {})
        n["$"] = {}
    ancho = {}

    def medir(n, id_):
        hijos = [k for k in n if k != "$"]
        if not hijos:
            ancho[id_] = 1
            return 1
        w = 0
        for k in hijos:
            w += medir(n[k], id_ + k)
        ancho[id_] = max(w, 1)
        return ancho[id_]
    medir(raiz, "")
    fig, ax = plt.subplots(figsize=(8.6, 3.6))

    def dibujar(n, id_, x0, prof, etiqueta):
        w = ancho[id_]
        x = x0 + w / 2.0
        hijos = sorted(k for k in n if k != "$")
        terminal = "$" in n
        cx = x0
        for k in hijos:
            wh = ancho[id_ + k]
            xh = cx + wh / 2.0
            ax.plot([x, xh], [-prof, -prof - 1], color="#555", lw=1, zorder=1)
            dibujar(n[k], id_ + k, cx, prof + 1, k)
            cx += wh
        ax.add_patch(Circle((x, -prof), 0.30, facecolor="#b6d7a8" if terminal else "white",
                            edgecolor="#222", lw=1.2, zorder=2))
        ax.text(x, -prof, etiqueta, ha="center", va="center", fontsize=8.5, fontweight="bold", zorder=3)
    dibujar(raiz, "", 0, 0, "∅")
    ax.set_xlim(-0.5, ancho[""] + 0.5)
    ax.set_ylim(-9.0, 0.7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Trie con los apellidos: Garay, García, Garrido, Gómez, Quispe, Quiroz\n"
                 "(verde = nodo terminal: guarda la lista enlazada de registros con ese apellido)", fontsize=8.5)
    guardar(fig, "d_trie.png")


def diagrama_heap():
    puntajes = [(100328, 1000), (100376, 998), (100563, 998), (100011, 930), (100207, 905),
                (100090, 871), (100455, 840)]
    pos = {0: (3.5, 0), 1: (1.5, -1), 2: (5.5, -1), 3: (0.5, -2), 4: (2.5, -2), 5: (4.5, -2), 6: (6.5, -2)}
    fig, ax = plt.subplots(figsize=(8, 3.9))
    for i in range(1, 7):
        p = (i - 1) // 2
        ax.plot([pos[p][0], pos[i][0]], [pos[p][1] - 0.0, pos[i][1]], color="#555", lw=1, zorder=1)
    for i, (cod, pt) in enumerate(puntajes):
        x, y = pos[i]
        ax.add_patch(Circle((x, y), 0.46, facecolor="#cfe2f3", edgecolor="#222", lw=1.2, zorder=2))
        ax.text(x, y + 0.08, str(pt), ha="center", va="center", fontsize=9, fontweight="bold", zorder=3)
        ax.text(x, y - 0.22, str(cod), ha="center", va="center", fontsize=6.5, zorder=3)
    # arreglo
    for i, (cod, pt) in enumerate(puntajes):
        x = 0.3 + i * 1.0
        ax.add_patch(Rectangle((x, -3.9), 0.95, 0.8, facecolor="#fff2cc", edgecolor="#222", zorder=2))
        ax.text(x + 0.475, -3.35, str(pt), ha="center", va="center", fontsize=8.5, fontweight="bold")
        ax.text(x + 0.475, -3.65, "pos_heap=%d" % i, ha="center", va="center", fontsize=6)
    ax.text(-0.1, -4.25, "Arreglo a[0..n-1]: el hijo de i está en 2i+1 y 2i+2; cada Registro guarda su propia posición (pos_heap).",
            fontsize=7.5)
    ax.set_xlim(-0.6, 7.8)
    ax.set_ylim(-4.5, 0.8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Heap máximo por puntaje (empates: menor código primero)", fontsize=9)
    guardar(fig, "d_heap.png")


def caja(ax, x, y, w, h, texto, color, fs=8.5, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor=color, edgecolor="#333", lw=1.2, zorder=2))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=fs, zorder=3,
            fontweight="bold" if bold else "normal")


def flecha(ax, x1, y1, x2, y2, texto="", color="#333", estilo="-|>", off=(0, 0)):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle=estilo, color=color, lw=1.2), zorder=1)
    if texto:
        ax.text((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], texto, fontsize=7, ha="center", color=color)


def diagrama_arquitectura():
    fig, ax = plt.subplots(figsize=(9, 5.6))
    caja(ax, 2.6, 5.0, 3.8, 0.7, "Menú de consola (motor/menu.py)", "#eeeeee", bold=True)
    caja(ax, 2.6, 3.9, 3.8, 0.75, "Sistema (fachada)  ·  motor/sistema.py\nvalida · coordina · mantiene la consistencia", "#d9ead3", bold=True)
    caja(ax, 0.1, 2.0, 2.5, 1.2, "ArbolAVL\nclave = código\nRF02 · RF03 · RF06", "#cfe2f3", bold=True)
    caja(ax, 3.2, 2.0, 2.5, 1.2, "Trie\napellidos normalizados\nRF04", "#fce5cd", bold=True)
    caja(ax, 6.3, 2.0, 2.5, 1.2, "HeapMaximo\nclave = puntaje\nRF05", "#ead1dc", bold=True)
    caja(ax, 1.4, 0.2, 6.0, 1.0, "Registro (único objeto por persona, compartido por las tres estructuras)\n"
         "codigo · nombres · apellidos · edad · ciudad · puntaje\n"
         "ganchos: pos_heap · t_prev · t_next · t_nodo", "#fff2cc", fs=8)
    flecha(ax, 4.5, 5.0, 4.5, 4.65)
    flecha(ax, 3.2, 3.9, 1.4, 3.2)
    flecha(ax, 4.5, 3.9, 4.45, 3.2)
    flecha(ax, 5.8, 3.9, 7.5, 3.2)
    for x in (1.35, 4.45, 7.55):
        flecha(ax, x, 2.0, 2.2 + (x - 1.35) * 0.85, 1.2, "referencia", "#666", off=(0.0, 0.0))
    flecha(ax, 6.5, 1.2, 6.5, 2.0, "pos_heap", "#a00", off=(-0.5, 0))
    flecha(ax, 3.3, 1.2, 3.6, 2.0, "t_nodo · t_prev · t_next", "#a00", off=(-0.95, 0.0))
    ax.set_xlim(-0.2, 9.2)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("Arquitectura del sistema: tres índices sobre los mismos registros", fontsize=10)
    guardar(fig, "d_arquitectura.png")


def main():
    D = cargar()
    ords = escribir_csv(D)
    graficos(D, ords)
    diagramas_avl()
    diagrama_trie()
    diagrama_heap()
    diagrama_arquitectura()
    print("CSV y figuras generados en", RES, "e", FIG)


if __name__ == "__main__":
    main()
