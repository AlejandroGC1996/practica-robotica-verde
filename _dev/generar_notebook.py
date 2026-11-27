"""Genera practica_robotica_verde.ipynb. Editar aquí el texto y volver a ejecutar:

    python _dev/generar_notebook.py
"""
import os
import nbformat as nbf

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
celdas = []


def md(t):
    celdas.append(nbf.v4.new_markdown_cell(t.strip()))


def code(t):
    celdas.append(nbf.v4.new_code_cell(t.strip()))


# =============================================================================
md(r"""
# Práctica de Robótica Verde
**Curso experto en IA y Algoritmos Verdes · Cátedra de Algoritmos Verdes**

En esta práctica vas a **diseñar un brazo robótico**, **programar una celda** de tres robots y
**optimizarla**, midiendo siempre la energía. La pregunta de fondo es la de la teoría: *¿dónde se
gana (y dónde se pierde) energía en un sistema robótico?*

Vas a encontrar varios resultados que **no son intuitivos**. Antes de ejecutar cada experimento,
apunta qué crees que va a pasar.

| Parte | Qué haces | Dominio de la Robótica Verde |
|---|---|---|
| 1. Diseña tu brazo | material, contrapeso, muelle, reductora | Producción · Operación (hardware) |
| 2. Muévelo bien | velocidad y esperas | Operación (comportamiento) |
| 3. La celda | secuencia, asignación y escalado temporal | Operación (programación de operaciones) |
| 4. Optimizar y su coste | evolutivos, subrogados | Computación |
| Reserva | bus de continua, codiseño, efecto rebote | Operación · Green by Robotics |

Las celdas marcadas con ✏️ son para que las modifiques.

> Los modelos son **didácticos**: parámetros del orden de un brazo industrial pequeño,
> válidos para ver tendencias, no para dimensionar un robot real.
""")

code(r"""
# Preparación (ejecútala una vez)
import os, sys, subprocess
REPO = "https://github.com/AlejandroGC1996/practica-robotica-verde"
try:
    import greenrob                                  # ya disponible (ejecución local)
except ImportError:
    if os.path.exists("greenrob.zip"):               # alternativa: zip subido a mano a Colab
        import zipfile; zipfile.ZipFile("greenrob.zip").extractall(".")
    elif not os.path.isdir("practica-robotica-verde"):
        subprocess.run(["git", "clone", "-q", REPO], check=True)
    sys.path.insert(0, "practica-robotica-verde")
    import greenrob

from greenrob import *
from greenrob import viz
import numpy as np, pandas as pd, matplotlib.pyplot as plt
pd.set_option("display.precision", 2)
print("greenrob", greenrob.__version__, "listo")
""")

# =============================================================================
md(r"""
---
# Parte 1 · Diseña tu brazo

Un brazo de **una articulación** gira en el plano vertical entre −60° y +60°. Un motor eléctrico lo
mueve a través de una **reductora**. En cada ciclo de *pick & place* lleva una pieza de 2 kg de A a B,
espera, y vuelve vacío.

La energía eléctrica tiene tres partes:
- **pérdidas en el motor** (R·i²): crecen con el cuadrado del par, que depende de la gravedad, la
  inercia (acelerar y frenar) y los muelles;
- **potencia mecánica**: cuando el brazo frena, la energía no vuelve a la red salvo que haya
  regeneración;
- **controlador**: consume mientras esté encendido.

**Decisiones de diseño** (`Diseno`): `material` (`acero`, `aluminio`, `aluminio_reciclado`,
`fibra_carbono`), `contrapeso` (kg), `muelle_k` (N·m/rad), `reductora` (N), `regeneracion` (0-1).

**Decisiones de la tarea** (`Tarea`): `tipo` (`pick_place` o `vaiven`), `t_mov` (s por movimiento),
`t_espera` (s en cada extremo), `espera` (`motor`, `freno` o `dormir`).
""")

code(r"""
d = Diseno()          # aluminio, sin contrapeso, sin muelle, reductora 100
t = Tarea()           # pick & place: 0.8 s por movimiento, 0.4 s de espera
viz.animar_brazo(d, t)
""")

md(r"""
## 1.1 ¿Poner peso puede ahorrar energía?

Un **contrapeso** al otro lado del eje compensa la gravedad, pero añade inercia. Lo comparamos en dos
tareas: una **rápida** (movimientos de 0,35 s, casi sin esperas) y una **lenta** (1,5 s y esperas largas
sujetando la pieza).

✏️ *Antes de ejecutar: ¿en cuál ayudará el contrapeso?*
""")

