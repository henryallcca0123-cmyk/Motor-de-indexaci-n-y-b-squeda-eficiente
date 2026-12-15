"""Evaluación experimental de un escenario (un proceso por escenario).

    python experimentos/ejecutar_experimentos.py --n 100000
    python experimentos/ejecutar_experimentos.py --todos          # E01..E05 (lanza un proceso por escenario)

Cada escenario genera su CSV (semilla fija), construye las tres estructuras
midiendo lectura / AVL / Trie / Heap por separado, y ejecuta las consultas
con las MISMAS entradas para el motor y para las soluciones convencionales.
Resultado: resultados/escenario_<N>.json
"""
import argparse
import json
import os
import random
import subprocess
import sys
import time

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, RAIZ)

from generador.generar_csv import generar                      # noqa: E402
from motor.sistema import Sistema                               # noqa: E402
from motor.ordenamiento import (merge_sort, mejor_puntaje, busqueda_secuencial,   # noqa: E402
                                rango_secuencial, prefijo_secuencial)

ESCENARIOS = [("E01", 1000), ("E02", 10000), ("E03", 100000),
              ("E04", 500000), ("E05", 1000000)]
INICIO = 100001
PREFIJOS = ["Gar", "Garc", "García T", "Ma", "Huam", "Cal", "Zú", "Xyz"]


def rss_mb():
    with open("/proc/self/statm") as f:
        paginas = int(f.read().split()[1])
    return paginas * os.sysconf("SC_PAGE_SIZE") / (1024 * 1024)


def cronometro(fn):
    t0 = time.perf_counter()
    r = fn()
    return r, time.perf_counter() - t0


def construir(registros):
    """Construye un Sistema nuevo midiendo cada fase. Devuelve (sistema, tiempos, rss)."""
    s = Sistema()
    t = {}
    m = {"antes": rss_mb()}
    t0 = time.perf_counter()
    for r in registros:
        s.avl.insertar(r.codigo, r)
    t["avl_s"] = time.perf_counter() - t0
    m["tras_avl"] = rss_mb()
    t0 = time.perf_counter()
    for r in registros:
        s.trie.insertar(r)
    t["trie_s"] = time.perf_counter() - t0
    m["tras_trie"] = rss_mb()
    t0 = time.perf_counter()
    s.heap.construir(registros)
    t["heap_s"] = time.perf_counter() - t0
    m["tras_heap"] = rss_mb()
    return s, t, m


