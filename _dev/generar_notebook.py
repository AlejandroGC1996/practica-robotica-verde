"""Genera practica_robotica_verde.ipynb. Editar aquí el texto y volver a ejecutar:

    python _dev/generar_notebook.py

Regenera también las páginas web de docs/ (las mismas interfaces, para abrirlas sin Colab).
"""
import os
import sys
import nbformat as nbf

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
celdas = []


def md(t):
    celdas.append(nbf.v4.new_markdown_cell(t.strip()))


def code(t):
    celdas.append(nbf.v4.new_code_cell(t.strip()))


def notas(lab, preguntas):
    """Celda de texto para que el alumno escriba (doble clic) y pegue la tabla copiada con el botón Copiar."""
    lineas = "\n".join(f"- **{p}**  \n  " for p in preguntas)
    md(f"""
### Tus notas · {lab}
*Doble clic aquí para escribir. Pega debajo la tabla que copias con el botón **Copiar** del simulador.*

- **Mi predicción:**  \n
{lineas}

**Mis resultados (pega aquí):**
""")


def enlace(clave):
    return f"[Abrir en una pestaña nueva](https://alejandrogc1996.github.io/practica-robotica-verde/{clave}.html)"


# =============================================================================
md(r"""
# Práctica de Robótica Verde
**Curso experto en IA y Algoritmos Verdes · Cátedra de Algoritmos Verdes**

¿Dónde se gana y dónde se pierde energía en un sistema robótico? Lo vas a ver en **siete casos
interactivos**, ordenados como en la teoría:

| Caso | Pregunta | Dominio de la Robótica Verde |
|---|---|---|
| 1 | Aligerar el brazo y elegir la reductora | Operaciones · hardware |
| 2 | ¿Añadir peso para gastar menos? | Operaciones · hardware |
| 3 | Un muelle que almacena energía | Operaciones · hardware |
| 4 | ¿Rápido o despacio? (UR5e) | Operaciones · comportamiento (escalado temporal) |
| 5 | La energía de frenar (dos UR5e) | Operaciones · coordinación |
| 6 | Programar la celda | Operaciones · programación de operaciones |
| 7 | Optimizar… y lo que cuesta | Computación |

**Cómo trabajar:** en cada caso, lee la pregunta, **apunta tu predicción**, prueba lo que se propone y
anota lo que ves en la celda **Tus notas** que hay debajo. El botón **Copiar** del simulador te lleva
la tabla de resultados para pegarla allí: lo que haces dentro del simulador **no se guarda** al cerrar
o recargar la página. Algunos resultados serán los que esperas y otros no.

> **Antes de empezar: Archivo → Guardar una copia en Drive.** Si no, perderás tus notas al cerrar.

> **Más espacio:** cada caso tiene un enlace para abrirlo en **una pestaña nueva**, sin Colab
> (no hace falta ejecutar nada). Allí, el botón **Pantalla completa** (abajo a la derecha) oculta todo
> lo demás; se sale con Esc. Todos los casos: [https://alejandrogc1996.github.io/practica-robotica-verde/](https://alejandrogc1996.github.io/practica-robotica-verde/)

> Los modelos son **didácticos**. En los casos 1-3, un brazo genérico de prototipo para probar cambios
> de diseño que un robot comercial no permite. En los casos 4 y 5 el robot es un UR5e con el brazo
> extendido y solo el hombro moviéndose (masas, centros de masa, límites y mallas 3D de Universal Robots,
> licencia BSD-3; motor y reductora estimados).
""")

code(r"""
# Ejecuta esta celda una vez (descarga la última versión del código de la práctica)
import os, sys, subprocess, importlib
REPO = "https://github.com/AlejandroGC1996/practica-robotica-verde"
CARPETA = "practica-robotica-verde"
if os.path.exists("greenrob.zip"):                   # alternativa: zip subido a mano a Colab
    import zipfile; zipfile.ZipFile("greenrob.zip").extractall(CARPETA)
elif os.path.isdir(os.path.join(CARPETA, ".git")):   # ya descargado antes: actualizar
    subprocess.run(["git", "-C", CARPETA, "pull", "-q"], check=False)
elif not os.path.isdir("greenrob"):                  # primera vez en Colab
    subprocess.run(["git", "clone", "-q", REPO, CARPETA], check=True)
if os.path.isdir(CARPETA) and CARPETA not in sys.path:
    sys.path.insert(0, CARPETA)
for m in [m for m in list(sys.modules) if m == "greenrob" or m.startswith("greenrob.")]:
    del sys.modules[m]                               # por si había una versión antigua cargada
from greenrob import apps
print("Listo: ya puedes abrir los casos")
""")

