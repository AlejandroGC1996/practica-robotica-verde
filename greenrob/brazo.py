"""Modelo didáctico de un brazo de una articulación (plano vertical).

Un eslabón gira entre -A/2 y +A/2 respecto a la horizontal, movido por un motor
con reductora. La energía eléctrica sale de

    P(t) = R·i² + τ_m·ω_m      con  i = τ_m / k_t

    τ_m = (J·θ'' + G(θ) + k_muelle·θ) / N + J_m·N·θ'' + b·N·θ'

La potencia negativa (frenado) se pierde en la resistencia de frenado, salvo la
fracción `regeneracion` que se devuelve al bus. Además, el controlador consume
una potencia de reposo constante mientras está encendido.

Es un modelo de juguete con parámetros del orden de un brazo industrial pequeño:
sirve para ver tendencias, no para dimensionar un robot real.
"""
from dataclasses import dataclass, replace, asdict
import numpy as np

G_ACC = 9.81

# Material del eslabón: masa del eslabón (kg) para una rigidez parecida y energía
# incorporada (MJ/kg, energía primaria). Valores ORIENTATIVOS, solo para órdenes de magnitud.
MATERIALES = {
    "acero":               {"masa": 6.0, "energia_incorporada": 30.0},
    "aluminio":            {"masa": 3.0, "energia_incorporada": 200.0},
    "aluminio_reciclado":  {"masa": 3.0, "energia_incorporada": 25.0},
    "fibra_carbono":       {"masa": 1.6, "energia_incorporada": 450.0},
}


# UR5e con el brazo extendido y solo el hombro moviéndose (el codo y la muñeca, fijos).
# Masas y centros de masa: Universal Robots, Universal_Robots_ROS2_Description 4.4.1
# (config/ur5e/physical_parameters.yaml, BSD-3-Clause). Motor y reductora: estimados
# (reductora armónica N≈101; par máximo del hombro 150 N·m; velocidad máxima 180 °/s).
def _parametros_ur5e():
    L_sup, L_ant, pinza = 0.425, 0.3922, 0.10
    m_sup, m_ant, m_mun = 8.058, 2.846, 1.37 + 1.3 + 0.365
    r_sup, r_ant, r_mun = 0.2125, L_sup + 0.2422, L_sup + L_ant
    inercia = (m_sup * r_sup**2 + m_sup * L_sup**2 / 12 + m_ant * r_ant**2 + m_ant * L_ant**2 / 12
               + m_mun * r_mun**2)
    return {"masa_brazo": m_sup + m_ant + m_mun, "inercia": inercia,
            "momento": m_sup * r_sup + m_ant * r_ant + m_mun * r_mun,
            "radio_carga": r_mun + pinza, "par_max": 150.0, "vel_max": np.pi}


UR5E = _parametros_ur5e()


