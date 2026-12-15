"""Genera informe/Informe_Tecnico.pdf en formato APA 7.a edición (trabajo de estudiante).

Formato aplicado: Times New Roman 12 (Liberation Serif, métricamente idéntica),
doble espacio, márgenes de 2,54 cm, sangría de 1,27 cm en la primera línea,
texto alineado a la izquierda, número de página arriba a la derecha,
títulos de nivel 1 a 3 según APA, tablas y figuras con número en negrita y
título en cursiva, y referencias con sangría francesa.
"""
import csv
import os
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
RES = os.path.join(RAIZ, "resultados")
DIA = os.path.join(AQUI, "diagramas")

L = "/usr/share/fonts/truetype/liberation/"
pdfmetrics.registerFont(TTFont("TNR", L + "LiberationSerif-Regular.ttf"))
pdfmetrics.registerFont(TTFont("TNR-B", L + "LiberationSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("TNR-I", L + "LiberationSerif-Italic.ttf"))
pdfmetrics.registerFont(TTFont("TNR-BI", L + "LiberationSerif-BoldItalic.ttf"))
pdfmetrics.registerFont(TTFont("Mono", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"))
registerFontFamily("TNR", normal="TNR", bold="TNR-B", italic="TNR-I", boldItalic="TNR-BI")

NEGRO = colors.black
DOBLE = 24          # 12 pt a doble espacio
SANGRIA = 1.27 * cm

CUERPO = ParagraphStyle("c", fontName="TNR", fontSize=12, leading=DOBLE, alignment=TA_JUSTIFY,
                        firstLineIndent=SANGRIA, spaceAfter=0, textColor=NEGRO)
H1 = ParagraphStyle("h1", fontName="TNR-B", fontSize=12, leading=DOBLE, alignment=TA_CENTER,
                    keepWithNext=1)
H2 = ParagraphStyle("h2", fontName="TNR-B", fontSize=12, leading=DOBLE, alignment=TA_LEFT,
                    keepWithNext=1)
H3 = ParagraphStyle("h3", fontName="TNR-BI", fontSize=12, leading=DOBLE, alignment=TA_LEFT,
                    keepWithNext=1)
NUM = ParagraphStyle("num", fontName="TNR-B", fontSize=12, leading=DOBLE, alignment=TA_LEFT)
TIT = ParagraphStyle("tit", fontName="TNR-I", fontSize=12, leading=DOBLE, alignment=TA_LEFT,
                     spaceAfter=4)
CEL = ParagraphStyle("t", fontName="TNR", fontSize=10, leading=12.5)
CELB = ParagraphStyle("tb", parent=CEL, fontName="TNR-B")
CODIGO = ParagraphStyle("code", fontName="Mono", fontSize=8.5, leading=11,
                        leftIndent=SANGRIA, spaceBefore=6, spaceAfter=12)
REF = ParagraphStyle("ref", fontName="TNR", fontSize=12, leading=DOBLE, alignment=TA_LEFT,
                     leftIndent=SANGRIA, firstLineIndent=-SANGRIA)

story = []
nfig = [0]
ntab = [0]


def nb(t):
    """Espacio no separable en números como 1 000 000 (no se cortan de línea)."""
    return re.sub(r"(?<=\d) (?=\d{3}\b)", " ", t)


def p(t):
    story.append(Paragraph(nb(t), CUERPO))


def h1(t):
    story.append(Paragraph(t, H1))


def h2(t):
    story.append(Paragraph(t, H2))


def h3(t):
    story.append(Paragraph(t, H3))


def juntar(bloque):
    """Si lo anterior es un título, lo mete en el mismo bloque (evita títulos huérfanos)."""
    previos = []
    while story and isinstance(story[-1], Paragraph) and story[-1].style in (H1, H2, H3):
        previos.insert(0, story.pop())
    story.append(KeepTogether(previos + bloque))


def tabla(filas, anchos, titulo):
    """Tabla APA: 'Tabla N' en negrita, título en cursiva, solo líneas horizontales."""
    datos = [[Paragraph(nb(str(c)), CELB if i == 0 else CEL) for c in fila]
             for i, fila in enumerate(filas)]
    t = Table(datos, colWidths=[a * cm for a in anchos], repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.8, NEGRO),
        ("LINEBELOW", (0, 0), (-1, 0), 0.5, NEGRO),
        ("LINEBELOW", (0, -1), (-1, -1), 0.8, NEGRO),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    ntab[0] += 1
    juntar([Spacer(1, 6), Paragraph(f"Tabla {ntab[0]}", NUM), Paragraph(titulo, TIT), t,
            Spacer(1, 14)])


def figura(ruta, ancho_cm, titulo):
    """Figura APA: 'Figura N' en negrita y título en cursiva, encima de la imagen."""
    from reportlab.lib.utils import ImageReader
    w, h = ImageReader(ruta).getSize()
    nfig[0] += 1
    img = Image(ruta, width=ancho_cm * cm, height=ancho_cm * cm * h / w)
    juntar([Spacer(1, 6), Paragraph(f"Figura {nfig[0]}", NUM), Paragraph(titulo, TIT), img,
            Spacer(1, 14)])


def codigo(texto):
    story.append(Preformatted(texto.strip("\n"), CODIGO))


def leer(n):
    with open(os.path.join(RES, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(x, d=2):
    s = f"{float(x):,.{d}f}"
    return s.replace(",", " ").replace(".", ",")


CONS, BUS, CMP, MEM, ORD = (leer("construccion.csv"), leer("busquedas.csv"),
                            leer("comparativas.csv"), leer("memoria.csv"),
                            leer("orden_insercion.csv"))


def bus(n, tipo):
    for r in BUS:
        if int(r["n"]) == n and r["tipo"] == tipo:
            return r


def cmpf(n, op):
    for r in CMP:
        if int(r["n"]) == n and r["operacion"].startswith(op):
            return r


TITULO = "Motor de Indexación y Búsqueda Eficiente de Grandes Volúmenes de Datos"

# =====================================================================
# PORTADA (trabajo de estudiante, APA 7)
# =====================================================================
C = ParagraphStyle("cen", fontName="TNR", fontSize=12, leading=DOBLE, alignment=TA_CENTER)
CB = ParagraphStyle("cenb", parent=C, fontName="TNR-B")
story += [Paragraph("UNIVERSIDAD NACIONAL JOSÉ MARÍA ARGUEDAS",
                    ParagraphStyle("uni", parent=CB, fontSize=16, leading=22)),
          Paragraph("Escuela Profesional de Ingeniería de Sistemas", C),
          Spacer(1, 1.2 * cm),
          Image(os.path.join(AQUI, "logo_unajma.png"), width=4.2 * cm, height=4.2 * cm * 371 / 368),
          Spacer(1, 1.2 * cm),
          Paragraph("Proyecto integrador del curso de Algoritmos y Estructuras de Datos", C),
          Spacer(1, 0.3 * cm),
          Paragraph(f"<b>{TITULO.upper()}</b>",
                    ParagraphStyle("tt", parent=CB, fontSize=15, leading=21)),
          Spacer(1, 2.0 * cm),
          Paragraph("<b>Integrantes:</b>", C),
          Paragraph("Renzo Pahuara Gonzales", C),
          Paragraph("Roel Cusi Huaman", C),
          Paragraph("Menly Williams Tanta Medina", C),
          Spacer(1, 1.0 * cm),
          Paragraph("<b>Docente:</b>", C),
          Paragraph("Ivan Soria Solis", C),
          Spacer(1, 2.6 * cm),
          Paragraph("Andahuaylas – Perú", C),
          Paragraph("2026", C),
          PageBreak(),
          Paragraph(f"<b>{TITULO}</b>", C)]

# =====================================================================
h1("Introducción")
p("Cuando una tabla tiene mil filas, casi cualquier forma de buscar funciona. El problema aparece "
  "cuando son un millón: revisar fila por fila para encontrar un solo código ya se nota, y si hay "
  "que hacerlo cientos de veces, el programa se vuelve lento. Ahí es donde importa cómo están "
  "guardados los datos, porque la estructura elegida decide cuántos pasos necesita cada consulta "
  "(Cormen et al., 2022).")
p("En este proyecto armamos un motor de búsqueda en Python para un archivo de 1 000 000 de "
  "personas ficticias. No usamos estructuras de librerías: programamos nosotros mismos un árbol "
  "AVL, un Trie y un montículo máximo (Max-Heap), y los conectamos para que trabajen sobre los "
  "mismos registros. Con ellos el sistema busca por código, por intervalo de códigos y por el "
  "comienzo de un apellido, devuelve los mejores puntajes, lista en orden y permite insertar, "
  "modificar y eliminar sin que las estructuras se contradigan entre sí.")
p("Además de que el programa funcione, el curso pide explicar por qué elegimos cada estructura y "
  "demostrarlo con mediciones. Por eso medimos el sistema con 1 000, 10 000, 100 000, 500 000 y "
  "1 000 000 de registros y comparamos lo obtenido con lo que dice la teoría.")

h1("Descripción del problema")
p("Partimos de un archivo CSV con al menos un millón de registros. Cada uno tiene seis campos: "
  "<i>código</i> (entero y único), <i>nombres</i>, <i>apellidos</i>, <i>edad</i>, <i>ciudad</i> y "
  "<i>puntaje</i>, que va de 0 a 1000. Sobre esos datos el sistema tiene que cumplir diez "
  "requerimientos: cargar e indexar (RF01), buscar por código (RF02), por intervalo (RF03) y por "
  "prefijo de apellido (RF04), sacar los K mejores puntajes (RF05), mostrar los registros "
  "ordenados por código (RF06), insertar (RF07), actualizar (RF08), eliminar (RF09) y mostrar "
  "datos de rendimiento (RF10).")
p("El curso pone condiciones claras. No se pueden usar <font face='Mono'>dict</font>, "
  "<font face='Mono'>set</font>, <font face='Mono'>heapq</font>, <font face='Mono'>bisect</font> "
  "ni <font face='Mono'>deque</font> para armar los índices, y tampoco <font face='Mono'>sorted()</font> "
  "o <font face='Mono'>sort()</font> en lugar de un algoritmo propio. Las listas de Python solo "
  "se permiten como arreglo para guardar cosas en posiciones.")
p("Los datos los genera el programa <font face='Mono'>generador.py</font>. Los códigos se "
  "sortean sin repetirse dentro del rango [100 000, 100 000 + 3n). Como hay tres veces más "
  "códigos posibles que registros, quedan huecos, y eso nos sirvió para probar búsquedas de "
  "códigos que no existen. Los nombres y apellidos se arman combinando listas de nombres y "
  "apellidos comunes en el Perú (Quispe, Mamani, Huamán, García y otros), y la edad y el puntaje "
  "se eligen al azar.")

h1("Análisis de los requerimientos")
p("Al revisar los requerimientos notamos que no todos piden lo mismo. Algunos necesitan que los "
  "códigos estén ordenados, otro necesita agrupar textos por su inicio y otro solo quiere tener "
  "el puntaje más alto siempre a la mano. La Tabla 1 resume lo que exige cada uno.")
tabla([["RF", "Operación", "Campo clave", "Qué necesita la estructura"],
       ["RF02", "Búsqueda exacta", "código", "Llegar al registro sin revisar todos: O(log n) o mejor."],
       ["RF03", "Búsqueda por intervalo", "código", "Códigos ordenados, para saltarse lo que cae fuera del rango."],
       ["RF04", "Prefijo de apellidos", "apellidos", "Que los apellidos con el mismo inicio estén juntos."],
       ["RF05", "K mejores puntajes", "puntaje", "Tener el máximo a mano sin ordenar todo cada vez."],
       ["RF06", "Listado ordenado", "código", "Poder recorrer en orden ascendente y descendente."],
       ["RF07–09", "Insertar, actualizar, eliminar", "todos", "Cambios en O(log n), sin reconstruir todo."],
       ["RF10", "Rendimiento", "—", "Contadores de comparaciones, tiempos y tamaños."]],
      [1.6, 3.4, 2.2, 8.8], "Requerimientos y lo que exigen")
p("La conclusión fue directa: hay tres campos que sirven como clave de búsqueda (código, "
  "apellidos y puntaje) y ninguna estructura puede estar ordenada por los tres a la vez. "
  "Necesitábamos al menos tres índices, uno por campo, y que compartieran los mismos registros.")

h1("Alternativas de solución consideradas")
p("Antes de programar comparamos varias opciones. La Tabla 2 muestra el costo de cada una para "
  "las operaciones que pide el proyecto.")
tabla([["Estructura", "RF02 exacta", "RF03 rango", "RF04 prefijo", "RF05 top K", "RF06 orden", "Inserción / eliminación"],
       ["Lista sin orden (secuencial)", "O(n)", "O(n)", "O(n·m)", "O(n log n)", "O(n log n)", "O(1) / O(n)"],
       ["Arreglo ordenado + búsqueda binaria", "O(log n)", "O(log n + k)", "—", "—", "O(n)", "O(n) por desplazamiento"],
       ["Tabla hash", "O(1) prom.", "No sirve", "No sirve", "No sirve", "No sirve", "O(1) prom."],
       ["ABB sin balanceo", "O(h), h hasta n", "O(h + k)", "—", "—", "O(n)", "O(h)"],
       ["<b>Árbol AVL</b>", "<b>O(log n)</b>", "<b>O(log n + k)</b>", "—", "—", "<b>O(n)</b>", "<b>O(log n)</b>"],
       ["Árbol B / B+", "O(log n)", "O(log n + k)", "—", "—", "O(n)", "O(log n)"],
       ["<b>Trie</b>", "—", "—", "<b>O(m + r)</b>", "—", "—", "<b>O(L)</b>"],
       ["<b>Max-Heap</b>", "—", "—", "—", "<b>O(K log n)</b>", "—", "<b>O(log n)</b>"]],
      [3.6, 1.9, 2.1, 1.8, 2.0, 1.9, 2.7], "Alternativas evaluadas (n registros, k resultados, m largo del prefijo, r tamaño del subárbol, L largo del apellido)")
p("La tabla hash fue lo primero que consideramos, porque en promedio encuentra una clave en "
  "tiempo constante. El inconveniente es que reparte las claves sin ningún orden, así que no sirve "
  "para intervalos ni para listar ordenado (Bhargava, 2024); solo resolvería RF02. El arreglo "
  "ordenado con búsqueda binaria sí permite rangos, pero cada inserción o eliminación obliga a "
  "mover muchos elementos, lo que cuesta O(n). Un árbol binario de búsqueda común tiene otro "
  "problema: si los códigos llegan en orden, se estira como una lista. Lo comprobamos en los "
  "resultados sobre el orden de inserción.")
p("El árbol B+ es la opción que usan las bases de datos cuando la información vive en disco. En "
  "nuestro caso todo cabe en memoria, y un AVL da las mismas garantías con un código mucho más "
  "corto, que podemos explicar línea por línea. Al final nos quedamos con tres estructuras: "
  "<b>AVL para el código, Trie para los apellidos y Max-Heap para el puntaje</b>.")

# =====================================================================
h1("Selección y justificación de las estructuras de datos")
h2("Árbol AVL (clave: código)")
p("El AVL resuelve tres requerimientos a la vez: la búsqueda exacta (RF02), la búsqueda por "
  "intervalo (RF03) y el listado ordenado (RF06). También lo usamos para revisar duplicados "
  "antes de insertar (RF07), y es donde se guardan los objetos <font face='Mono'>Persona</font>.")
p("Es un árbol binario de búsqueda: en cada nodo, los códigos menores van a la izquierda y los "
  "mayores a la derecha. Lo que lo diferencia es que cada nodo guarda su altura, y si la "
  "diferencia entre la altura de sus dos lados llega a 2, el árbol se reacomoda con rotaciones. "
  "Gracias a eso la altura nunca pasa de aproximadamente 1,44·log<sub>2</sub>(n) (Cormen et al., "
  "2022). Con un millón de registros eso significa unos 24 niveles en lugar de un millón.")
p("Los algoritmos que implementamos son la inserción y la eliminación recursivas con rebalanceo "
  "(rotaciones simples y dobles para los casos LL, RR, LR y RL), la búsqueda iterativa, la búsqueda "
  "por rango con poda y el recorrido inorden en ambos sentidos. Buscar, insertar y eliminar "
  "cuestan O(log n); el rango cuesta O(log n + k) y el recorrido completo O(n). En memoria, cada "
  "registro ocupa un nodo de 64 bytes.")
p("Su gran ventaja es que el tiempo no depende del orden en que lleguen los datos. Hay estudios "
  "recientes que lo comparan con el árbol rojo-negro, su alternativa más conocida. Štrbac-Savić "
  "et al. (2022) encontraron que los dos rinden parecido, aunque el AVL suele quedar más bajo, lo "
  "que favorece a las búsquedas, a cambio de hacer más rotaciones. Brown (2024) llegó a una "
  "conclusión parecida: en muchas de sus pruebas el AVL fue igual o más rápido que las variantes "
  "del rojo-negro. Como nuestro sistema hace muchas más consultas que modificaciones, el AVL era "
  "la opción lógica.")
p("También tiene desventajas. Para una búsqueda exacta pura es más lento que una tabla hash, cada "
  "nodo ocupa más memoria que una celda de arreglo, y las rotaciones encarecen un poco las "
  "inserciones. Dejaría de convenir si los datos no cupieran en memoria (habría que pasar a un "
  "árbol B+), si solo hubiera búsquedas exactas (bastaría una tabla hash) o si los datos casi "
  "nunca cambiaran (un arreglo ordenado gastaría menos memoria).")

h2("Trie (clave: apellidos)")
p("El Trie lo usamos solo para la búsqueda por prefijo (RF04). La idea es sencilla: cada nodo "
  "representa una letra y, al bajar desde la raíz, las letras van formando el apellido. Todos los "
  "apellidos que empiezan con «gar» cuelgan del mismo nodo, así que basta llegar a ese nodo y "
  "recoger lo que hay debajo. El tiempo depende del largo del prefijo y de cuántos resultados hay, "
  "no del total de registros. Por esta propiedad los tries se siguen usando y estudiando en "
  "diccionarios de cadenas grandes, donde importa responder prefijos y rangos rápido (Boffa et "
  "al., 2024).")
p("Como no podíamos usar <font face='Mono'>dict</font>, guardamos los hijos de cada nodo en una "
  "lista ordenada alfabéticamente y la recorremos letra por letra. Esto tiene un efecto útil: "
  "los resultados salen en orden alfabético sin ordenarlos aparte. Además, pasamos las claves a "
  "minúsculas para que «García» y «garcía» se traten igual. Implementamos la inserción, la "
  "búsqueda del prefijo con recolección del subárbol en profundidad (DFS) y la eliminación con "
  "poda de los nodos que quedan vacíos.")
p("Insertar y eliminar cuestan O(L·σ) y buscar un prefijo O(m·σ + r), donde σ es la cantidad de "
  "hijos que se revisan por nivel (unas 30 letras como máximo). La ventaja que más notamos es que "
  "los apellidos repetidos comparten nodos: con un millón de personas el Trie tiene apenas unos "
  "20 000 nodos. La desventaja es el espacio que ocupa cada nodo y que, sin diccionario, buscar "
  "un hijo es lineal. Si los textos fueran largos y casi no compartieran letras iniciales, "
  "convendría un trie comprimido (Bille et al., 2021). Y si hubiera que buscar un texto en "
  "cualquier parte del apellido, no solo al inicio, el Trie ya no serviría.")

h2("Montículo máximo (clave: puntaje)")
p("El Max-Heap resuelve RF05: obtener los K puntajes más altos sin ordenar todo. Es un árbol "
  "binario completo guardado en un arreglo, con una sola regla: cada padre es mayor o igual que "
  "sus hijos. Así el puntaje más alto siempre queda en la posición 0. Para movernos por el árbol "
  "usamos solo aritmética: el padre de la posición i está en (i−1)//2 y sus hijos en 2i+1 y 2i+2.")
p("Programamos la operación de subir (al insertar), la de bajar (al sacar el máximo), la "
  "construcción de Floyd, que arma el heap completo en O(n), y el top-K, que saca K elementos y "
  "luego los devuelve. Insertar cuesta O(log n) y obtener los K mejores O(K log n). Los heaps "
  "binarios siguen siendo de las colas de prioridad más prácticas justamente porque viven en un "
  "arreglo (Sandlund y Zhang, 2022).")
p("Su punto débil es que no permite buscar un elemento por código sin recorrerlo entero. Para no "
  "pagar ese O(n) cada vez que se borra o cambia un puntaje, usamos <b>eliminación perezosa</b>: "
  "la tupla vieja se queda en el heap marcada como obsoleta y se descarta cuando aparece en una "
  "consulta. Si más de la mitad del heap se vuelve basura, lo reconstruimos. No convendría usar "
  "un heap si K fuera casi igual a n (mejor ordenar una vez), si se pidieran puntajes por rango "
  "(haría falta otro árbol) o si los puntajes cambiaran muchísimo (convendría un heap indexado "
  "que recuerde la posición de cada código).")

# =====================================================================
h1("Diseño y arquitectura del sistema")
figura(os.path.join(DIA, "arquitectura.png"), 8.5,
       "Arquitectura del sistema. MotorBusqueda coordina las tres estructuras, que comparten los objetos Persona.")
p("El AVL guarda los objetos <font face='Mono'>Persona</font> y lo tratamos como la fuente "
  "principal de datos. El Trie no copia esos objetos, sino que guarda referencias a ellos, y el "
  "heap solo guarda parejas (puntaje, código). Gracias a que comparten referencias, si cambia la "
  "edad, el nombre o la ciudad de alguien, el cambio aparece en el AVL y en el Trie sin hacer "
  "nada más. Una estructura solo se reacomoda cuando cambia su propia clave, como resume la "
  "Tabla 3.")
tabla([["Operación", "AVL", "Trie", "Max-Heap"],
       ["RF07 Insertar", "insertar (rechaza duplicado)", "insertar", "insertar"],
       ["RF08 Cambia apellidos", "—", "eliminar + insertar", "—"],
       ["RF08 Cambia puntaje", "—", "—", "insertar tupla nueva; la vieja queda obsoleta"],
       ["RF08 Cambia nombres/edad/ciudad", "objeto compartido", "objeto compartido", "—"],
       ["RF09 Eliminar", "eliminar", "eliminar + poda", "obsoleta (eliminación perezosa)"]],
      [4.4, 3.6, 3.6, 4.4], "Cómo se mantiene la consistencia")
tabla([["Archivo", "Contenido"],
       ["persona.py", "Clase Persona con __slots__ (ocupa menos memoria por objeto)."],
       ["generador.py", "Genera el CSV con códigos únicos."],
       ["estructuras/avl.py, trie.py, heap.py", "Las tres estructuras."],
       ["sistema.py", "MotorBusqueda: carga, consultas, modificaciones y métricas."],
       ["main.py", "Menú de consola con las opciones RF01 a RF10."],
       ["pruebas/test_proyecto.py", "Casos de prueba con unittest."],
       ["experimentos/", "Experimentos, soluciones convencionales y gráficos."]],
      [6, 10], "Organización del código")

# =====================================================================
h1("Descripción de los algoritmos implementados")
h2("AVL: inserción con rebalanceo")
p("Primero se inserta igual que en un árbol binario de búsqueda común. Luego, al volver de la "
  "recursión, se actualiza la altura de cada nodo del camino y se calcula su balance (altura "
  "izquierda menos altura derecha). Si da +2 o −2, se aplica la rotación que corresponde. La "
  "Figura 2 muestra el caso más simple: insertar 10, 20 y 30 en ese orden deja el árbol cargado "
  "a la derecha, y una rotación a la izquierda lo arregla.")
figura(os.path.join(DIA, "avl.png"), 11, "Rotación a la izquierda (caso RR) en el AVL.")
codigo('''
def _rebalancear(self, nodo):
    self._actualizar_altura(nodo)
    b = self._balance(nodo)
    if b > 1:                                  # cargado a la izquierda
        if self._balance(nodo.izq) < 0:        # caso LR
            nodo.izq = self._rotar_izquierda(nodo.izq)
        return self._rotar_derecha(nodo)       # caso LL
    if b < -1:                                 # cargado a la derecha
        if self._balance(nodo.der) > 0:        # caso RL
            nodo.der = self._rotar_derecha(nodo.der)
        return self._rotar_izquierda(nodo)     # caso RR
    return nodo
''')
h2("AVL: eliminación, rango y recorrido")
p("Para eliminar hay tres casos. Si el nodo no tiene hijos, se quita. Si tiene uno, ese hijo "
  "ocupa su lugar. Si tiene dos, se copia el sucesor (el menor del lado derecho) y luego se borra "
  "ese sucesor. Después se rebalancea igual que al insertar.")
p("En la búsqueda por rango está la parte que más ahorra: solo bajamos a la izquierda si "
  "a &lt; código y solo bajamos a la derecha si código &lt; b. Así se descartan ramas enteras y se "
  "visitan O(log n + k) nodos. El recorrido inorden (izquierda, nodo, derecha) da los códigos de "
  "menor a mayor, y el inverso, de mayor a menor.")
codigo('''
def _rango(self, nodo, a, b, resultado):
    if nodo is None:
        return
    c = nodo.persona.codigo
    if a < c:  self._rango(nodo.izq, a, b, resultado)   # poda izquierda
    if a <= c <= b:  resultado.append(nodo.persona)
    if c < b:  self._rango(nodo.der, a, b, resultado)   # poda derecha
''')
h2("Trie: búsqueda por prefijo y eliminación con poda")
p("Con el prefijo «Gar» se baja por los nodos g, a y r, y luego se recoge todo lo que cuelga de "
  "ese último nodo con un recorrido en profundidad. Para eliminar a una persona se la quita de la "
  "lista del nodo donde termina su apellido y, subiendo por el mismo camino, se borran los nodos "
  "que quedaron sin personas y sin hijos.")
figura(os.path.join(DIA, "trie.png"), 6.5, "Trie: «garay», «garcía» y «garrido» comparten el camino g-a-r.")
h2("Max-Heap: subir, bajar, heapify y top-K")
figura(os.path.join(DIA, "heap.png"), 7.5, "Max-Heap visto como árbol y como arreglo.")
p("Al insertar, el elemento entra al final del arreglo y sube, intercambiándose con su padre "
  "mientras sea mayor. Al sacar el máximo, se retira la raíz, el último elemento pasa a su lugar "
  "y baja, intercambiándose con el hijo mayor mientras haga falta. La construcción de Floyd "
  "aplica esa bajada a todos los nodos internos, empezando por el último. Cuesta O(n) y no "
  "O(n log n) porque la mayoría de los nodos están cerca de las hojas y casi no bajan (Cormen et "
  "al., 2022).")
p("Para el top-K sacamos elementos hasta juntar K válidos. Cada uno se confirma con el AVL: si el "
  "código ya no existe o su puntaje cambió, la tupla era obsoleta y se descarta. Al final los K "
  "válidos se vuelven a meter, de modo que el heap queda como estaba.")
codigo('''
def top_k(self, k, es_valido):
    validos = []
    while len(validos) < k and self.datos:
        p, c = self.extraer_max()                  # O(log n)
        if no_repetido(c) and es_valido(p, c):     # consulta al AVL
            validos.append((p, c))
        else:
            self.obsoletos -= 1                    # basura eliminada
    for p, c in validos:
        self.insertar(p, c)                        # el heap queda igual
    return validos
''')

# =====================================================================
h1("Análisis de complejidad temporal y espacial")
tabla([["Estructura", "Operación", "Mejor", "Promedio", "Peor", "Espacio"],
       ["AVL", "Búsqueda", "O(1)", "O(log n)", "O(log n)", "O(n)"],
       ["AVL", "Inserción / eliminación", "O(log n)", "O(log n)", "O(log n)", "O(log n) pila"],
       ["AVL", "Rango", "O(log n)", "O(log n + k)", "O(log n + k)", "O(k)"],
       ["AVL", "Recorrido ordenado", "O(n)", "O(n)", "O(n)", "O(n)"],
       ["Trie", "Inserción / eliminación", "O(L)", "O(L·σ)", "O(L·σ)", "O(L) nodos nuevos"],
       ["Trie", "Prefijo", "O(m)", "O(m·σ + r)", "O(m·σ + r)", "O(resultados)"],
       ["Max-Heap", "Construcción (Floyd)", "O(n)", "O(n)", "O(n)", "O(n)"],
       ["Max-Heap", "Insertar / extraer", "O(1)", "O(log n)", "O(log n)", "O(1)"],
       ["Max-Heap", "Top-K", "O(K log n)", "O(K log n)", "O((K+b) log n)", "O(K)"],
       ["Sistema", "Insertar / eliminar registro", "—", "O(log n + L·σ)", "O(log n + L·σ)", "—"]],
      [2.2, 4.0, 2.2, 2.6, 2.8, 2.6],
      "Complejidad de las operaciones (b = tuplas obsoletas encontradas)")
p("En espacio, el sistema completo es O(n): por cada registro hay un nodo AVL y una tupla en el "
  "heap. Los nodos del Trie no crecen con n, sino con la cantidad de apellidos distintos. Y los "
  "objetos <font face='Mono'>Persona</font> se guardan una sola vez, porque las tres estructuras "
  "los comparten.")

# =====================================================================
h1("Pruebas de funcionamiento y consistencia")
p("Escribimos 10 casos de prueba con unittest (<font face='Mono'>pruebas/test_proyecto.py</font>). "
  "La idea fue comparar cada respuesta con una solución «a fuerza bruta» sobre una lista simple. "
  "Esa solución es lenta, pero es tan sencilla que no deja dudas sobre cuál es el resultado "
  "correcto. Las 10 pruebas pasan.")
tabla([["Prueba", "Qué verifica", "Resultado"],
       ["AVL con 1 023 claves ascendentes", "Orden, alturas, |balance| ≤ 1 y altura mínima = 10", "OK"],
       ["AVL duplicados", "Un código repetido no se inserta", "OK"],
       ["AVL buscar / rango / recorrido / eliminar", "2 000 registros; se elimina la mitad y se revisa el árbol", "OK"],
       ["Trie prefijos", "7 prefijos (mayúsculas, minúsculas, vacío) contra fuerza bruta", "OK"],
       ["Trie eliminar y podar", "Bajan los nodos y desaparece el registro", "OK"],
       ["Heap extraer en orden", "500 extracciones salen de mayor a menor", "OK"],
       ["Heap top-K", "Devuelve los K mayores y no rompe el heap", "OK"],
       ["Sistema top-K", "K = 1, 10, 100 contra ordenamiento completo", "OK"],
       ["Sistema consistencia", "Insertar, cambiar apellido y puntaje, eliminar: las 3 estructuras coinciden", "OK"],
       ["Sistema 1 000 operaciones al azar", "Inserciones, cambios y eliminaciones mezclados contra una lista modelo", "OK"]],
      [5, 9.4, 1.6], "Casos de prueba")

# =====================================================================
h1("Diseño de los experimentos")
p("Trabajamos con los cinco escenarios que pide el curso: E01 con 1 000 registros, E02 con "
  "10 000, E03 con 100 000, E04 con 500 000 y E05 con 1 000 000. Todos salieron del mismo "
  "generador. Cada medición se repitió 3 veces y reportamos el promedio. Antes de cada repetición "
  "llamamos al recolector de basura de Python, para que una medición no arrastre memoria de la "
  "anterior. Los tiempos los tomamos con <font face='Mono'>time.perf_counter</font>, que es el "
  "reloj de alta resolución recomendado en la documentación de Python (Python Software "
  "Foundation, 2024). Además, medimos por separado la lectura del CSV, la construcción de cada "
  "índice y las consultas.")
p("Para que la comparación fuera justa, las consultas se generaron con una semilla fija y se "
  "usaron las mismas en las dos soluciones: 100 códigos que existen, 100 que no, 20 intervalos "
  "de ancho 300 (alrededor de 100 resultados cada uno) y 8 prefijos. Como solución convencional "
  "usamos la búsqueda secuencial sobre una lista para la búsqueda exacta, el rango y el prefijo, "
  "y un merge sort propio para el top-K y el listado ordenado.")
p("La memoria la calculamos sumando <font face='Mono'>sys.getsizeof</font> de los nodos, listas y "
  "tuplas de cada estructura. Los objetos Persona los contamos aparte porque los comparten las "
  "tres. Para ver el efecto del orden de llegada, insertamos códigos aleatorios, ascendentes y "
  "descendentes en el AVL y en un árbol binario sin balanceo; en este último solo llegamos a "
  "8 000 registros, porque con datos ordenados su costo crece al cuadrado. Todo se corrió en un "
  "contenedor Linux con 2 núcleos, 7 GB de RAM y Python 3.13. En otra computadora los tiempos "
  "exactos van a cambiar; lo que debería repetirse es la tendencia.")

# =====================================================================
h1("Resultados experimentales")
h2("Construcción de las estructuras")
filas = [["Esc.", "n", "Lectura CSV (s)", "AVL (s)", "Trie (s)", "Heap (s)", "Altura AVL", "log<sub>2</sub> n"]]
for r in CONS:
    filas.append([r["escenario"], num(r["n"], 0), num(r["lectura_s"], 3), num(r["avl_s"], 3),
                  num(r["trie_s"], 3), num(r["heap_s"], 3), r["altura_avl"], num(r["log2n"], 1)])
tabla(filas, [1.8, 2.0, 2.4, 1.9, 1.9, 1.9, 2.0, 1.6], "Tiempos de construcción (promedio de 3)")
figura(os.path.join(RES, "g1_construccion.png"), 13, "Tiempo de construcción frente a n (escala log-log).")

h2("Búsqueda exacta: elementos existentes e inexistentes")
filas = [["Esc.", "Tipo", "AVL (µs)", "Secuencial (µs)", "Comp. AVL", "Comp. secuencial", "Aceleración"]]
for r in BUS:
    if r["tipo"] in ("existente", "inexistente"):
        filas.append([r["escenario"], r["tipo"], num(r["avl_us"]), num(r["secuencial_us"], 1),
                      num(r["comp_avl"], 1), num(r["comp_secuencial"], 0),
                      num(float(r["secuencial_us"]) / float(r["avl_us"]), 0) + "×"])
tabla(filas, [1.8, 2.2, 2.0, 2.6, 2.0, 2.8, 2.2], "Búsqueda exacta por código (promedio por consulta)")
figura(os.path.join(RES, "g2_busqueda_exacta.png"), 16, "Tiempo por búsqueda: AVL frente a búsqueda secuencial.")
figura(os.path.join(RES, "g3_comparaciones.png"), 12.5, "Comparaciones del AVL, altura del árbol y log<sub>2</sub>(n).")

h2("Comparación con soluciones convencionales")
filas = [["Esc.", "Operación", "Con estructura (ms)", "Convencional (ms)", "Aceleración"]]
for r in CMP:
    filas.append([r["escenario"], r["operacion"], num(r["indice_ms"], 3),
                  num(r["convencional_ms"], 2), num(r["aceleracion"], 1) + "×"])
tabla(filas, [1.8, 6.4, 2.9, 2.9, 2.0], "Consultas con estructura frente a solución convencional")
figura(os.path.join(RES, "g4_comparativas.png"), 16.5, "Comparación por operación (escala log-log).")

h2("Inserción, eliminación y memoria")
filas = [["Esc.", "Inserción en 3 estructuras (µs)", "Eliminación en 3 estructuras (µs)"]]
for n in (1000, 10000, 100000, 500000, 1000000):
    a, b = bus(n, "insercion (3 estructuras)"), bus(n, "eliminacion (3 estructuras)")
    filas.append([a["escenario"], num(a["avl_us"]), num(b["avl_us"])])
tabla(filas, [3, 6.5, 6.5], "Tiempo promedio por operación (500 registros insertados y eliminados)")
filas = [["Esc.", "Objetos Persona (MB)", "Nodos AVL (MB)", "Trie (MB)", "Heap (MB)"]]
for r in MEM:
    filas.append([r["escenario"], num(r["personas_mb"]), num(r["avl_mb"]),
                  num(r["trie_mb"]), num(r["heap_mb"])])
tabla(filas, [2.4, 3.6, 3.4, 3.2, 3.4], "Memoria por estructura")
figura(os.path.join(RES, "g5_memoria.png"), 12.5, "Memoria de cada estructura frente a n.")

h2("Comportamiento ante distintos órdenes de inserción")
filas = [["n", "Orden", "AVL altura", "AVL rotaciones", "AVL tiempo (s)", "ABB altura", "ABB comparaciones", "ABB tiempo (s)"]]
for r in ORD:
    filas.append([num(r["n"], 0), r["orden"], r["avl_altura"], num(r["avl_rotaciones"], 0),
                  num(r["avl_s"], 4), r["abb_altura"] or "—",
                  num(r["abb_comparaciones"], 0) if r["abb_comparaciones"] else "—",
                  num(r["abb_s"], 4) if r["abb_s"] else "—"])
tabla(filas, [1.6, 2.2, 1.7, 2.1, 2.1, 1.7, 2.6, 2.0], "AVL frente a ABB sin balanceo según el orden de llegada")
figura(os.path.join(RES, "g6_orden_insercion.png"), 12.5, "Altura del árbol según el orden de inserción.")

# =====================================================================
e5ex, e5in = bus(1000000, "existente"), bus(1000000, "inexistente")
e4ex = bus(500000, "existente")
rg, pf, t10, oc = (cmpf(1000000, "rango"), cmpf(1000000, "prefijo"), cmpf(1000000, "top 10"),
                   cmpf(1000000, "orden"))
c1 = CONS[-1]
o_az = [r for r in ORD if r["n"] == "100000" and r["orden"] == "aleatorio"][0]
o_as = [r for r in ORD if r["n"] == "100000" and r["orden"] == "ascendente"][0]
abb8 = [r for r in ORD if r["n"] == "8000" and r["orden"] == "ascendente"][0]

h1("Análisis y discusión de los resultados")
h3("Búsqueda exacta")
p(f"Con un millón de registros, el AVL encontró cada código en {num(e5ex['avl_us'])} µs, con "
  f"{num(e5ex['comp_avl'], 1)} comparaciones en promedio. La búsqueda secuencial tardó "
  f"{num(float(e5ex['secuencial_us']) / 1000, 1)} ms e hizo {num(e5ex['comp_secuencial'], 0)} "
  f"comparaciones. La diferencia se explica por cómo funciona el árbol: en cada nodo se descarta "
  f"una de las dos mitades que quedan, así que las comparaciones crecen como log<sub>2</sub>(n). "
  f"Se ve claro al pasar de 500 000 a 1 000 000 de registros: el AVL subió de "
  f"{num(e4ex['comp_avl'], 1)} a {num(e5ex['comp_avl'], 1)} comparaciones, más o menos una más "
  f"por duplicar los datos, mientras que la búsqueda secuencial hizo el doble de trabajo.")
p(f"Con un código que no existe, la búsqueda secuencial llega a su peor caso, porque tiene que "
  f"revisar los {num(e5in['comp_secuencial'], 0)} registros antes de rendirse. Al AVL le cuesta "
  f"lo mismo que encontrar uno que sí existe, ya que en ambos casos baja hasta una hoja. La altura "
  f"que medimos ({c1['altura_avl']}) quedó por debajo del límite teórico de "
  f"1,44·log<sub>2</sub>(n) ≈ {num(1.44 * float(c1['log2n']), 1)}.")
p("Algo que no esperábamos: el tiempo por búsqueda del AVL subió de cerca de 1 µs a cerca de "
  "10 µs, bastante más de lo que subieron las comparaciones. Creemos que se debe a la memoria "
  "caché del procesador: con un árbol pequeño casi todos los nodos están en caché, pero con un "
  "millón de nodos cada salto a un nodo nuevo tarda más. Es un efecto del hardware, no del "
  "algoritmo.")
h3("Rango, prefijo, top-K y orden")
p(f"En la búsqueda por intervalo, el AVL devolvió unos 100 registros en {num(rg['indice_ms'], 3)} "
  f"ms, contra {num(rg['convencional_ms'], 1)} ms de la búsqueda secuencial: "
  f"{num(rg['aceleracion'], 0)} veces más rápido. La poda hace que solo se visiten el camino "
  f"hasta el rango y los nodos del resultado, es decir, O(log n + k). Además, el AVL los entrega "
  f"ordenados y la búsqueda secuencial no.")
p(f"Con el prefijo, el Trie fue {num(pf['aceleracion'], 0)} veces más rápido. La ventaja es menor "
  f"porque los prefijos que probamos devuelven muchos registros (en promedio "
  f"{num(pf['resultados_prom'], 0)} con un millón). En O(m + r) manda r, el tamaño del resultado. "
  f"Aun así, el Trie no toca los registros que no coinciden, mientras que la búsqueda secuencial "
  f"compara las n cadenas.")
p(f"El top-10 con el heap tardó {num(t10['indice_ms'], 2)} ms y casi no cambió entre escenarios, "
  f"porque solo hace K extracciones de costo O(log n). Ordenar todo con merge sort, en cambio, "
  f"costó {num(float(t10['convencional_ms']) / 1000, 1)} s por consulta. También fue el heap la "
  f"estructura más rápida de construir ({num(c1['heap_s'], 2)} s frente a "
  f"{num(c1['avl_s'], 2)} s del AVL), gracias a que la construcción de Floyd es lineal.")
p(f"El recorrido completo en orden fue donde menos se notó la diferencia "
  f"({num(oc['aceleracion'], 0)} veces), y era de esperar: las dos soluciones tienen que entregar "
  f"los n registros. La diferencia es que el AVL ya los tiene ordenados y solo los recorre en "
  f"O(n), mientras que merge sort tiene que ordenarlos en O(n log n).")
h3("Construcción, modificaciones y memoria")
p(f"Construir el AVL fue lo más lento ({num(c1['avl_s'], 1)} s con un millón de registros), porque "
  f"son un millón de inserciones de O(log n) con recursión y rotaciones. Pero ese costo se paga "
  f"una sola vez. Después, insertar o eliminar un registro en las tres estructuras tomó alrededor "
  f"de 10 µs y casi no cambió con n, lo que coincide con O(log n).")
p("La memoria creció de forma lineal. Con un millón de registros, el AVL y el heap ocupan unos "
  "61 MB cada uno, y el Trie solo unos 12 MB, porque sus nodos (unos 20 000) dependen de cuántos "
  "apellidos distintos hay y no de cuántas personas. En E01 pasa lo contrario: con pocos "
  "registros, casi cada apellido abre su propio camino de nodos y el Trie ocupa más que el AVL.")
h3("Orden de inserción")
p(f"Con datos ascendentes, el árbol binario sin balanceo llegó a una altura igual a n "
  f"({abb8['abb_altura']} con 8 000 registros) e hizo {num(abb8['abb_comparaciones'], 0)} "
  f"comparaciones. Se convierte en una lista y cada inserción cuesta O(n), lo que da "
  f"O(n<super>2</super>) en total. Con los mismos datos, el AVL quedó con altura "
  f"{abb8['avl_altura']}.")
p(f"Nos llamó la atención que el AVL con datos ordenados quedara incluso más bajo (altura "
  f"{o_as['avl_altura']} con 100 000 registros) que con datos al azar (altura "
  f"{o_az['avl_altura']}). Con la entrada ordenada hizo más rotaciones "
  f"({num(o_as['avl_rotaciones'], 0)} frente a {num(o_az['avl_rotaciones'], 0)}), pero esas "
  f"rotaciones lo dejaron casi perfectamente equilibrado. Este resultado coincide con lo que "
  f"reportan Štrbac-Savić et al. (2022): el AVL casi no se ve afectado por el orden de las claves. "
  f"Para nosotros fue la confirmación de que valía la pena usar un árbol que se balancea solo.")
h3("Cuándo la estructura no gana")
p("Con 1 000 registros las diferencias son pequeñas; en el rango, por ejemplo, la mejora fue de "
  "apenas 1,4 veces. Con tan pocos datos pesan más los costos fijos, como crear listas o llamar "
  "funciones, que el recorrido en sí. Las estructuras empiezan a marcar diferencia desde unos "
  "10 000 registros, y la brecha crece con n, tal como se espera de la diferencia entre O(log n) "
  "y O(n).")

# =====================================================================
h1("Interacciones relevantes con herramientas de inteligencia artificial")
p("Durante el proyecto usamos Claude (Anthropic) como asistente. Estas son las cinco "
  "interacciones que más influyeron en el resultado, con lo que respondió la herramienta, cómo "
  "lo revisamos y qué cambiamos.")
IA = [
    ("Selección de estructuras",
     "«¿Qué estructuras de datos conviene usar para búsqueda exacta, por rango, por prefijo y "
     "top-K sobre un millón de registros, sin usar dict?»",
     "Propuso AVL para el código (exacta, rango y orden), Trie para los apellidos y Max-Heap para "
     "el puntaje, y descartó la tabla hash porque no resuelve rangos.",
     "Comprobamos que una tabla hash solo cubría RF02 y que el AVL cubre RF02, RF03 y RF06. "
     "Revisamos también el árbol B+ y lo descartamos porque los datos están en memoria.",
     "Adoptamos la propuesta y agregamos la tabla de alternativas al informe."),
    ("Hijos del Trie sin diccionario",
     "«¿Cómo guardo los hijos de un nodo del Trie si no puedo usar dict?»",
     "Sugirió una lista de nodos hijos ordenada por letra, recorrida de forma lineal.",
     "Analizamos que el costo extra es O(σ) por nivel, con σ ≤ 30, y nos pareció aceptable. "
     "Verificamos que el orden alfabético de los hijos hace que los resultados salgan ordenados.",
     "Implementamos la inserción del hijo en su posición alfabética."),
    ("Eliminación en el heap",
     "«¿Cómo elimino o actualizo un registro en el Max-Heap si no sé en qué posición está?»",
     "Dio dos opciones: guardar la posición de cada código (heap indexado) o usar eliminación "
     "perezosa validando contra el AVL.",
     "El heap indexado necesita un mapa de código a posición, que sin dict exigiría otra "
     "estructura más. Elegimos la perezosa por ser más simple. Al probarla notamos que si un "
     "registro vuelve a un puntaje anterior quedan dos tuplas iguales y válidas.",
     "Agregamos el control de repetidos en top_k y la reconstrucción del heap cuando más de la "
     "mitad de las tuplas son obsoletas."),
    ("Error en una prueba del top-K",
     "«La prueba falla: esperaba el código nuevo con puntaje 1000 en primer lugar y aparece "
     "otro código.»",
     "Explicó que otro registro también tenía puntaje 1000 con un código mayor, y que con tuplas "
     "(puntaje, código) los empates se resuelven por el código más alto.",
     "Confirmamos que el sistema estaba bien y que el error era de la prueba.",
     "Cambiamos la prueba para usar un código mayor que todos los existentes."),
    ("Experimento de orden de inserción",
     "«Al insertar 10 000 códigos ordenados en un ABB normal recursivo aparece RecursionError.»",
     "Explicó que el árbol se vuelve una lista de profundidad n y propuso una inserción "
     "iterativa y calcular la altura por niveles (BFS).",
     "Comprobamos que con datos ordenados la altura es exactamente n. Limitamos el experimento "
     "a n ≤ 8 000 por el costo O(n<super>2</super>).",
     "Implementamos ABBSimple de forma iterativa, solo para este experimento."),
]
for i, (tit, q, sol, ev, mod) in enumerate(IA, 1):
    tabla([["Aspecto", "Detalle"],
           ["Consulta", q], ["Solución obtenida", sol],
           ["Evaluación crítica", ev], ["Modificación", mod]], [3.4, 12.6],
          f"Interacción {i} con la herramienta de inteligencia artificial: {tit.lower()}")

# =====================================================================
h1("Conclusiones")
p("La principal lección del proyecto es que no hay una estructura que sirva para todo. Cada "
  "consulta necesita los datos ordenados de una manera distinta, y por eso terminamos usando "
  "tres índices. Al hacer que compartan los mismos objetos, cada requerimiento se responde sin "
  "recorrer todos los registros y sin duplicar la información.")
p(f"El AVL bajó la búsqueda exacta de {num(e5ex['comp_secuencial'], 0)} a "
  f"{num(e5ex['comp_avl'], 1)} comparaciones con un millón de registros, y las mediciones "
  f"siguieron la curva logarítmica que predice la teoría. Además, como se balancea solo, no le "
  f"afecta el orden en que llegan los datos, algo que un árbol binario común no puede garantizar.")
p("Con el Trie, el costo de buscar por prefijo pasó a depender del tamaño del resultado y no del "
  "total de registros. El Max-Heap entregó los K mejores puntajes sin ordenar nada y se "
  "construyó en tiempo lineal. La eliminación perezosa resolvió que el heap no pueda buscar por "
  "código, a cambio de acumular algunas tuplas viejas que limpiamos con una reconstrucción "
  "periódica.")
p("Las ventajas se notan desde unos 10 000 registros; con menos datos los costos fijos pesan más. "
  "El precio es un tiempo de construcción mayor y más memoria, unos 61 MB adicionales por índice "
  "con un millón de registros. Si el proyecto creciera, probaríamos un árbol B+ para datos en "
  "disco, un heap indexado si los puntajes cambian muy seguido y un trie comprimido para textos "
  "largos.")

# =====================================================================
story.append(PageBreak())
h1("Referencias")
for r in [
    "Bhargava, A. Y. (2024). <i>Grokking algorithms: An illustrated guide for programmers and "
    "other curious people</i> (2.ª ed.). Manning Publications.",
    "Bille, P., Gawrychowski, P., Gørtz, I. L., Landau, G. M. y Weimann, O. (2021). Top tree "
    "compression of tries. <i>Algorithmica</i>, <i>83</i>(12), 3602–3628. "
    "https://doi.org/10.1007/s00453-021-00869-w",
    "Boffa, A., Ferragina, P., Tosoni, F. y Vinciguerra, G. (2024). CoCo-trie: Data-aware "
    "compression and indexing of strings. <i>Information Systems</i>, <i>120</i>, Artículo 102316. "
    "https://doi.org/10.1016/j.is.2023.102316",
    "Brown, R. A. (2024). <i>Comparative performance of the AVL tree and three variants of the "
    "red-black tree</i> [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2406.05162",
    "Cormen, T. H., Leiserson, C. E., Rivest, R. L. y Stein, C. (2022). <i>Introduction to "
    "algorithms</i> (4.ª ed.). The MIT Press.",
    "Python Software Foundation. (2024). <i>The Python standard library</i> (Versión 3.13) "
    "[Documentación de software]. https://docs.python.org/3.13/library/",
    "Sandlund, B. y Zhang, L. (2022). Selectable heaps and optimal lazy search trees. En "
    "<i>Proceedings of the 2022 Annual ACM-SIAM Symposium on Discrete Algorithms (SODA)</i>. "
    "Society for Industrial and Applied Mathematics. https://doi.org/10.48550/arXiv.2011.11772",
    "Štrbac-Savić, S., Tomašević, M., Maček, N. y Minchev, Z. (2022). Comparative performance "
    "evaluation of suboptimal binary search trees. <i>Journal of Computer and Forensic "
    "Sciences</i>, <i>1</i>(1), 29–45. https://doi.org/10.5937/1-42709",
]:
    story.append(Paragraph(r, REF))


# =====================================================================
def pie_pagina(canvas, doc):
    canvas.saveState()
    canvas.setFont("TNR", 12)
    canvas.drawRightString(A4[0] - 2.54 * cm, A4[1] - 1.5 * cm, str(doc.page))
    canvas.restoreState()


doc = SimpleDocTemplate(os.path.join(AQUI, "Informe_Tecnico.pdf"), pagesize=A4,
                        leftMargin=2.54 * cm, rightMargin=2.54 * cm, topMargin=2.54 * cm,
                        bottomMargin=2.54 * cm, title="Motor de indexación y búsqueda eficiente",
                        author="Renzo Pahuara Gonzales")
doc.build(story, onFirstPage=pie_pagina, onLaterPages=pie_pagina)
print("Informe generado")
