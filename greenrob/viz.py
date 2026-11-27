"""Gráficas y animaciones (solo matplotlib; las animaciones se ven en Colab y Jupyter)."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import animation
from matplotlib.patches import Rectangle, Circle

from .brazo import simular_ciclo, barrido_escalado, Diseno, Tarea

plt.rcParams["animation.embed_limit"] = 60
COLORES_ZONA = {"zone_1": "#4C78A8", "zone_2": "#F58518", "FreeZone": "#9D9D9D"}
COLORES = ["#4C78A8", "#F58518", "#54A24B", "#E45756", "#72B7B2", "#B279A2", "#FF9DA6", "#9D755D"]


def _html(anim):
    from IPython.display import HTML
    html = anim.to_jshtml()
    plt.close(anim._fig)
    return HTML(html)


# ----------------------------------------------------------------------------- brazo
def animar_brazo(d: Diseno, t: Tarea, fotogramas=60):
    """Animación del brazo + potencia eléctrica a lo largo del ciclo."""
    c = simular_ciclo(d, t)
    tt, th, P = c["t"], c["theta"], c["P_red"]
    idx = np.linspace(0, len(tt) - 1, fotogramas).astype(int)
    L = d.longitud
    fig, (ax, axp) = plt.subplots(1, 2, figsize=(11, 4), gridspec_kw={"width_ratios": [1, 1.6]})
    ax.set_xlim(-0.75, 0.75); ax.set_ylim(-0.6, 0.6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(d.etiqueta(), fontsize=10)
    ax.add_patch(Rectangle((-0.06, -0.6), 0.12, 0.58, color="#555"))
    (eslabon,) = ax.plot([], [], lw=8 if d.material == "acero" else 5, color="#4C78A8", solid_capstyle="round")
    (contra,) = ax.plot([], [], lw=3, color="#333")
    pieza = Rectangle((0, 0), 0.07, 0.07, color="#E45756")
    ax.add_patch(pieza)
    ax.add_patch(Circle((0, 0), 0.035, color="k"))
    muelle_txt = ax.text(0, -0.12, "muelle" if d.muelle_k else "", ha="center", fontsize=8, color="#54A24B")
    axp.plot(tt, P, color="#F58518", lw=1.5)
    axp.fill_between(tt, 0, P, color="#F58518", alpha=0.2)
    axp.axhline(0, color="k", lw=0.5)
    axp.set_xlabel("tiempo (s)"); axp.set_ylabel("potencia de la red (W)")
    axp.set_title(f"Energía por ciclo: {c['E_ciclo']:.1f} J  (motor {c['E_motor']:.1f} J, "
                  f"controlador {c['E_controlador']:.1f} J)", fontsize=10)
    cursor = axp.axvline(0, color="k", lw=1)
    fig.tight_layout()
    A = np.radians(t.amplitud) / 2

    def pinta(k):
        i = idx[k]
        x, y = L * np.cos(th[i]), L * np.sin(th[i])
        eslabon.set_data([0, x], [0, y])
        if d.contrapeso:
            contra.set_data([0, -d.dist_contrapeso * np.cos(th[i])], [0, -d.dist_contrapeso * np.sin(th[i])])
            contra.set_linewidth(3 + d.contrapeso)
        lleva = t.tipo == "vaiven" or (tt[i] < c["periodo"] / 2)
        pieza.set_visible(lleva)
        pieza.set_xy((x - 0.035, y - 0.035))
        cursor.set_xdata([tt[i], tt[i]])
        return eslabon, contra, pieza, cursor, muelle_txt

    return _html(animation.FuncAnimation(fig, pinta, frames=fotogramas, interval=60, blit=False))


def comparar_disenos(disenos, tarea, ax=None):
    """Barras de energía por ciclo (motor y controlador) de varios diseños."""
    ax = ax or plt.subplots(figsize=(8, 0.6 + 0.5 * len(disenos)))[1]
    nombres, Em, Ec = [], [], []
    for d in disenos:
        c = simular_ciclo(d, tarea)
        nombres.append(d.etiqueta()); Em.append(c["E_motor"]); Ec.append(c["E_controlador"])
    y = np.arange(len(disenos))
    ax.barh(y, Em, color="#4C78A8", label="motor")
    ax.barh(y, Ec, left=Em, color="#BBBBBB", label="controlador")
    for i, (a, b) in enumerate(zip(Em, Ec)):
        ax.text(a + b, i, f" {a + b:.1f} J", va="center", fontsize=9)
    ax.set_yticks(y, nombres); ax.invert_yaxis(); ax.set_xlabel("energía por ciclo (J)")
    ax.legend(loc="lower right", fontsize=8); ax.set_title(f"Tarea: {tarea.tipo}, mov {tarea.t_mov} s, espera {tarea.t_espera} s ({tarea.espera})", fontsize=10)
    plt.tight_layout()
    return ax


def curvas_escalado(disenos, tarea, factores=None, por_segundo=False, ax=None):
    """Energía por ciclo frente al factor de escalado temporal (s>1 = más lento)."""
    ax = ax or plt.subplots(figsize=(8, 4.5))[1]
    for k, d in enumerate(disenos):
        f, E = barrido_escalado(d, tarea, factores)
        ax.plot(f, E, lw=2, color=COLORES[k % len(COLORES)], label=d.etiqueta())
        i = np.argmin(E)
        ax.plot(f[i], E[i], "o", color=COLORES[k % len(COLORES)], ms=8, mec="k")
    ax.axvline(1, color="k", ls=":", lw=1)
    ax.set_xlabel("factor de escalado temporal s (1 = nominal, >1 = más lento)")
    ax.set_ylabel("energía por ciclo (J)"); ax.grid(alpha=0.3); ax.legend(fontsize=8)
    ax.set_title("Energía frente a velocidad (el punto marca el mínimo)", fontsize=10)
    return ax


def grafica_bus(r, ax=None):
    ax = ax or plt.subplots(figsize=(9, 3.5))[1]
    ax.plot(r["t"], r["P1"], label="robot 1", color="#4C78A8")
    ax.plot(r["t"], r["P2"], label="robot 2", color="#F58518")
    ax.plot(r["t"], r["P1"] + r["P2"], label="suma en el bus", color="k", lw=1.5)
    ax.axhline(0, color="k", lw=0.5)
    ax.set_xlabel("tiempo (s)"); ax.set_ylabel("potencia (W)"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
    ax.set_title(f"Buses separados: {r['separados_J']:.0f} J/ciclo   |   bus común: {r['bus_comun_J']:.0f} J/ciclo", fontsize=10)
    return ax


# ----------------------------------------------------------------------------- celda
def curvas_robots(celda, ax=None):
    ax = ax or plt.subplots(figsize=(8, 4))[1]
    s, cur = celda.curvas()
    for k, (r, E) in enumerate(cur.items()):
        ax.plot(s, E, lw=2, color=COLORES[k], label=celda.robots[r][0].etiqueta())
    ax.axvline(1, color="k", ls=":", lw=1)
    ax.set_xlabel("escalado s"); ax.set_ylabel("energía relativa de una operación")
    ax.set_title("Cómo cuesta cada robot ir más rápido o más lento", fontsize=10)
    ax.grid(alpha=0.3); ax.legend(fontsize=8)
    return ax


def gantt(res, ax=None, titulo=None):
    df = res.detalle
    propio = ax is None
    ax = ax or plt.subplots(figsize=(11, 3.2))[1]
    robots = sorted(df["robot"].unique().tolist() + [r for r in range(3) if r not in df["robot"].values])
    for _, f in df.iterrows():
        ax.barh(f["robot"], f["fin"] - f["inicio"], left=f["inicio"], color=COLORES_ZONA.get(f["zona"], "#999"),
                edgecolor="k", height=0.6)
        ax.text((f["inicio"] + f["fin"]) / 2, f["robot"], f"{int(f['op'])}\ns={f['escalado']:.2f}",
                ha="center", va="center", fontsize=7, color="white")
    ax.axvline(res.deadline, color="red", ls="--", label="deadline")
    ax.set_yticks(robots, [f"R{r}" for r in robots]); ax.invert_yaxis()
    ax.set_xlabel("tiempo (min)")
    hand = [Rectangle((0, 0), 1, 1, color=c) for c in COLORES_ZONA.values()]
    ax.legend(hand + [plt.Line2D([], [], color="red", ls="--")], list(COLORES_ZONA) + ["deadline"],
              fontsize=7, loc="upper right", ncol=4)
    ax.set_title(titulo or repr(res), fontsize=10)
    if propio:
        plt.tight_layout()
    return ax


def animar_celda(res, fotogramas=70):
    """Celda vista desde arriba (robots y zonas) + Gantt con el tiempo avanzando + energía acumulada."""
    df = res.detalle
    T = max(res.makespan, res.deadline) * 1.03
    fig = plt.figure(figsize=(11, 5.2))
    axc = fig.add_axes([0.03, 0.42, 0.40, 0.55]); axg = fig.add_axes([0.07, 0.08, 0.90, 0.28])
    axe = fig.add_axes([0.52, 0.47, 0.45, 0.45])
    axc.set_xlim(0, 10); axc.set_ylim(0, 6); axc.axis("off"); axc.set_aspect("equal")
    zonas = {"zone_1": (0.5, 3.5), "zone_2": (3.8, 3.5), "FreeZone": (7.1, 3.5)}
    rects = {}
    for z, (x, y) in zonas.items():
        rects[z] = Rectangle((x, y), 2.6, 2.0, fc="white", ec=COLORES_ZONA[z], lw=2)
        axc.add_patch(rects[z]); axc.text(x + 1.3, y + 2.15, z, ha="center", fontsize=8)
    robots = {r: Circle((1.8 + 3.3 * r, 1.2), 0.7, fc="#EEE", ec="k") for r in range(3)}
    rtxt = {}
    for r, c in robots.items():
        axc.add_patch(c); rtxt[r] = axc.text(1.8 + 3.3 * r, 1.2, f"R{r}", ha="center", va="center", fontsize=9)
    reloj = axc.text(5, 0.05, "", ha="center", fontsize=9)
    gantt(res, ax=axg, titulo=" ")
    axg.set_xlim(0, T)
    cur = axg.axvline(0, color="k", lw=1.5)
    # energía acumulada
    tg = np.linspace(0, T, 300)
    Eac = np.zeros_like(tg)
    for _, f in df.iterrows():
        frac = np.clip((tg - f["inicio"]) / max(f["fin"] - f["inicio"], 1e-9), 0, 1)
        Eac += frac * f["energia_Wh"]
    axe.plot(tg, Eac, color="#54A24B", lw=2); axe.set_xlim(0, T); axe.set_ylim(0, Eac[-1] * 1.1)
    axe.axvline(res.deadline, color="red", ls="--"); axe.set_ylabel("energía acumulada (Wh)"); axe.grid(alpha=0.3)
    axe.set_title(repr(res), fontsize=9)
    (pto,) = axe.plot([], [], "o", color="#54A24B", mec="k")

    def pinta(k):
        tnow = T * k / (fotogramas - 1)
        for z in rects:
            rects[z].set_facecolor("white")
        for r in robots:
            robots[r].set_facecolor("#EEE"); rtxt[r].set_text(f"R{r}")
        act = df[(df["inicio"] <= tnow) & (df["fin"] > tnow)]
        for _, f in act.iterrows():
            robots[f["robot"]].set_facecolor(COLORES_ZONA.get(f["zona"]))
            rtxt[f["robot"]].set_text(f"R{f['robot']}\nop {int(f['op'])}")
            if f["zona"] != "FreeZone":
                rects[f["zona"]].set_facecolor(COLORES_ZONA[f["zona"]] + "55")
        cur.set_xdata([tnow, tnow])
        pto.set_data([tnow], [np.interp(tnow, tg, Eac)])
        reloj.set_text(f"t = {tnow:5.1f} min" + ("   ¡deadline superado!" if tnow > res.deadline else ""))
        return []

    return _html(animation.FuncAnimation(fig, pinta, frames=fotogramas, interval=90))


def nube(resultados, destacar=None, ax=None, titulo="Soluciones: makespan frente a energía"):
    """resultados: lista de Resultado. destacar: dict {etiqueta: Resultado}."""
    ax = ax or plt.subplots(figsize=(8, 5))[1]
    m = np.array([r.makespan for r in resultados]); e = np.array([r.energia for r in resultados])
    ok = np.array([r.cumple for r in resultados])
    ax.scatter(m[~ok], e[~ok], s=10, color="#BBBBBB", label="no cumplen deadline")
    ax.scatter(m[ok], e[ok], s=14, color="#4C78A8", label="cumplen")
    if resultados:
        ax.axvline(resultados[0].deadline, color="red", ls="--", lw=1)
    for k, (et, r) in enumerate((destacar or {}).items()):
        ax.scatter([r.makespan], [r.energia], s=160, marker="*", color=COLORES[(k + 1) % len(COLORES)], ec="k", zorder=5, label=et)
    ax.set_xlabel("makespan (min)"); ax.set_ylabel("energía (Wh)"); ax.grid(alpha=0.3); ax.legend(fontsize=8)
    ax.set_title(titulo, fontsize=10)
    return ax


# ----------------------------------------------------------------------------- optimización
def grafica_convergencia(historiales, eje="E_computo_Wh", ax=None):
    ax = ax or plt.subplots(figsize=(9, 4.5))[1]
    for k, h in enumerate(historiales):
        ax.plot(h[eje], h["mejor_objetivo"], lw=2, color=COLORES[k], label=h["metodo"].iloc[0])
    ax.set_xlabel("energía gastada en calcular (Wh)" if eje == "E_computo_Wh" else "simulaciones")
    ax.set_ylabel("mejor objetivo encontrado"); ax.grid(alpha=0.3); ax.legend(fontsize=8)
    lo = min(h["mejor_objetivo"].min() for h in historiales)
    hi = np.percentile(np.concatenate([h["mejor_objetivo"].values for h in historiales]), 60)
    ax.set_ylim(lo * 0.97, max(hi, lo * 1.3))
    return ax


def grafica_balance(balances, ax=None):
    """balances: lista de (historial_con_balance, parada)."""
    ax = ax or plt.subplots(figsize=(9, 4.5))[1]
    for k, (h, par) in enumerate(balances):
        c = COLORES[k]
        h = h[h["mejor_cumple"]]          # solo desde que hay una solución que cumple el deadline
        ax.plot(h["E_computo_Wh"], h["E_total_Wh"], lw=2, color=c, label=f"{h['metodo'].iloc[0]}: total")
        ax.plot(h["E_computo_Wh"], h["E_operacion_Wh"], lw=1, ls="--", color=c, alpha=0.7)
        if par is not None:
            ax.plot(par["E_computo_Wh"], par["E_total_Wh"], "o", ms=10, color=c, mec="k")
            ax.annotate(f"parar aquí\n({int(par['simulaciones'])} sim.)", (par["E_computo_Wh"], par["E_total_Wh"]),
                        textcoords="offset points", xytext=(5, 12), fontsize=8, color=c)
    ax.set_xlabel("energía gastada en calcular (Wh)"); ax.set_ylabel("energía (Wh)")
    ax.set_title("Total = operar la mejor solución N veces + calcularla  (discontinua: solo operación)", fontsize=10)
    ax.grid(alpha=0.3); ax.legend(fontsize=8)
    return ax