@dataclass
class Diseno:
    """Decisiones de diseño del brazo."""
    material: str = "aluminio"
    longitud: float = 0.5           # m
    carga: float = 2.0              # kg en el extremo (pieza + pinza)
    contrapeso: float = 0.0         # kg, al otro lado del eje
    dist_contrapeso: float = 0.2    # m
    muelle_k: float = 0.0           # N·m/rad, muelle torsional en paralelo (equilibrio en horizontal)
    reductora: float = 100.0        # relación N
    regeneracion: float = 0.0       # fracción de la energía de frenado recuperada (0-1)
    nombre: str = ""
    robot: str = "generico"         # "generico" (brazo de una pieza) o "ur5e" (ver ur5e())

    # parámetros de motor y controlador (no hace falta tocarlos)
    J_motor: float = 1e-4           # kg·m², inercia del rotor
    k_t: float = 0.1                # N·m/A
    R: float = 1.0                  # ohm
    b_motor: float = 2e-5           # N·m·s/rad, rozamiento viscoso en el motor
    P_reposo: float = 5.0           # W, controlador encendido
    P_dormido: float = 1.0          # W, controlador en reposo profundo

    def copia(self, **cambios):
        return replace(self, **cambios)

    @property
    def masa_eslabon(self):
        if self.robot == "ur5e":
            return UR5E["masa_brazo"]
        return MATERIALES[self.material]["masa"] * self.longitud / 0.5

    @property
    def inercia(self):
        """Inercia del brazo (sin carga) respecto al eje, kg·m²."""
        base = UR5E["inercia"] if self.robot == "ur5e" else self.masa_eslabon * self.longitud**2 / 3
        return base + self.contrapeso * self.dist_contrapeso**2

    @property
    def momento_gravedad(self):
        """Masa × distancia del centro de masas del brazo al eje, kg·m."""
        return UR5E["momento"] if self.robot == "ur5e" else self.masa_eslabon * self.longitud / 2

    @property
    def radio_carga(self):
        return UR5E["radio_carga"] if self.robot == "ur5e" else self.longitud

    def etiqueta(self):
        if self.nombre:
            return self.nombre
        partes = [self.material, f"N={self.reductora:g}"]
        if self.contrapeso:
            partes.append(f"contrapeso {self.contrapeso:g} kg")
        if self.muelle_k:
            partes.append(f"muelle {self.muelle_k:.0f}")
        if self.regeneracion:
            partes.append(f"regen {self.regeneracion:.0%}")
        return ", ".join(partes)


@dataclass
class Tarea:
    """Qué hace el brazo en un ciclo.

    tipo = "pick_place": va de A a B con la carga (en `t_mov`), espera `t_espera`,
           vuelve vacío y espera otra vez.
    tipo = "vaiven":     oscila sin parar entre A y B (pintar, pulir...);
           cada media oscilación dura `t_mov` y no hay esperas.
    espera = "motor" (sujeta con el motor), "freno" (freno mecánico, controlador
             encendido) o "dormir" (freno + controlador en reposo profundo).
    """
    tipo: str = "pick_place"
    amplitud: float = 120.0         # grados
    t_mov: float = 0.8              # s por movimiento
    t_espera: float = 0.4           # s en cada extremo
    espera: str = "motor"

    def copia(self, **cambios):
        return replace(self, **cambios)

    @property
    def periodo(self):
        if self.tipo == "vaiven":
            return 2 * self.t_mov
        return 2 * (self.t_mov + self.t_espera)


def ur5e(**cambios) -> "Diseno":
    """Diseño de un UR5e (solo se mueve el hombro). Motor y reductora estimados."""
    base = dict(robot="ur5e", material="aluminio", reductora=101.0, J_motor=7e-5, k_t=0.125, R=0.25,
                b_motor=3e-5, nombre="UR5e")
    base.update(cambios)
    return Diseno(**base)


# ----------------------------------------------------------------------------- perfiles
def _minjerk(T, th0, th1, n=300):
    t = np.linspace(0, T, n)
    x = t / T
    d = th1 - th0
    th = th0 + d * (10 * x**3 - 15 * x**4 + 6 * x**5)
    w = d / T * (30 * x**2 - 60 * x**3 + 30 * x**4)
    a = d / T**2 * (60 * x - 180 * x**2 + 120 * x**3)
    return t, th, w, a


def _par_gravedad(d: Diseno, th, carga):
    return G_ACC * (d.momento_gravedad + carga * d.radio_carga - d.contrapeso * d.dist_contrapeso) * np.cos(th)


def _par_articulacion(d: Diseno, th, a, carga):
    return (d.inercia + carga * d.radio_carga**2) * a + _par_gravedad(d, th, carga) + d.muelle_k * th


def _potencia(d: Diseno, th, w, a, carga):
    J = d.inercia + carga * d.radio_carga**2
    N = d.reductora
    tau_art = J * a + _par_gravedad(d, th, carga) + d.muelle_k * th
    tau_m = tau_art / N + d.J_motor * N * a + d.b_motor * N * w
    i = tau_m / d.k_t
    return d.R * i**2 + tau_m * N * w


def _potencia_neta(d: Diseno, P):
    """Lo que se toma de la red: la potencia de frenado solo se recupera en parte."""
    return np.where(P > 0, P, d.regeneracion * P)