md(r"""
---
## El robot

Un brazo de **una articulación** sube piezas de 2 kg desde una cinta (abajo) hasta una estantería
(arriba) y vuelve vacío a por la siguiente. Lo mueve un **motor eléctrico a través de una
reductora**. La energía que toma de la red se va en:
- **pérdidas del motor**: crecen con el cuadrado del esfuerzo (vencer la gravedad, acelerar y frenar
  el brazo, estirar un muelle);
- **frenar**: al frenar, el motor devuelve energía que se pierde en una resistencia, salvo que se
  recupere;
- **el controlador**: consume mientras está encendido.

En la escena 3D puedes girar la cámara arrastrando con el ratón.
""")

# =============================================================================
md(r"""
---
# 1 · Operaciones robóticas verdes: hardware
Primero, un **prototipo** que se puede rediseñar: de qué está hecho, qué reductora lleva, si lleva
contrapeso o muelle.

## Caso 1 · Aligerar el brazo y elegir la reductora
""" + enlace("lab1") + r"""

Misma tarea y mismo ritmo. Solo cambias el **material del brazo** (acero 6 kg, aluminio 3 kg, fibra de
carbono 1,6 kg) y la **reductora** N (cuántas vueltas da el motor por cada vuelta del brazo).

1. **Compara los tres materiales con N = 100** (configura cada uno y guárdalo en la tabla): energía y pico de cada uno.
2. **Repite con N = 50 y N = 200**: ¿la diferencia entre materiales crece o se reduce al subir N?
3. Compara **aluminio con N = 50** frente a **fibra de carbono con N = 100**.
4. Mira la columna **Pico**: ¿qué implica para el motor y la fuente?

En la tabla puedes marcar cualquier fila como referencia: las demás se comparan con ella.
""")
code("apps.lab1_aligerar()")
notas('Caso 1', ['¿Ahorra aligerar en proporción a la masa que se quita?', '¿Qué ahorra más: cambiar de material o elegir bien la reductora?'])

md(r"""
## Caso 2 · ¿Añadir peso para gastar menos?
""" + enlace("lab2") + r"""

Un **contrapeso** al otro lado del eje compensa el peso del brazo, pero también hay que acelerarlo.
La **cadencia de la línea** va de 6 a 55 piezas por minuto: a más cadencia, movimientos más rápidos y esperas más cortas.

1. *Predicción:* ¿añadir 3,75 kg ahorra o gasta?
2. **Cadencia lenta (7 piezas/min):** sin contrapeso frente a contrapeso que equilibra el brazo.
3. **Cadencia rápida (55 piezas/min):** la misma comparación.
4. Mira **Moviéndose** y **Esperando**: ¿de dónde sale el ahorro o el gasto?
5. **Mueve la cadencia** con el contrapeso puesto: ¿a partir de qué cadencia deja de compensar?
""")
code("apps.lab2_contrapeso()")
notas('Caso 2', ['¿Con qué cadencia compensa el contrapeso? ¿Por qué deja de compensar al subirla?', '¿Se puede elegir el hardware sin saber cómo va a trabajar el robot?'])

md(r"""
## Caso 3 · Un muelle que almacena energía
""" + enlace("lab3") + r"""

El robot **pinta un panel** subiendo y bajando sin parar. Decides la rigidez del muelle (con un botón
para sintonizarlo al ritmo actual) y el ritmo de la planta.

1. *Predicción:* si la planta baja el ritmo «para ahorrar energía», ¿ahorra?
2. **Pasadas de 0,8 s:** sin muelle y con el muelle sintonizado a ese ritmo.
3. **La planta baja el ritmo** (pasadas de 1,6 s) sin tocar el muelle.
4. Mueve el ritmo y busca **dónde deja de compensar tu muelle**. Prueba también más rápido.
5. **Resintoniza el muelle** al ritmo lento: ¿recupera el ahorro?
""")
code("apps.lab3_muelle()")
notas('Caso 3', ['¿A partir de qué ritmo deja de compensar un muelle sintonizado a 0,8 s?', '¿Qué debería saber quien programa la planta sobre el hardware de sus robots?'])

