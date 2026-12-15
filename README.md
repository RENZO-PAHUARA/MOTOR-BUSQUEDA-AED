# Motor de indexación y búsqueda eficiente

Proyecto integrador de Algoritmos y Estructuras de Datos — UNAJMA.
Python 3.10 o superior. Sin dependencias para el sistema; `matplotlib` solo para los gráficos.

## Estructuras usadas (todas implementadas a mano)

| Estructura | Clave | Requerimientos | Archivo |
|---|---|---|---|
| Árbol AVL | código | RF02 búsqueda exacta, RF03 rango, RF06 ordenado | `estructuras/avl.py` |
| Trie | apellidos | RF04 prefijo | `estructuras/trie.py` |
| Max-Heap | puntaje | RF05 K mejores | `estructuras/heap.py` |

`sistema.py` las integra (RF01, RF07, RF08, RF09, RF10) y `main.py` es el menú.

## Estructura de carpetas

```
persona.py              clase Persona (un registro)
generador.py            genera el CSV ficticio
estructuras/            AVL, Trie y Max-Heap
sistema.py              MotorBusqueda: integra y mantiene consistencia
main.py                 menú de consola
pruebas/                casos de prueba (unittest)
experimentos/           experimentos, soluciones convencionales y gráficos
datos/personas_1000.csv CSV de prueba reducido
resultados/             CSV y gráficos con las mediciones
informe/                informe técnico (PDF) y diagramas
GUIA_SUSTENTACION.md    resumen para explicar el proyecto
```

## Cómo ejecutar

```bash
# 1. Generar el archivo de 1 000 000 de registros (no se sube al repositorio)
python generador.py 1000000 datos/personas_1000000.csv

# 2. Abrir el menú con el CSV pequeño o el grande
python main.py datos/personas_1000.csv
python main.py datos/personas_1000000.csv     # ~20 s de carga

# 3. Pruebas
python -m unittest discover -s pruebas -v

# 4. Experimentos (completo ~10 min, rápido ~10 s) y gráficos
python experimentos/experimentos.py
python experimentos/experimentos.py --rapido
python experimentos/graficos.py
```

## Restricciones respetadas

- Ningún índice usa `dict` o `set`, y no se usan `heapq`, `bisect`, `queue`, `deque`, `sorted()` ni `sort()` en el sistema. (Solo hay `dict` para *mostrar* métricas de tiempo en RF10, no para guardar ni buscar registros.)
- Las listas de Python solo se usan como arreglo (heap, hijos del Trie, resultados).
- Las soluciones convencionales usan un merge sort propio (`experimentos/convencional.py`).
- En `pruebas/` se usa `sorted()` solo como "respuesta correcta" de referencia para verificar el sistema, no como parte de la solución.
