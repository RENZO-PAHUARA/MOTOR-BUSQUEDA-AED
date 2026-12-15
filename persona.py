"""Registro de una persona (una fila del CSV)."""


class Persona:
    # __slots__ evita que cada objeto cree un diccionario interno:
    # ahorra memoria cuando hay 1 000 000 de objetos.
    __slots__ = ("codigo", "nombres", "apellidos", "edad", "ciudad", "puntaje")

    def __init__(self, codigo, nombres, apellidos, edad, ciudad, puntaje):
        self.codigo = int(codigo)
        self.nombres = nombres
        self.apellidos = apellidos
        self.edad = int(edad)
        self.ciudad = ciudad
        self.puntaje = int(puntaje)

    def __repr__(self):
        return (f"{self.codigo} | {self.nombres} {self.apellidos} | "
                f"{self.edad} años | {self.ciudad} | {self.puntaje} pts")