# =============================================================================
md(r"""
---
# 2 · Operaciones robóticas verdes: comportamiento y coordinación
Ahora un **robot comercial**, un UR5e: no se puede rediseñar, pero sí cambiar cómo se mueve y cuándo.

## Caso 4 · ¿Rápido o despacio?
""" + enlace("lab4") + r"""

El UR5e sube piezas de una cinta a una estantería. La línea entrega **una pieza cada 3 s** (o cada 6 s,
si lo cambias): lo que no tarda en moverse, lo pasa esperando. También puedes elegir el peso de la pieza (0,5, 2 o 5 kg). Si intentas ir más rápido de lo que el UR5e puede, verás un aviso
en rojo.

1. *Predicción:* ¿qué gastará menos, ir deprisa y esperar u ocupar toda la ventana?
2. Con el controlador de 5 W y el motor sujetando, guarda movimientos de **0,45 / 0,6 / 0,8 / 1,0 /
   1,5 s** con «Guardar para comparar».
3. Compara las columnas **Moviéndose** y **Esperando**. En la gráfica, elige «Las dos».
4. **Si no hubiera cinta que marcara el ritmo:** ¿qué duración gasta menos solo moviéndose?
5. Cambia la **forma de esperar** (freno, dormir) y repite.
6. **Línea más lenta (una pieza cada 6 s), pieza de 5 kg o controlador de 40 W:** ¿sigue siendo mejor la misma estrategia?
""")
code("apps.lab4_ritmo()")
notas('Caso 4', ['¿Por qué sube tanto la energía al ir muy deprisa: por el movimiento o por la espera?', '¿Cuál es la mejor estrategia en cada caso y por qué cambia?'])

md(r"""
## Caso 5 · La energía de frenar
""" + enlace("lab5") + r"""

Dos **UR5e** suben piezas sin parar. Cada frenada devuelve energía, que se pierde salvo que cada robot la guarde
con un **recuperador propio** (hay que comprarlo) o que los dos compartan un **bus común** (solo hay que conectarlos).
Son independientes y se pueden sumar.

1. *Predicción:* ¿se puede ahorrar sin comprar nada?
2. **Desfasa los robots** (sin recuperar ni bus común): ¿qué pasa con el pico de potencia? ¿Y con la energía?
3. Con un desfase del 50 %, **sube la recuperación hasta el 100 %**: ¿se recupera toda la energía?
4. Quita la recuperación y activa el **bus común**. Busca el desfase que menos gasta (también con los botones). ¿Por qué no se aprovecha todo?
5. Cambia al **perfil trapezoidal** y vuelve a buscar el mínimo: ¿hasta dónde mejora la coordinación?
""")
code("apps.lab5_frenado()")
notas('Caso 5', ['¿Por qué no se recupera toda la energía de frenado, ni con el 100 %?', '¿Se puede ahorrar sin comprar nada?',
                 '¿Qué tendría que tener en cuenta quien programa la celda?'])

# =============================================================================
md(r"""
---
# 3 · Operaciones robóticas verdes: programación de operaciones

## Caso 6 · Programar la celda
""" + enlace("lab6") + r"""

Ahora hay **10 operaciones y 3 robots**, cada uno con un diseño distinto:
- **R0**, estándar;
- **R1**, con contrapeso (caso 2): bueno despacio;
- **R2**, con muelle (caso 3): muy eficiente a velocidad nominal.

Algunas operaciones dependen de otras y las zonas 1 y 2 solo admiten una operación a la vez. Todo debe
acabar **antes de 28 minutos**.

1. Mira el **plan base**: ¿cumple el plazo? ¿Cuánto gasta?
2. **Todo rápido / Todo lento:** ¿qué pasa con la energía y con el plazo?
3. **Robot más eficiente:** cada operación va al robot y la velocidad que menos gastan. ¿Qué pasa? ¿Por qué?
4. **Reto (ranking de la clase):** consigue **la menor energía cumpliendo el plazo**. Usa el orden,
   el robot y la velocidad de cada operación. Guarda tus mejores planes.
""")
code("apps.lab6_celda()")
notas('Caso 6', ['Mi mejor energía cumpliendo el plazo:', '¿Qué decisiones me han ayudado más?', '¿Por qué falla «cada operación a su robot más eficiente»?'])