def simular_ciclo(d: Diseno, t: Tarea, n=300):
    """Devuelve un dict con t, theta, potencia (W) y energía del ciclo (J)."""
    A = np.radians(t.amplitud) / 2
    trozos = []  # (tiempo, theta, potencia_motor, potencia_controlador)
    if t.tipo == "vaiven":
        T = 2 * t.t_mov
        tt = np.linspace(0, T, 2 * n)
        om = 2 * np.pi / T
        th = -A * np.cos(om * tt)
        w = A * om * np.sin(om * tt)
        a = A * om**2 * np.cos(om * tt)
        P = _potencia(d, th, w, a, d.carga)
        trozos.append((tt, th, P, np.full_like(tt, d.P_reposo)))
    else:
        for (th0, th1, carga) in [(-A, A, d.carga), (A, -A, 0.0)]:
            tt, th, w, a = _minjerk(t.t_mov, th0, th1, n)
            trozos.append((tt, th, _potencia(d, th, w, a, carga), np.full_like(tt, d.P_reposo)))
            if t.t_espera > 0:
                te = np.linspace(0, t.t_espera, max(2, n // 4))
                th_e = np.full_like(te, th1)
                if t.espera == "motor":
                    P_e = _potencia(d, th_e, 0 * te, 0 * te, carga if th1 > 0 else 0.0)
                    P_c = np.full_like(te, d.P_reposo)
                elif t.espera == "freno":
                    P_e, P_c = 0 * te, np.full_like(te, d.P_reposo)
                else:
                    P_e, P_c = 0 * te, np.full_like(te, d.P_dormido)
                trozos.append((te, th_e, P_e, P_c))
    T_acum, ts, ths, Ps, Pcs = 0.0, [], [], [], []
    for tt, th, P, Pc in trozos:
        ts.append(tt + T_acum); ths.append(th); Ps.append(P); Pcs.append(Pc)
        T_acum += tt[-1]
    tt, th, P, Pc = map(np.concatenate, (ts, ths, Ps, Pcs))
    P_red = _potencia_neta(d, P) + Pc
    E_motor = float(np.trapezoid(_potencia_neta(d, P), tt))
    E_ctrl = float(np.trapezoid(Pc, tt))
    return {"t": tt, "theta": th, "P_motor": P, "P_red": P_red,
            "E_motor": E_motor, "E_controlador": E_ctrl, "E_ciclo": E_motor + E_ctrl,
            "periodo": T_acum}


def energia_ciclo(d: Diseno, t: Tarea) -> float:
    """Energía por ciclo en julios (motor + controlador)."""
    return simular_ciclo(d, t)["E_ciclo"]


def muelle_sintonizado(d: Diseno, t: Tarea) -> float:
    """Rigidez que hace resonar el brazo (con su carga) a la cadencia de la tarea de vaivén."""
    om = 2 * np.pi / (2 * t.t_mov)
    J_ef = d.inercia + d.carga * d.radio_carga**2 + d.J_motor * d.reductora**2
    return J_ef * om**2


def contrapeso_equilibrado(d: Diseno, con_carga=False) -> float:
    """Contrapeso (kg) que anula el par de gravedad del brazo (y de la carga, si se pide)."""
    return (d.momento_gravedad + (d.carga * d.radio_carga if con_carga else 0)) / d.dist_contrapeso


def limites(d: Diseno, t: Tarea):
    """Velocidad (rad/s) y par (N·m) máximos que pide la tarea en la articulación."""
    A = np.radians(t.amplitud)
    if t.tipo == "vaiven":
        om = np.pi / t.t_mov
        tt = np.linspace(0, 2 * t.t_mov, 400)
        th = -A / 2 * np.cos(om * tt); w = A / 2 * om * np.sin(om * tt); a = A / 2 * om**2 * np.cos(om * tt)
        par = np.abs(_par_articulacion(d, th, a, d.carga)).max()
    else:
        _, th, w, a = _minjerk(t.t_mov, -A / 2, A / 2)
        par = np.abs(_par_articulacion(d, th, a, d.carga)).max()
    return {"vel_max": float(np.abs(w).max()), "par_max": float(par)}


def barrido_escalado(d: Diseno, t: Tarea, factores=None):
    """Energía por ciclo y por segundo de trabajo útil al escalar los tiempos de la tarea."""
    if factores is None:
        factores = np.linspace(0.4, 2.7, 40)
    E = []
    for s in factores:
        E.append(energia_ciclo(d, t.copia(t_mov=t.t_mov * s, t_espera=t.t_espera * s)))
    return np.asarray(factores), np.asarray(E)


# ----------------------------------------------------------------------------- ciclo de vida
def energia_incorporada_eslabon(d: Diseno) -> float:
    """MJ de energía primaria para fabricar el eslabón (orientativo)."""
    return d.masa_eslabon * MATERIALES[d.material]["energia_incorporada"] + \
        d.contrapeso * MATERIALES["acero"]["energia_incorporada"]


def retorno_energetico(d_nuevo: Diseno, d_actual: Diseno, t: Tarea, ciclos_por_hora=1800,
                       horas_por_anio=4000, factor_primaria=2.5):
    """¿Cuántos años tarda en devolverse la energía extra de fabricar `d_nuevo`?

    La energía eléctrica ahorrada se pasa a energía primaria con `factor_primaria`
    (≈ 2-2,5 según el mix) para compararla con la energía incorporada.
    """
    extra_MJ = energia_incorporada_eslabon(d_nuevo) - energia_incorporada_eslabon(d_actual)
    ahorro_J = energia_ciclo(d_actual, t) - energia_ciclo(d_nuevo, t)
    ahorro_MJ_anio = ahorro_J * ciclos_por_hora * horas_por_anio * factor_primaria / 1e6
    anios = extra_MJ / ahorro_MJ_anio if ahorro_MJ_anio > 0 else float("inf")
    if extra_MJ <= 0 and ahorro_J >= 0:
        anios = 0.0
    return {"energia_extra_fabricacion_MJ": round(extra_MJ, 1),
            "ahorro_por_ciclo_J": round(ahorro_J, 2),
            "ahorro_anual_MJ_primaria": round(ahorro_MJ_anio, 1),
            "anios_para_compensar": round(anios, 2) if np.isfinite(anios) else anios}


# ----------------------------------------------------------------------------- bus común
def bus_comun(d: Diseno, t: Tarea, desfase: float):
    """Dos robots iguales en un bus de continua común, desfasados `desfase` (fracción de ciclo).

    Lo que uno frena lo puede aprovechar el otro en ese mismo instante. Devuelve la
    energía por ciclo con buses separados y con bus común (J).
    """
    c = simular_ciclo(d.copia(regeneracion=0.0), t, n=400)
    tt = np.linspace(0, c["periodo"], 2000)
    P1 = np.interp(tt, c["t"], c["P_motor"])
    P2 = np.roll(P1, int(desfase * len(tt)))
    sep = np.trapezoid(np.maximum(P1, 0) + np.maximum(P2, 0), tt)
    neto = P1 + P2
    comun = np.trapezoid(np.maximum(neto, 0), tt)
    ctrl = 2 * c["E_controlador"]
    return {"separados_J": float(sep + ctrl), "bus_comun_J": float(comun + ctrl),
            "t": tt, "P1": P1, "P2": P2}


def tabla_disenos(disenos, tarea):
    """Tabla comparativa (pandas) de varios diseños para una tarea."""
    import pandas as pd
    filas = []
    for d in disenos:
        c = simular_ciclo(d, tarea)
        filas.append({"diseño": d.etiqueta(), "masa eslabón (kg)": round(d.masa_eslabon, 2),
                      "E motor (J)": round(c["E_motor"], 1), "E controlador (J)": round(c["E_controlador"], 1),
                      "E ciclo (J)": round(c["E_ciclo"], 1), "periodo (s)": round(c["periodo"], 2)})
    return pd.DataFrame(filas)
