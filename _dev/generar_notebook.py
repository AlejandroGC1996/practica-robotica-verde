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


# =============================================================================
md(r"""
# Práctica de Robótica Verde
**Curso experto en IA y Algoritmos Verdes · Cátedra de Algoritmos Verdes**

¿Dónde se gana y dónde se pierde energía en un sistema robótico? Lo vas a ver en **siete laboratorios
interactivos**: primero con un brazo robótico (su diseño y su forma de moverse) y después con una
celda de tres robots que hay que programar y optimizar.

| Lab | Pregunta | Dominio de la Robótica Verde |
|---|---|---|
| 1 | ¿Rápido o despacio? (UR5e) | Operación: comportamiento |
| 2 | Aligerar el brazo y elegir la reductora | Operación: hardware |
| 3 | ¿Añadir peso para gastar menos? | Operación: hardware |
| 4 | Un muelle que almacena energía | Operación: hardware |
| 5 | La energía de frenar (dos UR5e) | Operación: hardware y programación |
| 6 | Programar la celda | Operación: programación de operaciones |
| 7 | Optimizar… y lo que cuesta | Computación |

**Cómo trabajar:** en cada lab, lee la pregunta, **apunta tu predicción**, prueba las decisiones
que se proponen (o «Comparar todas») y anota lo que ves. Algunos resultados serán los que esperas y
otros no.

> 💾 **Antes de empezar: Archivo → Guardar una copia en Drive.** Si no, perderás tus notas al cerrar.

> 🔗 **Más espacio:** cada laboratorio tiene un enlace para abrirlo en **una pestaña nueva**, sin Colab
> (no hace falta ejecutar nada). Allí, el botón **⛶ Pantalla completa** (arriba a la derecha) oculta
> todo lo demás; se sale con Esc. Todos los labs: [https://alejandrogc1996.github.io/practica-robotica-verde/](https://alejandrogc1996.github.io/practica-robotica-verde/)

> Los modelos son **didácticos**. En los labs 1 y 5 el robot es un UR5e con el brazo extendido y solo el
> hombro moviéndose (masas, centros de masa, límites y mallas 3D de Universal Robots, licencia BSD-3;
> motor y reductora estimados). En los labs 2-4, un brazo genérico de prototipo para probar cambios de
> diseño que un robot comercial no permite.
""")

code(r"""
# ▶ Ejecuta esta celda una vez (descarga la última versión del código de la práctica)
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
print("Listo: ya puedes abrir los laboratorios")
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
## Lab 1 · ¿Rápido o despacio?
🔗 [Abrir en una pestaña nueva](https://alejandrogc1996.github.io/practica-robotica-verde/lab1.html)


Un **UR5e** (un cobot real: masas y límites de Universal Robots) sube piezas de una cinta a una
estantería. La línea entrega **una pieza cada 3 s**. Puede subirla deprisa y esperar, o moverse despacio.
Si intentas ir más rápido de lo que el UR5e puede, verás un aviso en rojo.

1. ✏️ *Predicción:* ¿qué gastará menos, ir deprisa y esperar u ocupar toda la ventana?
2. Pulsa **Comparar todas** con el controlador *eficiente (5 W)* y el motor sujetando en las esperas.
3. Cambia a *controlador antiguo (40 W)* y *echa el freno y duerme el controlador*, y vuelve a pulsar
   **Comparar todas**.

**Para anotar:** ¿cuál es la mejor decisión en cada caso? ¿Por qué cambia?
""")
code("apps.lab1_ritmo()")

md(r"""
## Lab 2 · Aligerar el brazo y elegir la reductora
🔗 [Abrir en una pestaña nueva](https://alejandrogc1996.github.io/practica-robotica-verde/lab2.html)


Misma tarea y mismo ritmo. Solo cambias el **material del brazo** y la **reductora** (cuántas vueltas
da el motor por cada vuelta del brazo).

1. ✏️ *Predicción:* ¿cuánto ahorra pasar de acero a fibra de carbono?
2. Pulsa **Comparar todas** y mira la gráfica de la derecha.

**Para anotar:** ¿hay una reductora mejor que las demás? ¿Por qué con N = 200 casi da igual el material?
""")
code("apps.lab2_aligerar()")

md(r"""
## Lab 3 · ¿Añadir peso para gastar menos?
🔗 [Abrir en una pestaña nueva](https://alejandrogc1996.github.io/practica-robotica-verde/lab3.html)


Un **contrapeso** compensa el peso del brazo, pero también hay que acelerarlo.

1. ✏️ *Predicción:* ¿añadir 3,75 kg ahorra o gasta?
2. Con la línea **lenta**, pulsa **Comparar todas**. Luego cambia a la línea **rápida** y repite.

**Para anotar:** ¿en qué línea compensa? Mira en la gráfica las dos curvas: ¿qué contrapeso sería el
mejor en cada una?
""")
code("apps.lab3_contrapeso()")

