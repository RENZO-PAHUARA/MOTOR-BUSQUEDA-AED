# Guía rápida para la sustentación

## 1. La idea en 30 segundos

> "Guardamos 1 000 000 de personas en **tres estructuras**, cada una ordenada por un campo distinto,
> porque cada consulta necesita un orden distinto:
> el **AVL** ordena por **código** (búsqueda exacta, rango y listado ordenado),
> el **Trie** organiza por **apellidos** (búsqueda por prefijo) y
> el **Max-Heap** mantiene arriba el **mayor puntaje** (K mejores).
> Las tres comparten los mismos objetos `Persona`, y `sistema.py` se encarga de que
> insertar, actualizar o eliminar se refleje en las tres."

## 2. Qué estructura resuelve qué

| RF | Operación | Estructura | Complejidad | Sin estructura |
|---|---|---|---|---|
| RF01 | Cargar e indexar | las 3 | AVL O(n log n), Trie O(n·L), Heap O(n) | — |
| RF02 | Buscar por código | AVL | O(log n) | O(n) |
| RF03 | Rango de códigos | AVL | O(log n + k) | O(n) |
| RF04 | Prefijo de apellido | Trie | O(m + tamaño del subárbol) | O(n·m) |
| RF05 | K mejores puntajes | Max-Heap | O(K log n) | O(n log n) |
| RF06 | Listar ordenado | AVL (inorden) | O(n), ya está ordenado | O(n log n) |
| RF07 | Insertar | las 3 | O(log n + L) | — |
| RF08 | Actualizar | las que cambian | O(log n + L) | — |
| RF09 | Eliminar | las 3 | O(log n + L) | — |

n = registros, k = resultados, m = largo del prefijo, L = largo del apellido, K = cuántos mejores.

## 3. Cada estructura en una frase (y dónde está el código)

**AVL** (`estructuras/avl.py`): árbol binario de búsqueda (izquierda menor, derecha mayor)
que se **auto-balancea**. Cada nodo guarda su altura; si el balance (altura izq − altura der)
llega a ±2, se rota. Así la altura queda en ~log₂(n): con 1 000 000 de registros, **24 niveles**.
- `_insertar` → baja como en un ABB y al volver llama a `_rebalancear`.
- `_rebalancear` → los 4 casos: LL, RR, LR, RL.
- `buscar` → un solo camino de la raíz hacia abajo.
- `_rango` → poda: si `a < código` baja a la izquierda; si `código < b` baja a la derecha.
- `_inorden` → izquierda, nodo, derecha = orden ascendente.

**Trie** (`estructuras/trie.py`): árbol donde cada nodo es una letra. Todos los apellidos
que empiezan con "gar" están debajo del mismo nodo: se bajan 3 niveles y se recoge ese subárbol.
Los hijos están en una **lista ordenada** (no se permite `dict`), así los resultados salen en orden alfabético.
- `insertar` → recorre letra por letra, crea las que faltan.
- `buscar_prefijo` → baja por el prefijo y luego `_recolectar` (DFS).
- `eliminar` → quita a la persona y **poda** los nodos que quedan vacíos.

**Max-Heap** (`estructuras/heap.py`): árbol binario completo guardado en un **arreglo**.
Regla: padre ≥ hijos, así el máximo siempre está en la posición 0.
- padre(i) = (i−1)//2, hijos = 2i+1 y 2i+2.
- `_subir` (al insertar) y `_bajar` (al extraer el máximo).
- `construir` → heapify de Floyd, **O(n)**: más rápido que insertar uno por uno.
- `top_k` → saca K máximos (O(K log n)) y luego los vuelve a meter.

## 4. Cómo se mantiene la consistencia (`sistema.py`)

- El **AVL guarda los objetos Persona**; el **Trie guarda referencias** a esos mismos objetos.
  Si cambia la edad o la ciudad, ya se ve en ambos.
- **Cambia el apellido** → `trie.eliminar(p)`, se cambia, `trie.insertar(p)`.
- **Cambia el puntaje** → se mete una tupla nueva al heap; la vieja queda **obsoleta**.
- **Eliminar** → se saca del AVL y del Trie; en el heap se hace **eliminación perezosa**.

**¿Por qué eliminación perezosa?** Encontrar una tupla dentro del heap cuesta O(n),
porque el heap no está ordenado por código. Entonces se deja ahí, y cuando `top_k` la saca
pregunta al AVL "¿este código existe y tiene este puntaje?". Si no, se descarta.
Si más de la mitad del heap es basura, se reconstruye en O(n) (`_limpiar_heap_si_hace_falta`).

## 5. Seguimientos manuales (ya verificados con el programa)

**AVL – insertar 50, 20, 70, 10, 30, 25**

```
Después de 50,20,70,10,30:        Al insertar 25 (va a la izq. de 30):
        50                                50   ← balance = +2 (izq. pesada)
       /  \                              /  \
     20    70                          20    70  ← 20 tiene balance −1
    /  \                              /  \
  10    30                          10    30
                                          /
                                        25
Caso LR: rotar a la izquierda en 20 y luego a la derecha en 50:
            30
          /    \
        20      50
       /  \       \
     10    25      70          (2 rotaciones)
```

