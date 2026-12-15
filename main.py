"""Menú de consola del Motor de indexación y búsqueda.

Uso:
    python main.py                       (pide la ruta del CSV)
    python main.py datos/personas_1000.csv
"""
import os
import sys

from persona import Persona
from sistema import MotorBusqueda

MAX_MOSTRAR = 20     # para no llenar la pantalla con miles de filas


def mostrar(lista, motor=None):
    for p in lista[:MAX_MOSTRAR]:
        print("  ", p)
    if len(lista) > MAX_MOSTRAR:
        print(f"   ... y {len(lista) - MAX_MOSTRAR} más")
    print(f"   Total: {len(lista)} registro(s)")
    if motor:
        mostrar_metricas(motor)


def mostrar_metricas(motor):
    op = motor.ultima_operacion
    if op:
        print(f"   [{op['operación']}] {op['tiempo (ms)']:.3f} ms, "
              f"{op['comparaciones']} comparaciones")


def leer_entero(mensaje, minimo=None, maximo=None):
    while True:
        try:
            v = int(input(mensaje))
            if (minimo is None or v >= minimo) and (maximo is None or v <= maximo):
                return v
        except ValueError:
            pass
        print("   Valor inválido.")


def opcional(mensaje, entero=False):
    v = input(mensaje).strip()
    if v == "":
        return None
    return int(v) if entero else v


MENU = """
========== MOTOR DE INDEXACIÓN Y BÚSQUEDA ==========
 1. Cargar CSV e indexar               (RF01)
 2. Buscar por código                  (RF02 - AVL)
 3. Buscar por intervalo de códigos    (RF03 - AVL)
 4. Buscar por prefijo de apellidos    (RF04 - Trie)
 5. K mejores puntajes                 (RF05 - Heap)
 6. Listar ordenado por código         (RF06 - AVL)
 7. Insertar registro                  (RF07)
 8. Actualizar registro                (RF08)
 9. Eliminar registro                  (RF09)
10. Información de rendimiento         (RF10)
 0. Salir
===================================================="""


def main():
    motor = MotorBusqueda()
    if len(sys.argv) > 1:
        cargar(motor, sys.argv[1])

    while True:
        print(MENU)
        op = input("Opción: ").strip()

        if op == "1":
            cargar(motor, input("Ruta del CSV: ").strip())

        elif op == "2":
            c = leer_entero("Código: ")
            p = motor.buscar(c)
            print("  ", p if p else "No existe ese código.")
            mostrar_metricas(motor)

        elif op == "3":
            a = leer_entero("Desde código: ")
            b = leer_entero("Hasta código: ")
            mostrar(motor.buscar_rango(a, b), motor)

        elif op == "4":
            mostrar(motor.buscar_prefijo(input("Prefijo de apellido: ").strip()), motor)

        elif op == "5":
            k = leer_entero("K: ", 1)
            mostrar(motor.mejores(k), motor)

        elif op == "6":
            asc = input("¿Ascendente? (s/n): ").strip().lower() != "n"
            cuantos = leer_entero("¿Cuántos mostrar? ", 1)
            mostrar(motor.ordenados(asc, cuantos), motor)

        elif op == "7":
            try:
                p = Persona(leer_entero("Código: "), input("Nombres: "),
                            input("Apellidos: "), leer_entero("Edad: ", 0, 120),
                            input("Ciudad: "), leer_entero("Puntaje (0-1000): ", 0, 1000))
                print("   Insertado." if motor.insertar(p) else "   ERROR: código duplicado.")
            except ValueError as e:
                print("   ERROR:", e)

        elif op == "8":
            c = leer_entero("Código a modificar: ")
            actual = motor.buscar(c)
            if actual is None:
                print("   No existe ese código.")
                continue
            print("   Actual:", actual, "\n   (Enter = dejar igual)")
            ok = motor.actualizar(
                c,
                nombres=opcional("Nombres: "),
                apellidos=opcional("Apellidos: "),
                edad=opcional("Edad: ", True),
                ciudad=opcional("Ciudad: "),
                puntaje=opcional("Puntaje: ", True))
            print("   Actualizado:", motor.buscar(c) if ok else "error")

        elif op == "9":
            c = leer_entero("Código a eliminar: ")
            print("   Eliminado." if motor.eliminar(c) else "   No existe ese código.")

        elif op == "10":
            print("   Tiempos de carga:")
            for k, v in motor.tiempos.items():
                print(f"     {k:<22} {v:.3f} s")
            print("   Estado de las estructuras:")
            for k, v in motor.estadisticas().items():
                print(f"     {k:<36} {v}")
            mostrar_metricas(motor)

        elif op == "0":
            break


def cargar(motor, ruta):
    if not os.path.exists(ruta):
        print("   No existe el archivo:", ruta)
        return
    n = motor.cargar(ruta)
    print(f"   {n} registros leídos.")
    for k, v in motor.tiempos.items():
        print(f"     {k:<22} {v:.3f} s")


if __name__ == "__main__":
    main()