# =============================================================================
md(r"""
---
# 4 · Computación robótica verde

## Caso 7 · Optimizar… y lo que cuesta optimizar
""" + enlace("lab7") + r"""

Un algoritmo busca el mejor plan por ti. Cada plan que prueba hay que **simularlo** con un gemelo
digital que tarda segundos en un ordenador de 100 W.

1. Con el plan usado **1 vez**, pulsa **Optimizar**. ¿Dónde está el punto óptimo para parar?
2. Sube «El plan se usará» a 10, 100 y 1000 veces. ¿Qué le pasa a ese punto?
3. Activa **Evolución diferencial + subrogado** y vuelve a optimizar. ¿Llega antes a buenos planes?
   Prueba distintas fracciones simuladas (10 %, 30 %, 100 %).
4. Cambia **cuánto tarda cada simulación** (un ordenador más o menos eficiente): ¿se mueve el punto de parada?
5. Cambia la semilla: ¿se mantienen las conclusiones?
""")
code("apps.lab7_optimizacion()")
notas('Caso 7', ['¿Cuándo no compensa optimizar?', '¿Qué aporta el subrogado?'])

md(r"""
---
## Cierre

1. ¿Qué resultado **no esperabas**?
2. ¿Se pueden diseñar los robots sin pensar en cómo se van a programar (y al revés)?
3. ¿Cuándo no compensa optimizar? ¿De qué depende?
4. **Efecto rebote:** si un robot nuevo ahorra un 20 % por pieza y la empresa decide fabricar un 30 %
   más, ¿consume más o menos que antes? ¿Es eso malo?
""")
notas("Cierre", ["¿Qué resultado no esperaba?", "¿Diseño y programación por separado?", "¿Cuándo no compensa optimizar?", "Efecto rebote:"])

# =============================================================================
md(r"""
---
## Reserva

### Simulador libre del brazo
[Abrir en una pestaña nueva](https://alejandrogc1996.github.io/practica-robotica-verde/libre.html)

Todos los controles a la vez: diseño (material, reductora, contrapeso, muelle, recuperación de
frenado) y tarea. Útil para explorar, pero si cambias la tarea o el ritmo, los resultados ya no son
comparables entre sí.
""")
code("apps.laboratorio_libre()")

md(r"""
### Lo mismo, en código
Todo lo anterior está programado en Python en el paquete `greenrob` (`brazo.py`, `celda.py`,
`optim.py`). Si quieres tocar código, aquí tienes la celda y un optimizador. La versión de Python usa
una red neuronal como subrogado; la de las interfaces usa vecinos próximos (k-NN).
""")
code(r"""
from greenrob import *
import matplotlib.pyplot as plt

celda = Celda()

def mi_heuristica(celda):
    # Escribe aquí tus reglas: plan.secuencia, plan.robots[op], plan.escalado[op]
    plan = celda.plan_base()
    for op in celda.ids:
        plan.escalado[op] = 0.9
    return plan

res = celda.simular(mi_heuristica(celda))
print(res)
viz.gantt(res); plt.show()
""")
code(r"""
mejor_de, h_de = evolucion_diferencial(celda, poblacion=30, generaciones=40, semilla=1)
mejor_sm, h_sm = de_con_subrogado(celda, poblacion=30, generaciones=133, participacion=0.3, semilla=1)
print("DE           :", mejor_de)
print("DE+subrogado :", mejor_sm)
viz.grafica_convergencia([h_de, h_sm]); plt.show()
""")

nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {"kernelspec": {"name": "python3", "display_name": "Python 3"},
                  "language_info": {"name": "python"}, "colab": {"provenance": []}}
ruta = os.path.join(RAIZ, "practica_robotica_verde.ipynb")
nbf.write(nb, ruta)
print("escrito", ruta, len(celdas), "celdas")

from greenrob import apps  # noqa: E402
apps.generar_paginas(os.path.join(RAIZ, "docs"))
print("páginas web regeneradas en docs/")