code(r"""
tarea_rapida = Tarea(t_mov=0.35, t_espera=0.2)
tarea_lenta  = Tarea(t_mov=1.5,  t_espera=3.0)

base = Diseno()
m_eq = contrapeso_equilibrado(base)            # equilibra solo el eslabón
disenos = [base,
           base.copia(contrapeso=round(m_eq / 2, 1)),
           base.copia(contrapeso=round(m_eq, 1)),
           base.copia(contrapeso=round(contrapeso_equilibrado(base, con_carga=True), 1))]

fig, ax = plt.subplots(1, 2, figsize=(14, 3.5))
viz.comparar_disenos(disenos, tarea_rapida, ax=ax[0])
viz.comparar_disenos(disenos, tarea_lenta, ax=ax[1])
plt.show()
""")

md(r"""
✏️ **Reto 1.** Encuentra el contrapeso (y, si quieres, la reductora) que menos energía gasta en cada
tarea. Puedes probar a mano o escribir un bucle.
""")

code(r"""
mi_diseno = Diseno(material="aluminio", contrapeso=3.0, reductora=100)
print(f"rápida: {energia_ciclo(mi_diseno, tarea_rapida):.1f} J   lenta: {energia_ciclo(mi_diseno, tarea_lenta):.1f} J")

# Ejemplo de bucle:
# for m in np.arange(0, 10, 1):
#     print(m, round(energia_ciclo(Diseno(contrapeso=m), tarea_lenta), 1))
""")

md(r"""
## 1.2 Aligerar el brazo: ¿cuánto se ahorra de verdad?

La fibra de carbono pesa la mitad que el aluminio. Pero el motor también tiene inercia propia, y
**la reductora la multiplica por N²** vista desde el brazo.

✏️ *Antes de ejecutar: si el eslabón pesa la mitad, ¿cuánto bajará la energía?*
""")

code(r"""
tarea = Tarea(t_mov=0.5, t_espera=0.0)
filas = []
for N in [30, 100, 200]:
    fila = {"reductora": N}
    for mat in ["acero", "aluminio", "fibra_carbono"]:
        fila[mat] = energia_ciclo(Diseno(material=mat, reductora=N), tarea)
    fila["ahorro fibra vs aluminio"] = f"{100 * (1 - fila['fibra_carbono'] / fila['aluminio']):.0f} %"
    filas.append(fila)
pd.DataFrame(filas).set_index("reductora")
""")

md(r"""
**Pregunta:** ¿de qué depende que aligerar compense? ¿Qué otra decisión de diseño tendrías que
cambiar a la vez?
""")

md(r"""
## 1.3 Muelles: almacenar energía

En una tarea de **vaivén** (pintar, pulir, clasificar) el brazo acelera y frena sin parar. Un muelle
en paralelo puede almacenar esa energía y devolverla, como un péndulo. Lo **sintonizamos** para la
cadencia nominal.

✏️ *Antes de ejecutar: si después ralentizamos el robot para ahorrar, ¿qué pasará con el muelle?*
""")

code(r"""
vaiven = Tarea(tipo="vaiven", t_mov=0.8)
k = muelle_sintonizado(Diseno(), vaiven)
sin_muelle = Diseno(nombre="sin muelle")
con_muelle = Diseno(muelle_k=k, nombre=f"muelle sintonizado (k={k:.0f})")
viz.curvas_escalado([sin_muelle, con_muelle], vaiven)
plt.show()
viz.animar_brazo(con_muelle, vaiven)
""")

md(r"""
**Pregunta:** el año pasado, «ir más lento» siempre ahorraba. ¿Sigue siendo así con muelles? ¿Qué
implica para quien programa la celda si no sabe qué hardware tiene cada robot?
""")

md(r"""
## 1.4 Fabricar también cuesta (ciclo de vida)

Fabricar un kilo de fibra de carbono cuesta mucha más energía que uno de aluminio, y el aluminio
reciclado mucho menos que el primario. ¿Cuánto tarda en **devolverse** la energía de fabricación con
lo que se ahorra operando?

*(Energías incorporadas orientativas; la eléctrica ahorrada se pasa a primaria con un factor 2,5.)*
""")

code(r"""
t_pp = Tarea(t_mov=0.6, t_espera=0.3)
aluminio = Diseno()
for nombre, cph, hpa in [("celda a pleno rendimiento (3 turnos)", 1800, 6000),
                         ("celda poco utilizada", 200, 1500)]:
    print(nombre)
    print("   fibra de carbono :", retorno_energetico(Diseno(material="fibra_carbono"), aluminio, t_pp, cph, hpa))
print("aluminio reciclado:", retorno_energetico(Diseno(material="aluminio_reciclado"), aluminio, t_pp))
""")