md(r"""
## Lab 4 · Un muelle que almacena energía
🔗 [Abrir en una pestaña nueva](https://alejandrogc1996.github.io/practica-robotica-verde/lab4.html)


El robot **pinta un panel** subiendo y bajando sin parar. El muelle está sintonizado para el ritmo
nominal (pasadas de 0,8 s).

1. ✏️ *Predicción:* si la planta baja el ritmo «para ahorrar energía», ¿ahorra?
2. Pulsa **Comparar todas**. Luego mueve tú el ritmo con y sin muelle.

**Para anotar:** ¿a partir de qué ritmo el muelle deja de compensar? ¿Qué debería saber quien programa
la planta sobre el hardware de sus robots?
""")
code("apps.lab4_muelle()")

md(r"""
## Lab 5 · La energía de frenar
🔗 [Abrir en una pestaña nueva](https://alejandrogc1996.github.io/practica-robotica-verde/lab5.html)


Dos **UR5e** suben piezas sin parar. Cada frenada devuelve energía.

1. ✏️ *Predicción:* ¿se puede ahorrar sin comprar nada?
2. Pulsa **Comparar todas**. Después, con el **bus común**, mueve el desfase.

**Para anotar:** ¿qué desfase es el mejor? ¿Qué tendría que tener en cuenta el programador de la celda?
""")
code("apps.lab5_frenado()")

# =============================================================================
md(r"""
---
## Lab 6 · Programar la celda
🔗 [Abrir en una pestaña nueva](https://alejandrogc1996.github.io/practica-robotica-verde/lab6.html)


Ahora hay **10 operaciones y 3 robots**, cada uno con un diseño distinto:
- **R0**, estándar;
- **R1**, con contrapeso: bueno despacio;
- **R2**, con muelle: muy eficiente a velocidad nominal.

Algunas operaciones dependen de otras y las zonas 1 y 2 solo admiten una operación a la vez. Todo debe
acabar **antes de 28 minutos**.

1. Mira el **plan base**: ¿cumple el plazo? ¿Cuánto gasta?
2. ✏️ Prueba **Robot más eficiente**: cada operación va al robot y la velocidad que menos gastan.
   ¿Qué pasa? ¿Por qué?
3. ✏️ **Reto (ranking de la clase):** consigue **la menor energía cumpliendo el plazo**. Usa el orden
   (▲▼), el robot y la velocidad de cada operación. Guarda tus mejores planes con 📌.

**Para anotar:** tu mejor energía, y qué decisiones te han ayudado más.
""")
code("apps.lab6_celda()")

md(r"""
## Lab 7 · Optimizar… y lo que cuesta optimizar
🔗 [Abrir en una pestaña nueva](https://alejandrogc1996.github.io/practica-robotica-verde/lab7.html)


Un algoritmo busca el mejor plan por ti. Cada plan que prueba hay que **simularlo** con un gemelo
digital que tarda segundos en un ordenador de 100 W.

1. Con el plan usado **1 vez**, pulsa **Optimizar**. ¿Dónde está el punto óptimo para parar?
2. ✏️ Sube «El plan se usará» a 10, 100 y 1000 veces. ¿Qué le pasa a ese punto?
3. ✏️ Activa **Evolución diferencial + subrogado** y vuelve a optimizar. ¿Llega antes a buenos planes?
   Prueba distintas fracciones simuladas (10 %, 30 %, 100 %).
4. Cambia la semilla: ¿se mantienen las conclusiones?

**Para anotar:** ¿cuándo **no** compensa optimizar? ¿Qué aporta el subrogado?
""")
code("apps.lab7_optimizacion()")

md(r"""
---
## Cierre

1. ¿Qué resultado **no esperabas**?
2. ¿Se pueden diseñar los robots sin pensar en cómo se van a programar (y al revés)?
3. ¿Cuándo no compensa optimizar? ¿De qué depende?
4. **Efecto rebote:** si un robot nuevo ahorra un 20 % por pieza y la empresa decide fabricar un 30 %
   más, ¿consume más o menos que antes? ¿Es eso malo?
""")

# =============================================================================
md(r"""
---
## Reserva

### Laboratorio libre del brazo
🔗 [Abrir en una pestaña nueva](https://alejandrogc1996.github.io/practica-robotica-verde/libre.html)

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
    # ✏️ Escribe aquí tus reglas: plan.secuencia, plan.robots[op], plan.escalado[op]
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
