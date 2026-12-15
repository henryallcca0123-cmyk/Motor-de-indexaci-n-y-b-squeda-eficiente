"""Menú de consola del motor de indexación.

    python -m motor.menu [ruta_csv]
"""
import sys
import time

from .sistema import Sistema, ErrorValidacion

ENCABEZADO = "%-7s %-22s %-24s %3s %-12s %4s" % (
    "Código", "Nombres", "Apellidos", "Ed", "Ciudad", "Pts")

MENU = """
================ MOTOR DE INDEXACIÓN ================
 1. Cargar e indexar CSV                    (RF01)
 2. Búsqueda exacta por código              (RF02)
 3. Búsqueda por intervalo de códigos       (RF03)
 4. Búsqueda por prefijo de apellidos       (RF04)
 5. Los K mejores puntajes                  (RF05)
 6. Listado ordenado por código             (RF06)
 7. Insertar registro                       (RF07)
 8. Actualizar registro                     (RF08)
 9. Eliminar registro                       (RF09)
10. Información de rendimiento              (RF10)
11. Verificar consistencia de estructuras
12. Mostrar AVL (primeros niveles, con alturas)
 0. Salir
"""


def pedir_entero(msg, minimo=None, maximo=None):
    while True:
        txt = input(msg).strip()
        try:
            v = int(txt)
        except ValueError:
            print("  Valor no válido, escribe un número entero.")
            continue
        if minimo is not None and v < minimo or maximo is not None and v > maximo:
            print("  Fuera de rango.")
            continue
        return v


def mostrar(registros, tope=30):
    if not registros:
        print("  (sin resultados)")
        return
    print(ENCABEZADO)
    for r in registros[:tope]:
        print(r)
    if len(registros) > tope:
        print("  ... y %d más (total %d)" % (len(registros) - tope, len(registros)))


def cronometrar(sistema, funcion, *args):
    sistema.reiniciar_contadores()
    t0 = time.perf_counter()
    res = funcion(*args)
    dt = time.perf_counter() - t0
    return res, dt


def main(argv):
    s = Sistema()
    if len(argv) > 1:
        t = s.cargar_csv(argv[1])
        print("Cargados %d registros en %.3f s" % (t.registros, t.total_s))
    while True:
        print(MENU)
        op = input("Opción: ").strip()
        try:
            if op == "0":
                break
            elif op == "1":
                ruta = input("Ruta del CSV [datos/muestra_1000.csv]: ").strip() or "datos/muestra_1000.csv"
                s = Sistema()
                t = s.cargar_csv(ruta)
                print("  Registros:         %d" % t.registros)
                print("  Lectura del CSV:   %.4f s" % t.lectura_s)
                print("  Construcción AVL:  %.4f s" % t.avl_s)
                print("  Construcción Trie: %.4f s" % t.trie_s)
                print("  Construcción Heap: %.4f s" % t.heap_s)
                print("  Total:             %.4f s" % t.total_s)
            elif op == "2":
                c = pedir_entero("Código: ")
                r, dt = cronometrar(s, s.buscar, c)
                mostrar([r] if r else [])
                print("  tiempo %.1f µs | comparaciones AVL: %d" % (dt * 1e6, s.avl.comparaciones))
            elif op == "3":
                a = pedir_entero("Código mínimo: ")
                b = pedir_entero("Código máximo: ")
                r, dt = cronometrar(s, s.rango, a, b)
                mostrar(r)
                print("  %d registros | tiempo %.1f µs | comparaciones AVL: %d" %
                      (len(r), dt * 1e6, s.avl.comparaciones))
            elif op == "4":
                p = input("Prefijo de apellidos: ")
                r, dt = cronometrar(s, s.prefijo, p)
                mostrar(r)
                print("  %d registros | tiempo %.1f µs | nodos del trie visitados: %d" %
                      (len(r), dt * 1e6, s.trie.pasos))
            elif op == "5":
                k = pedir_entero("K: ", 1)
                r, dt = cronometrar(s, s.top_k, k)
                mostrar(r, tope=50)
                print("  tiempo %.1f µs | comparaciones heap: %d" % (dt * 1e6, s.heap.comparaciones))
            elif op == "6":
                asc = input("¿Ascendente? (s/n) [s]: ").strip().lower() != "n"
                n = pedir_entero("¿Cuántos mostrar? ", 1)
                r, dt = cronometrar(s, s.ordenados, asc, n)
                mostrar(r, tope=n)
                print("  tiempo %.1f µs" % (dt * 1e6))
            elif op == "7":
                c = pedir_entero("Código: ")
                s.insertar(c, input("Nombres: "), input("Apellidos: "),
                           pedir_entero("Edad: "), input("Ciudad: "),
                           pedir_entero("Puntaje (0-1000): "))
                print("  Registro insertado en AVL, Trie y Heap.")
            elif op == "8":
                c = pedir_entero("Código del registro: ")
                r = s.buscar(c)
                if r is None:
                    print("  No existe.")
                    continue
                print("  Deja vacío lo que no quieras cambiar.")
                nombres = input("  Nombres [%s]: " % r.nombres).strip() or None
                apellidos = input("  Apellidos [%s]: " % r.apellidos).strip() or None
                v = input("  Edad [%d]: " % r.edad).strip()
                edad = int(v) if v else None
                ciudad = input("  Ciudad [%s]: " % r.ciudad).strip() or None
                v = input("  Puntaje [%d]: " % r.puntaje).strip()
                puntaje = int(v) if v else None
                s.actualizar(c, nombres, apellidos, edad, ciudad, puntaje)
                print("  Actualizado en todas las estructuras.")
            elif op == "9":
                c = pedir_entero("Código a eliminar: ")
                s.eliminar(c)
                print("  Eliminado de AVL, Trie y Heap.")
            elif op == "10":
                for k, v in s.informe_rendimiento():
                    print("  %-38s %s" % (k, v))
            elif op == "11":
                n = s.verificar_consistencia()
                print("  OK: %d registros, invariantes de AVL, Trie y Heap correctos." % n)
            elif op == "12":
                print(s.avl.a_texto(max_nivel=4))
            else:
                print("  Opción no válida.")
        except ErrorValidacion as e:
            print("  ERROR:", e)
        except ValueError:
            print("  ERROR: valor numérico no válido.")
        except (EOFError, KeyboardInterrupt):
            break


if __name__ == "__main__":
    main(sys.argv)
