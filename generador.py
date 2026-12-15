"""Generador del conjunto de datos ficticio.

Uso:
    python generador.py 1000000 datos/personas_1000000.csv
    python generador.py 1000 datos/personas_1000.csv --semilla 7

Los códigos son únicos: se toman al azar (sin repetición) del rango
[100000, 100000 + 3*n). Así hay "huecos" y se pueden probar búsquedas
de códigos inexistentes.
"""
import csv
import random
import sys

NOMBRES_H = [
    "Juan", "Carlos", "Pedro", "Luis", "José", "Manuel", "Jorge", "Miguel",
    "Diego", "Andrés", "Fernando", "Ricardo", "Renzo", "Alejandro", "Raúl",
    "Martín", "Hugo", "Kevin", "Nicolás", "Pablo", "Sergio", "Víctor", "Wilber",
    "Franco", "Héctor", "Edwin",
]
NOMBRES_M = [
    "María", "Elena", "Ana", "Lucía", "Rosa", "Carmen", "Sofía", "Valeria",
    "Gabriela", "Patricia", "Camila", "Daniela", "Julia", "Paola", "Isabel",
    "Lorena", "Olga", "Rocío", "Teresa", "Yolanda", "Edith", "Gloria", "Iris",
    "Norma", "Flor", "Ruth",
]

APELLIDOS = [
    "García", "Garay", "Garrido", "Gamarra", "Gonzales", "Gutiérrez", "Quispe",
    "Mamani", "Huamán", "Huamaní", "Condori", "Flores", "Torres", "López",
    "Mendoza", "Rojas", "Sánchez", "Pérez", "Ramírez", "Vargas", "Castillo",
    "Chávez", "Rodríguez", "Díaz", "Romero", "Ramos", "Cruz", "Espinoza",
    "Pahuara", "Ccarhuas", "Palomino", "Pariona", "Pumacayo", "Huarcaya",
    "Sotomayor", "Salazar", "Soto", "Silva", "Medina", "Morales", "Navarro",
    "Ortiz", "Aguilar", "Alarcón", "Benites", "Cárdenas", "Delgado", "Escobar",
    "Fernández", "Infante", "Jiménez", "León", "Núñez", "Oré", "Valencia",
    "Yupanqui", "Zúñiga", "Tito", "Ccoyllo", "Arguedas",
]

CIUDADES = [
    "Andahuaylas", "Abancay", "Cusco", "Lima", "Arequipa", "Ayacucho", "Puno",
    "Huancayo", "Trujillo", "Chiclayo", "Piura", "Ica", "Tacna", "Chincheros",
    "Huancavelica", "Iquitos", "Pucallpa", "Cajamarca", "Huánuco", "Tumbes",
]


def generar(n, ruta, semilla=42):
    rnd = random.Random(semilla)
    codigos = rnd.sample(range(100000, 100000 + 3 * n), n)  # únicos
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["codigo", "nombres", "apellidos", "edad", "ciudad", "puntaje"])
        for c in codigos:
            lista = NOMBRES_H if rnd.random() < 0.5 else NOMBRES_M
            nombres = " ".join(rnd.sample(lista, 2))   # dos nombres distintos
            apellidos = rnd.choice(APELLIDOS) + " " + rnd.choice(APELLIDOS)
            w.writerow([c, nombres, apellidos, rnd.randint(18, 80),
                        rnd.choice(CIUDADES), rnd.randint(0, 1000)])
    return ruta


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    n = int(sys.argv[1])
    ruta = sys.argv[2]
    semilla = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[3] == "--semilla" else 42
    generar(n, ruta, semilla)
    print(f"Generado: {ruta} ({n} registros)")