md(r"""
✏️ **Pregunta:** ¿cuál es «el material más verde»? ¿Cambia la respuesta si el robot dura 5 años? ¿Y si
al final de su vida se recicla?
""")

# =============================================================================
md(r"""
---
# Parte 2 · Muévelo bien

El brazo tiene **3 segundos** para mover la pieza (por ejemplo, porque la máquina siguiente tarda eso).
Puede moverse rápido y esperar, o moverse despacio y ocupar toda la ventana. Durante la espera puede
sujetar con el **motor**, echar el **freno** o **dormir** el controlador.

✏️ *Antes de ejecutar: ¿lo más eficiente es usar los 3 segundos enteros?*
""")

code(r"""
VENTANA = 3.0
tiempos = np.linspace(0.4, VENTANA, 30)
d = Diseno()
plt.figure(figsize=(8, 4.5))
for modo in ["motor", "freno", "dormir"]:
    E = [energia_ciclo(d, Tarea(t_mov=T, t_espera=VENTANA - T, espera=modo)) for T in tiempos]
    i = int(np.argmin(E))
    plt.plot(tiempos, E, lw=2, label=f"espera: {modo} (mínimo en {tiempos[i]:.2f} s)")
    plt.plot(tiempos[i], E[i], "o", mec="k")
plt.xlabel("tiempo de movimiento (s)"); plt.ylabel("energía por ciclo (J)")
plt.ylim(0, 200); plt.grid(alpha=0.3); plt.legend(); plt.title("Ventana fija de 3 s")
plt.show()
""")

md(r"""
**Pregunta:** ¿por qué moverse despacio deja de compensar? *(Pista: ¿qué fuerza hay que vencer todo
el rato mientras te mueves?)* Prueba con un contrapeso o con más carga.
""")

# =============================================================================
md(r"""
---
# Parte 3 · La celda

**Objetivo:** ejecutar 10 operaciones con 3 robots **antes del deadline (28 min)** gastando la menor
energía posible.
- Cada operación solo puede hacerla ciertos robots, y algunas necesitan que otras hayan terminado.
- Las **zonas 1 y 2** solo admiten una operación a la vez.
- Para cada operación decides: **orden** (secuencia), **robot** (asignación) y **escalado temporal**
  `s` (s<1 más rápido, s>1 más lento).

Novedad de este año: cada robot tiene **su propio diseño** (de la parte 1), y eso cambia cuánto le
cuesta ir rápido o lento.
""")

code(r"""
celda = Celda()
display(tabla_operaciones(celda))
viz.curvas_robots(celda)
plt.show()
""")

md(r"""
✏️ **Tu plan.** Empieza con el plan base y modifícalo. Si un plan no es válido, el simulador te dice
por qué.
""")

code(r"""
mi_plan = celda.plan_base()                  # orden 1..10, primer robot compatible, s = 1
# Ejemplos de cambios:
# mi_plan.secuencia = [3, 9, 7, 4, 8, 1, 10, 2, 6, 5]
# mi_plan.robots[5] = 1
# mi_plan.escalado[7] = 0.8
res = celda.simular(mi_plan)
print(res)
viz.gantt(res); plt.show()
res.detalle
""")

code(r"""
viz.animar_celda(res)
""")

md(r"""
✏️ **Reto 2 (ranking de la clase).** Consigue la **menor energía cumpliendo el deadline**. Puedes
modificar el plan a mano o escribir una **heurística**: una función que construya el plan con
reglas. Aquí tienes una de ejemplo, mejórala.
""")

code(r"""
def mi_heuristica(celda):
    plan = celda.plan_base()
    s_grid = np.linspace(celda.s_min, celda.s_max, 50)
    for op, o in celda.ops.items():
        # regla 1: el robot más barato a velocidad nominal
        plan.robots[op] = min(o["robots"], key=lambda r: celda.factor_energia(r, 1.0))
        # regla 2: la velocidad a la que ese robot gasta menos... ¿cumplirá el deadline?
        plan.escalado[op] = float(s_grid[np.argmin([celda.factor_energia(plan.robots[op], s) for s in s_grid])])
    return plan

res_h = celda.simular(mi_heuristica(celda))
print(res_h)
viz.gantt(res_h); plt.show()
""")

md(r"""
¿Cómo de buenas son vuestras soluciones? Comparémoslas con **2000 planes aleatorios**.
""")