**AVL – luego eliminar 10, 70 y 50**: al quitar 50, el nodo 30 queda con balance +2 y su hijo 20
con −1 → caso LR otra vez → la raíz pasa a ser **25** con hijos 20 y 30.

**Max-Heap – arreglo [980, 920, 850, 760, 810], insertar 990**

```
990 entra en la posición 5. Padre = (5−1)//2 = 2 (850) → intercambia.
Ahora en posición 2. Padre = 0 (980) → intercambia.
Resultado: [990, 920, 980, 760, 810, 850]
```
**Extraer máximo**: sale 990, el último (850) va a la raíz y baja: sus hijos son 920 y 980,
el mayor es 980 → intercambia. Resultado: `[980, 920, 850, 760, 810]`.

**Trie – insertar "Garay", "García", "Garrido"**: comparten g→a→r. Bajo la "r" quedan
tres hijos en orden: a (garay), c (garcía), r (garrido). Buscar "Gar" = bajar 3 nodos y
recoger los tres subárboles. Si se elimina a la única persona "Garrido", se borran los
nodos r-i-d-o que quedaron vacíos.

## 6. Resultados para recordar (1 000 000 de registros)

Ver `resultados/` e informe. Lo importante para explicar:
- Búsqueda exacta: el AVL hace ~19 comparaciones (10 µs); la secuencial ~550 000 (112 ms).
  Eso es log₂(n) contra n: unas 11 000 veces más rápido.
- Rango de 100 registros: 0,12 ms contra 200 ms. Prefijo "Gar…": 2 ms contra 263 ms.
- Top 10: 0,26 ms con heap contra 6,5 s ordenando todo con merge sort.
- Duplicar n agrega **una** comparación al AVL, pero duplica el trabajo secuencial.
- Con datos en orden ascendente, un ABB sin balanceo llega a altura = n (se vuelve lista);
  el AVL queda en altura log₂(n). Por eso se eligió AVL.
- El heap se construye en O(n), por eso es la estructura más rápida de construir.
- Para muy pocos datos (1 000) la diferencia es pequeña: el costo fijo pesa más.
- Curiosidad: el AVL con datos ascendentes queda **más bajo** (17) que con datos al azar (20)
  en 100 000 registros, porque las rotaciones lo dejan casi perfecto.

## 7. Preguntas probables

**¿Por qué AVL y no tabla hash?** La hash da O(1) en búsqueda exacta, pero **no sirve para
rango ni para listar en orden** (dispersa las claves). El AVL resuelve RF02, RF03 y RF06 con una sola estructura.

**¿Por qué no un ABB normal?** Si los códigos llegan ordenados, se degenera en una lista: O(n).

**¿Por qué no ordenar la lista una vez y usar búsqueda binaria?** Buscar sería O(log n), pero
**insertar o eliminar cuesta O(n)** (hay que mover elementos). El AVL inserta en O(log n).

**¿Por qué Trie para prefijos?** Los apellidos con el mismo prefijo quedan agrupados.
En el AVL están ordenados por código, no por apellido, así que habría que revisarlos todos.

**¿Por qué heap y no ordenar por puntaje?** Ordenar todo es O(n log n) cada vez. El heap da
los K mejores en O(K log n) y además soporta inserciones en O(log n).

**¿Cuándo dejaría de convenir?**
- AVL: si casi nunca se inserta, un arreglo ordenado + búsqueda binaria ocupa menos memoria.
  Si los datos no caben en RAM, conviene un **árbol B / B+** (menos accesos a disco).
- Trie: si los textos son muy largos y casi no comparten prefijos, gasta mucha memoria por nodo.
- Heap: si se piden los mejores puntajes muy seguido y hay muchos cambios, se acumulan
  tuplas obsoletas; habría que guardar la posición de cada código en el heap.

**¿Usaron dict?** No en los índices. Solo para mostrar métricas en pantalla (RF10).

## 8. Si el docente pide una modificación

| Pedido | Qué hacer |
|---|---|
| Buscar por **ciudad** con prefijo | Crear un segundo `Trie` que use `persona.ciudad` en vez de `apellidos` (copiar `_clave`). Actualizarlo en `insertar/actualizar/eliminar` del sistema. |
| **K peores** puntajes | Un `MinHeap`: cambiar `>` por `<` en `_mayor`. |
| Rango por **edad** o **puntaje** | Un segundo AVL cuya clave sea `(edad, codigo)` para no tener claves repetidas. |
| Contar registros en un rango | Usar `len(avl.rango(a, b))`; para O(log n) guardar el tamaño del subárbol en cada nodo. |
| Mínimo / máximo código | Bajar siempre a la izquierda / derecha desde la raíz: O(log n). |
| Búsqueda por apellido exacto | `buscar_prefijo` y quedarse con los del nodo final (`nodo.personas`). |