def escenario(n, reps_construccion):
    ruta = os.path.join(RAIZ, "datos", "exp_%d.csv" % n)
    generar(n, ruta, semilla=2026, inicio=INICIO)
    res = {"n": n}

    # ---------------- carga y construcción (RF01) ----------------
    rss0 = rss_mb()
    registros, t_lect = cronometro(lambda: Sistema.leer_csv(ruta))
    rss_lect = rss_mb()
    res["lectura_s"] = t_lect
    res["mem_registros_mb"] = rss_lect - rss0
    tiempos = []
    s = None
    for rep in range(reps_construccion):
        s, t, m = construir(registros)
        tiempos.append(t)
        if rep == 0:
            res["mem_avl_mb"] = m["tras_avl"] - m["antes"]
            res["mem_trie_mb"] = m["tras_trie"] - m["tras_avl"]
            res["mem_heap_mb"] = m["tras_heap"] - m["tras_trie"]
            res["avl_comparaciones_construccion"] = s.avl.comparaciones
            res["avl_rotaciones_construccion"] = s.avl.rotaciones
            res["avl_reestructuraciones_construccion"] = s.avl.reestructuraciones
            res["heap_comparaciones_construccion"] = s.heap.comparaciones
            res["trie_pasos_construccion"] = s.trie.pasos
        if rep < reps_construccion - 1:
            del s
    for clave in ("avl_s", "trie_s", "heap_s"):
        vals = [t[clave] for t in tiempos]
        res[clave] = sum(vals) / len(vals)
        res[clave + "_min"] = min(vals)
        res[clave + "_max"] = max(vals)
    res["indices_s"] = res["avl_s"] + res["trie_s"] + res["heap_s"]
    res["reps_construccion"] = reps_construccion
    res["altura_avl"] = s.avl.altura()
    res["nodos_trie"] = s.trie.nodos
    res["memoria_total_estructuras_mb"] = res["mem_registros_mb"] + res["mem_avl_mb"] + \
        res["mem_trie_mb"] + res["mem_heap_mb"]

    # ---------------- entradas comunes (semilla fija) ----------------
    rnd = random.Random(12345)
    maxcod = INICIO + n - 1
    q = 2000
    existentes = [rnd.randint(INICIO, maxcod) for _ in range(q)]
    inexistentes = [rnd.choice([INICIO - 1 - rnd.randint(0, 5000), maxcod + 1 + rnd.randint(0, 5000)])
                    for _ in range(q)]
    qs = max(5, min(200, 2000000 // n))     # consultas para la línea base secuencial
    res["consultas_motor"] = q
    res["consultas_secuencial"] = qs

    # ---------------- RF02: búsqueda exacta ----------------
    for nombre, lista in (("existente", existentes), ("inexistente", inexistentes)):
        s.avl.reiniciar_contadores()
        t0 = time.perf_counter()
        for c in lista:
            s.buscar(c)
        dt = time.perf_counter() - t0
        res["busq_%s_avl_us" % nombre] = dt / len(lista) * 1e6
        res["busq_%s_avl_comparaciones" % nombre] = s.avl.comparaciones / len(lista)
        sub = lista[:qs]
        t0 = time.perf_counter()
        for c in sub:
            busqueda_secuencial(registros, c)
        dt = time.perf_counter() - t0
        res["busq_%s_seq_us" % nombre] = dt / len(sub) * 1e6

    # ---------------- RF03: intervalos (ancho 100) ----------------
    inicios = [rnd.randint(INICIO, max(INICIO, maxcod - 100)) for _ in range(500)]
    s.avl.reiniciar_contadores()
    t0 = time.perf_counter()
    tot = 0
    for a in inicios:
        tot += len(s.rango(a, a + 100))
    dt = time.perf_counter() - t0
    res["rango_avl_us"] = dt / len(inicios) * 1e6
    res["rango_avl_comparaciones"] = s.avl.comparaciones / len(inicios)
    res["rango_resultados_prom"] = tot / len(inicios)
    sub = inicios[:qs]
    t0 = time.perf_counter()
    for a in sub:
        rango_secuencial(registros, a, a + 100)
    res["rango_seq_us"] = (time.perf_counter() - t0) / len(sub) * 1e6

    # ---------------- RF04: prefijos ----------------
    detalle = []
    for p in PREFIJOS:
        s.trie.reiniciar_contadores()
        reps = 5
        t0 = time.perf_counter()
        for _ in range(reps):
            r = s.prefijo(p)
        t_trie = (time.perf_counter() - t0) / reps
        pasos = s.trie.pasos / reps
        reps_seq = 1 if n >= 100000 else 3
        t0 = time.perf_counter()
        for _ in range(reps_seq):
            r2 = prefijo_secuencial(registros, p)
        t_seq = (time.perf_counter() - t0) / reps_seq
        assert len(r) == len(r2), "trie y secuencial discrepan en '%s'" % p
        detalle.append({"prefijo": p, "resultados": len(r), "trie_us": t_trie * 1e6,
                        "seq_us": t_seq * 1e6, "trie_pasos": pasos})
    res["prefijos"] = detalle

    # ---------------- RF05: top-K ----------------
    topk = []
    reps_sort = 3 if n <= 100000 else 1
    t0 = time.perf_counter()
    for _ in range(reps_sort):
        ordenados = merge_sort(registros, mejor_puntaje)
    t_sort = (time.perf_counter() - t0) / reps_sort
    for k in (10, 100, 1000):
        s.heap.reiniciar_contadores()
        reps = 200
        t0 = time.perf_counter()
        for _ in range(reps):
            r = s.top_k(k)
        t_heap = (time.perf_counter() - t0) / reps
        comp = s.heap.comparaciones / reps
        assert [x.codigo for x in r] == [x.codigo for x in ordenados[:k]], "top-k discrepa"
        topk.append({"k": k, "heap_us": t_heap * 1e6, "heap_comparaciones": comp,
                     "ordenar_todo_us": t_sort * 1e6})
    res["topk"] = topk
    del ordenados

    # ---------------- RF06: recuperación ordenada ----------------
    t0 = time.perf_counter()
    for _ in range(20):
        s.ordenados(True, 1000)
    res["orden_primeros1000_avl_us"] = (time.perf_counter() - t0) / 20 * 1e6
    t0 = time.perf_counter()
    todos = s.ordenados(True)
    res["orden_completo_avl_s"] = time.perf_counter() - t0
    assert len(todos) == n
    t0 = time.perf_counter()
    merge_sort(registros, lambda a, b: a.codigo < b.codigo)
    res["orden_completo_sort_s"] = time.perf_counter() - t0
    del todos

    # ---------------- RF07/08/09: inserción, actualización, eliminación ----------------
    m_ops = 1000
    nuevos = list(range(maxcod + 1, maxcod + 1 + m_ops))
    s.reiniciar_contadores()
    t0 = time.perf_counter()
    for c in nuevos:
        s.insertar(c, "Prueba Insercion", "Zorrilla Quispe", 30, "Lima", rnd.randint(0, 1000))
    res["insercion_us"] = (time.perf_counter() - t0) / m_ops * 1e6
    res["insercion_avl_comparaciones"] = s.avl.comparaciones / m_ops
    res["insercion_heap_comparaciones"] = s.heap.comparaciones / m_ops
    res["insercion_trie_pasos"] = s.trie.pasos / m_ops

    objetivos = [rnd.randint(INICIO, maxcod) for _ in range(m_ops)]
    t0 = time.perf_counter()
    hechas = 0
    for c in objetivos:
        try:
            s.actualizar(c, apellidos="Zorrilla Paz", puntaje=rnd.randint(0, 1000))
            hechas += 1
        except Exception:
            pass
    res["actualizacion_us"] = (time.perf_counter() - t0) / max(1, hechas) * 1e6

    # códigos a borrar: m_ops distintos al azar (sin estructuras auxiliares prohibidas en el motor)
    rnd2 = random.Random(777)
    elegidos = set()
    while len(elegidos) < m_ops:
        elegidos.add(rnd2.randint(INICIO, maxcod))
    s.reiniciar_contadores()
    t0 = time.perf_counter()
    for c in elegidos:
        s.eliminar(c)
    res["eliminacion_us"] = (time.perf_counter() - t0) / m_ops * 1e6
    res["eliminacion_avl_comparaciones"] = s.avl.comparaciones / m_ops
    res["eliminacion_rotaciones_por_op"] = s.avl.rotaciones / m_ops
    res["elementos_final"] = len(s)

    t0 = time.perf_counter()
    s.verificar_consistencia()
    res["verificacion_consistencia_s"] = time.perf_counter() - t0
    res["altura_final_avl"] = s.avl.altura()

    os.remove(ruta)
    return res


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int)
    p.add_argument("--todos", action="store_true")
    p.add_argument("--hasta", type=int, default=1000000, help="con --todos: tamaño máximo")
    a = p.parse_args()
    os.makedirs(os.path.join(RAIZ, "resultados"), exist_ok=True)
    if a.todos:
        for nombre, n in ESCENARIOS:
            if n <= a.hasta:
                print("== %s (%d registros) ==" % (nombre, n), flush=True)
                subprocess.run([sys.executable, os.path.abspath(__file__), "--n", str(n)], check=True)
        return
    n = a.n
    reps = 5 if n <= 10000 else (3 if n <= 100000 else 1)
    res = escenario(n, reps)
    salida = os.path.join(RAIZ, "resultados", "escenario_%d.json" % n)
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, ensure_ascii=False)
    print("  construcción: AVL %.3fs, Trie %.3fs, Heap %.3fs | memoria %.0f MB | -> %s" % (
        res["avl_s"], res["trie_s"], res["heap_s"], res["memoria_total_estructuras_mb"], salida), flush=True)


if __name__ == "__main__":
    main()
