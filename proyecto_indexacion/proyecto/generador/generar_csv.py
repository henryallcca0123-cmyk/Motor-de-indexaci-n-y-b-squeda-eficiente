"""Generador del conjunto de datos ficticio.

Uso:
    python generador/generar_csv.py --n 1000000 --salida datos/personas_1M.csv
    python generador/generar_csv.py --n 1000 --salida datos/muestra_1000.csv --semilla 7

Códigos únicos garantizados: son la permutación aleatoria de
[inicio, inicio + n).  Con --orden asc o desc salen ordenados (útil para
estudiar el efecto del orden de inserción).
"""

import argparse
import csv
import random
import os

NOMBRES = ["Juan", "María", "Pedro", "Ana", "José", "Luis", "Carmen", "Rosa", "Carlos",
           "Elena", "Miguel", "Lucía", "Jorge", "Sofía", "Diego", "Paola", "Víctor",
           "Gladys", "Hugo", "Milagros", "Ángel", "Yolanda", "Raúl", "Silvia", "Percy",
           "Katherine", "Edwin", "Flor", "Wilber", "Nelly", "Franklin", "Isabel",
           "Manuel", "Teresa", "Fernando", "Beatriz", "Ricardo", "Patricia", "Álvaro",
           "Daniela", "Marco", "Verónica", "Óscar", "Liliana", "Javier", "Rocío"]

APELLIDOS = ["García", "Garay", "Garrido", "Garcés", "Gárate", "Quispe", "Quispe",
             "López", "Mendoza", "Rojas", "Torres", "Flores", "Sánchez", "Pérez",
             "Huamán", "Mamani", "Condori", "Ramos", "Vargas", "Castillo", "Chávez",
             "Salazar", "Ccori", "Ccahuana", "Huaman", "Palomino", "Valenzuela",
             "Zúñiga", "Peña", "Núñez", "Soto", "Delgado", "Cárdenas", "Cusi",
             "Gutiérrez", "Herrera", "Medina", "Ortiz", "Paredes", "Rivera",
             "Salas", "Tapia", "Ugarte", "Vega", "Yupanqui", "Zavala", "Aguilar",
             "Barrientos", "Calderón", "Díaz", "Espinoza", "Farfán", "Guzmán",
             "Ibarra", "Jiménez", "Lara", "Montes", "Navarro", "Olivera", "Poma"]

CIUDADES = ["Lima", "Cusco", "Arequipa", "Andahuaylas", "Abancay", "Ayacucho",
            "Huancayo", "Trujillo", "Chiclayo", "Piura", "Iquitos", "Puno", "Tacna",
            "Cajamarca", "Huaraz", "Ica", "Tarapoto", "Pucallpa", "Juliaca",
            "Huancavelica", "Moquegua", "Tumbes", "Chincha", "Talavera", "Chalhuanca"]


def generar(n, salida, semilla=2026, inicio=100001, orden="aleatorio"):
    rnd = random.Random(semilla)
    codigos = list(range(inicio, inicio + n))
    if orden == "aleatorio":
        rnd.shuffle(codigos)
    elif orden == "desc":
        codigos.reverse()
    carpeta = os.path.dirname(salida)
    if carpeta:
        os.makedirs(carpeta, exist_ok=True)
    with open(salida, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Código", "Nombres", "Apellidos", "Edad", "Ciudad", "Puntaje"])
        for c in codigos:
            nombres = rnd.choice(NOMBRES) + " " + rnd.choice(NOMBRES)
            apellidos = rnd.choice(APELLIDOS) + " " + rnd.choice(APELLIDOS)
            w.writerow([c, nombres, apellidos, rnd.randint(18, 75),
                        rnd.choice(CIUDADES), rnd.randint(0, 1000)])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Genera un CSV de personas ficticias")
    p.add_argument("--n", type=int, default=1000000)
    p.add_argument("--salida", default="datos/personas_1M.csv")
    p.add_argument("--semilla", type=int, default=2026)
    p.add_argument("--inicio", type=int, default=100001)
    p.add_argument("--orden", choices=["aleatorio", "asc", "desc"], default="aleatorio")
    a = p.parse_args()
    generar(a.n, a.salida, a.semilla, a.inicio, a.orden)
    print("Generados %d registros en %s" % (a.n, a.salida))