code(r"""
rng = np.random.default_rng(0)
aleatorios = [celda.simular(celda.plan_aleatorio(rng), detalle=False) for _ in range(2000)]
viz.nube(aleatorios, destacar={"plan base": celda.simular(celda.plan_base()),
                              "mi plan": res, "mi heurística": res_h})
plt.show()
""")

md(r"""
✏️ **Tu objetivo.** El optimizador minimiza una función objetivo. La de por defecto es *energía +
penalización si no se cumple el deadline*. Escribe la tuya (por ejemplo, valorando también terminar
antes para producir más) y úsala en la parte 4.
""")

code(r"""
def mi_objetivo(r):
    # r.energia (Wh), r.makespan (min), r.retraso (min), r.cumple (bool)
    penal = 300 + 200 * r.retraso if not r.cumple else 0
    return r.energia + penal          # <- prueba, por ejemplo: + 10 * r.makespan

print(mi_objetivo(res), objetivo_base(res))
""")

# =============================================================================
md(r"""
---
# Parte 4 · Optimizar… y lo que cuesta optimizar

Suponemos que el simulador es un **gemelo digital de alta fidelidad**: cada simulación tarda **5 s**
en un ordenador de **100 W**. Optimizar gasta energía. ¿Compensa?

Comparamos una búsqueda **aleatoria** con una **evolución diferencial** (DE).
""")

code(r"""
OBJETIVO = objetivo_base        # o mi_objetivo
mejor_rand, h_rand = busqueda_aleatoria(celda, OBJETIVO, n_eval=1200, semilla=1)
mejor_de,   h_de   = evolucion_diferencial(celda, OBJETIVO, poblacion=30, generaciones=40, semilla=1)
print("aleatoria:", mejor_rand)
print("DE       :", mejor_de)
viz.grafica_convergencia([h_rand, h_de]); plt.show()
viz.gantt(mejor_de, titulo="Mejor plan de la DE: " + repr(mejor_de)); plt.show()
""")

md(r"""
**Balance.** La solución se va a usar `REPETICIONES` veces (cada repetición es una ejecución completa
de las 10 operaciones). Energía total = operar la mejor solución N veces + calcularla.

✏️ Cambia `REPETICIONES` (1, 10, 100…). ¿Dónde conviene **dejar de optimizar**?
""")

code(r"""
REPETICIONES = 1
balances = [balance_energetico(h, REPETICIONES) for h in (h_rand, h_de)]
viz.grafica_balance(balances); plt.show()
for h, par in balances:
    if par is not None:
        print(f"{h['metodo'].iloc[0]:>10}: parar tras {int(par['simulaciones'])} simulaciones; "
              f"total {par['E_total_Wh']:.0f} Wh (cálculo {par['E_computo_Wh']:.0f} Wh)")
""")

md(r"""
## 4.1 Subrogados: simular menos

Un **modelo subrogado** (una red neuronal pequeña) aprende a predecir el resultado del simulador a
partir de lo que ya se ha simulado. En cada generación genera varios candidatos por individuo, el
subrogado los ordena y **solo se simulan los más prometedores** (`participacion` = fracción de la
población que se simula en cada generación). Después se reentrena con lo nuevo (muestreo adaptativo).

Es un modelo **híbrido**: la energía no depende del orden y se calcula con el modelo físico de los
robots, que es barato; el subrogado solo tiene que aprender el makespan, que es lo difícil (esperas,
zonas ocupadas, precedencias).

✏️ Prueba `participacion` = 0.1, 0.3, 0.6 y 1.0. ¿Qué pasa con el punto en el que deja de compensar
optimizar? ✏️ Prueba también `energia_fisica=False` (el subrogado aprende también la energía): ¿por
qué empeora?
""")

code(r"""
PARTICIPACION = 0.3
gens = int(40 / PARTICIPACION)          # mismo número aproximado de simulaciones que la DE
mejor_sm, h_sm = de_con_subrogado(celda, OBJETIVO, poblacion=30, generaciones=gens,
                                  participacion=PARTICIPACION, semilla=1)
print("DE + subrogado:", mejor_sm)
viz.grafica_convergencia([h_rand, h_de, h_sm]); plt.show()
viz.grafica_balance([balance_energetico(h, REPETICIONES) for h in (h_rand, h_de, h_sm)]); plt.show()
""")

md(r"""
---
# Cierre

Comentad en grupo:
1. ¿Qué resultado **no esperabas**?
2. Diseño y operación: ¿se pueden optimizar por separado?
3. ¿Cuándo **no** compensa optimizar? ¿De qué depende?
4. ¿Qué dominios de la Robótica Verde habéis tocado y cuáles no?
""")

