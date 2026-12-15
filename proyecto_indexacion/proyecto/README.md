# Motor de indexación y búsqueda eficiente de grandes volúmenes de datos

Proyecto integrador de Algoritmos y Estructuras de Datos. Gestiona **1 000 000 de registros** de personas
con tres estructuras de datos propias, integradas sobre los mismos objetos `Registro`:

| Estructura | Índice | Requerimientos |
|---|---|---|
| **Árbol AVL** (`motor/arbol_avl.py`) | código | RF02 búsqueda exacta · RF03 intervalos · RF06 orden · duplicados en RF07 |
| **Trie** (`motor/trie.py`) | apellidos (sin tildes ni mayúsculas) | RF04 prefijos |
| **Heap máximo** (`motor/heap_max.py`) | puntaje | RF05 top-K sin ordenar todo |

Convenciones del curso: altura en nodos (hoja = 1, nulo = 0), nodo balanceado si |h(izq) − h(der)| ≤ 1,
rebalanceo con `restructure(x)` (trinodo) y borrado con dos hijos mediante el **predecesor**.

**Restricciones cumplidas:** el paquete `motor/` solo usa la biblioteca estándar (`csv`, `time`); no usa
`dict`, `set`, `heapq`, `bisect`, `queue`, `collections`, `sorted()` ni `.sort()` (verificado con análisis estático).

## Requisitos
Python 3.10 o superior. Para gráficos e informe: `pip install -r requirements.txt`.

## Ejecución
```bash
# 1) Pruebas (24)
python -m unittest discover -s pruebas -v

# 2) Generar el CSV (reproducible por semilla) y abrir el menú
python generador/generar_csv.py --n 1000000 --salida datos/personas_1M.csv
python -m motor.menu datos/personas_1M.csv        # o con la muestra: datos/muestra_1000.csv

# 3) Evaluación experimental (un proceso por escenario: 1 000 … 1 000 000)
python experimentos/ejecutar_experimentos.py --todos
python experimentos/orden_insercion.py
python experimentos/generar_graficos.py            # CSV de resumen + figuras
python informe/generar_informe.py                  # informe/informe_tecnico.pdf
```
Para ejecutar un solo escenario: `python experimentos/ejecutar_experimentos.py --n 100000`.

## Menú de consola
`1` cargar CSV (RF01) · `2` buscar por código · `3` intervalo · `4` prefijo de apellidos · `5` top-K ·
`6` listado ordenado · `7` insertar · `8` actualizar · `9` eliminar · `10` rendimiento (RF10) ·
`11` verificar consistencia · `12` dibujar el AVL (primeros niveles, con alturas).

## Estructura del repositorio
```
motor/            registro, arbol_avl, trie, heap_max, ordenamiento (solo línea base), sistema, menu
generador/        generar_csv.py
pruebas/          test_estructuras.py (24 pruebas)
experimentos/     ejecutar_experimentos.py, orden_insercion.py, generar_graficos.py
resultados/       escenario_*.json, orden_insercion.json, resumen_*.csv
informe/          generar_informe.py, informe_tecnico.pdf, figuras/
datos/            muestra_1000.csv (el CSV de 1 M se regenera con el generador)
```

## Notas
* Los tiempos de `resultados/` se midieron en un contenedor Linux de 1 núcleo, 4 GB de RAM y Python 3.12.3.
  Repite los experimentos en tu equipo antes de la sustentación: cambian los valores absolutos, no las proporciones.
* Completa en el informe los campos `[COMPLETAR]` (integrantes, enlace al repositorio y las interacciones con IA 3 a 5).