# =============================================================================
md(r"""
---
# Reserva

## R1 · Dos robots, un bus de continua

Si dos robots comparten el bus, la energía que uno devuelve al frenar la puede aprovechar el otro
**en ese mismo instante**. Los mismos robots haciendo lo mismo, solo desfasados.

✏️ Cambia `DESFASE` (fracción del ciclo, 0-1) y busca el mejor.
""")

code(r"""
DESFASE = 0.25
r = bus_comun(Diseno(), Tarea(t_mov=0.6, t_espera=0.0), DESFASE)
viz.grafica_bus(r); plt.show()
desfases = np.linspace(0, 1, 41)
E = [bus_comun(Diseno(), Tarea(t_mov=0.6, t_espera=0.0), f)["bus_comun_J"] for f in desfases]
plt.plot(desfases, E); plt.xlabel("desfase (fracción del ciclo)"); plt.ylabel("energía por ciclo (J)")
plt.grid(alpha=0.3); plt.show()
""")

md(r"""
**Pregunta:** ¿qué tendría que saber el scheduler de la celda para aprovechar esto?

## R2 · Codiseño: el hardware cambia el plan óptimo

Cambiamos el diseño de **R2** y reoptimizamos la celda. Fíjate no solo en la energía total, sino en
**cómo usa el optimizador a R2**: cuántas operaciones le da y a qué velocidad. ¿Se puede diseñar el
robot sin pensar en cómo se va a programar (y al revés)?
""")

code(r"""
vaiven = Tarea(tipo="vaiven", t_mov=0.8)
variantes = {
    "R2 con muelle": (Diseno(nombre="R2 con muelle", muelle_k=muelle_sintonizado(Diseno(), vaiven)), vaiven),
    "R2 sin muelle": (Diseno(nombre="R2 sin muelle"), vaiven),
    "R2 fibra de carbono, N=30": (Diseno(nombre="R2 fibra N=30", material="fibra_carbono", reductora=30), vaiven),
}
filas = []
for nombre, rob in variantes.items():
    robots = robots_por_defecto(); robots[2] = rob
    c2 = Celda(robots)
    mejor, _ = evolucion_diferencial(c2, objetivo_base, poblacion=30, generaciones=40, semilla=2)
    filas.append({"variante": nombre, "E ciclo aislado (J)": energia_ciclo(*rob),
                  "energía celda optimizada (Wh)": mejor.energia, "makespan": mejor.makespan,
                  "ops en R2": int((mejor.detalle.robot == 2).sum()),
                  "s medio en R2": mejor.detalle.loc[mejor.detalle.robot == 2, "escalado"].mean()})
pd.DataFrame(filas).set_index("variante")
""")

md(r"""
## R3 · ¿Cuánto debe decidir el subrogado?

Barrido de `participacion` con el mismo presupuesto de simulaciones (tarda ~1 min).
""")

code(r"""
filas = []
for p in [0.1, 0.2, 0.4, 0.6, 1.0]:
    for semilla in range(3):
        mejor, h = de_con_subrogado(celda, objetivo_base, poblacion=30, generaciones=int(12 / p),
                                    participacion=p, semilla=semilla)
        filas.append({"participacion": p, "semilla": semilla, "simulaciones": int(h.simulaciones.iloc[-1]),
                      "mejor objetivo": h.mejor_objetivo.iloc[-1]})
pd.DataFrame(filas).groupby("participacion")[["simulaciones", "mejor objetivo"]].mean()
""")

md(r"""
## R4 · Efecto rebote (Green by Robotics)

Si el nuevo diseño ahorra un 20 % de energía por pieza, la empresa puede decidir producir más en el
mismo turno. ✏️ Calcula con qué aumento de producción el consumo total **supera** al de antes. ¿Es
eso malo? ¿Depende de qué piezas se fabrican y a quién sustituyen?
""")

code(r"""
ahorro_por_pieza = 0.20
for aumento in [0.0, 0.1, 0.25, 0.5]:
    print(f"producción +{aumento:.0%}: consumo total {100 * (1 - ahorro_por_pieza) * (1 + aumento):.0f} % del original")
""")

nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {"kernelspec": {"name": "python3", "display_name": "Python 3"},
                  "language_info": {"name": "python"}, "colab": {"provenance": []}}
ruta = os.path.join(RAIZ, "practica_robotica_verde.ipynb")
nbf.write(nb, ruta)
print("escrito", ruta, len(celdas), "celdas")
