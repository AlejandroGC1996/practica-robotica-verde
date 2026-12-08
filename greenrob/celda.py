"""Celda robótica: 10 operaciones, 3 robots, zonas compartidas y un deadline común.

Versión reducida del simulador de eventos de la tesis (sin SimPy): las operaciones
arrancan en el orden de la secuencia (una no empieza antes de que haya empezado la
anterior), cuando han terminado sus precedentes y cuando su robot y su zona están
libres. Las zonas 1 y 2 admiten una operación a la vez; FreeZone, cualquier número.

Lo nuevo respecto al año pasado: la energía de cada operación ya no sale de una
curva fija, sino del modelo de brazo (`brazo.py`) del robot que la ejecuta.
"""
import ast
import os
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .brazo import Diseno, Tarea, energia_ciclo, muelle_sintonizado, contrapeso_equilibrado

DATOS = os.path.join(os.path.dirname(__file__), "datos", "operaciones.csv")


def cargar_operaciones(ruta=DATOS):
    df = pd.read_csv(ruta, sep=";", index_col=0)
    ops = {}
    for _, f in df.iterrows():
        smin, smax = ast.literal_eval(f["slow_accelerate_range"])
        ops[int(f["id"])] = {
            "id": int(f["id"]), "robots": list(ast.literal_eval(f["robots"])),
            "duracion": float(f["duration"]), "precedentes": list(ast.literal_eval(f["precedence"])),
            "s_min": smin, "s_max": smax, "deadline": float(f["deadline"]),
            "energia_base": float(f["base_energy"]), "zona": f["shared_resource"],
        }
    return ops


T_NOMINAL = Tarea(t_mov=0.6, t_espera=0.3)   # escalado ×1: ritmo nominal rápido (movimientos de 0,6 s)


def robots_por_defecto():
    """Tres robots con diseños distintos (los alumnos pueden cambiarlos)."""
    base = Diseno(nombre="R0 estándar (aluminio)")
    t_pp = T_NOMINAL
    r1 = Diseno(nombre="R1 con contrapeso")
    r1 = r1.copia(contrapeso=contrapeso_equilibrado(r1, con_carga=True))
    t_v = Tarea(tipo="vaiven", t_mov=T_NOMINAL.t_mov, t_espera=0.0)
    r2 = Diseno(nombre="R2 con muelle (vaivén)")
    r2 = r2.copia(muelle_k=muelle_sintonizado(r2, Tarea(tipo="vaiven", t_mov=1.2, t_espera=0.0)))   # sintonizado a un ritmo lento
    return {0: (base, t_pp), 1: (r1, t_pp), 2: (r2, t_v)}


@dataclass
class Plan:
    """Una solución: orden de entrada, robot de cada operación y escalado temporal (s>1 = más lento)."""
    secuencia: list
    robots: dict
    escalado: dict

    def copia(self):
        return Plan(list(self.secuencia), dict(self.robots), dict(self.escalado))


@dataclass
class Resultado:
    energia: float                 # Wh de la celda
    makespan: float                # min
    deadline: float
    detalle: pd.DataFrame = field(default=None, repr=False)
    plan: Plan = field(default=None, repr=False)

    @property
    def retraso(self):
        return max(0.0, self.makespan - self.deadline)

    @property
    def cumple(self):
        return self.retraso <= 1e-9

    def __repr__(self):
        estado = "cumple" if self.cumple else f"RETRASO {self.retraso:.2f} min"
        return f"Resultado(energía={self.energia:.1f} Wh, makespan={self.makespan:.2f} min, {estado})"


def objetivo_base(r: Resultado) -> float:
    """Energía (Wh) + penalización fuerte si no se cumple el deadline."""
    return r.energia + (300.0 + 200.0 * r.retraso if r.retraso > 0 else 0.0)


class Celda:
    def __init__(self, robots=None, operaciones=None, rejilla=80):
        self.ops = operaciones or cargar_operaciones()
        self.ids = sorted(self.ops)
        self.deadline = max(o["deadline"] for o in self.ops.values())
        self.s_min = min(o["s_min"] for o in self.ops.values())
        self.s_max = max(o["s_max"] for o in self.ops.values())
        self.ref = energia_ciclo(Diseno(), T_NOMINAL)   # robot de referencia a s=1
        self.set_robots(robots or robots_por_defecto(), rejilla)

    # ------------------------------------------------------------------ robots
    def set_robots(self, robots, rejilla=80):
        """robots = {id: (Diseno, Tarea)}. Precalcula la curva energía-escalado de cada uno."""
        self.robots = robots
        self._s = np.linspace(self.s_min, self.s_max, rejilla)
        self._curvas = {}
        for r, (d, t) in robots.items():
            E = [energia_ciclo(d, t.copia(t_mov=t.t_mov * s, t_espera=t.t_espera * s)) for s in self._s]
            self._curvas[r] = np.asarray(E) / self.ref

    def factor_energia(self, robot, s):
        """Energía de una operación en ese robot y escalado, relativa al robot de referencia a s=1."""
        return float(np.interp(s, self._s, self._curvas[robot]))

    def curvas(self):
        return self._s, dict(self._curvas)

    def energia_sin_simular(self, plan: Plan) -> float:
        """La energía no depende del orden: se calcula sin simular (modelo físico barato)."""
        return sum(self.ops[i]["energia_base"] * self.factor_energia(plan.robots[i], plan.escalado[i]) for i in self.ids)

    # ------------------------------------------------------------------ planes
    def reparar(self, secuencia):
        """Mueve cada operación detrás de sus precedentes."""
        seq = list(secuencia)
        cambiado = True
        while cambiado:
            cambiado = False
            for op in list(seq):
                for pre in self.ops[op]["precedentes"]:
                    if seq.index(pre) > seq.index(op):
                        seq.remove(pre)
                        seq.insert(seq.index(op), pre)
                        cambiado = True
        return seq

    def plan_base(self, s=1.0):
        return Plan(list(self.ids), {i: self.ops[i]["robots"][0] for i in self.ids}, {i: s for i in self.ids})

    def plan_aleatorio(self, rng=None):
        rng = rng if rng is not None else np.random.default_rng()
        return Plan([int(x) for x in rng.permutation(self.ids)],
                    {i: int(rng.choice(self.ops[i]["robots"])) for i in self.ids},
                    {i: float(rng.uniform(self.ops[i]["s_min"], self.ops[i]["s_max"])) for i in self.ids})

    def comprobar(self, plan: Plan):
        errores = []
        if sorted(plan.secuencia) != self.ids:
            errores.append("la secuencia debe contener cada operación 1..10 una vez")
        for i in self.ids:
            if plan.robots.get(i) not in self.ops[i]["robots"]:
                errores.append(f"op {i}: robot {plan.robots.get(i)} no compatible (válidos {self.ops[i]['robots']})")
            s = plan.escalado.get(i)
            if s is None or not (self.ops[i]["s_min"] - 1e-9 <= s <= self.ops[i]["s_max"] + 1e-9):
                errores.append(f"op {i}: escalado {s} fuera de [{self.ops[i]['s_min']:.2f}, {self.ops[i]['s_max']:.2f}]")
        if errores:
            raise ValueError("Plan no válido:\n  - " + "\n  - ".join(errores))

    # ------------------------------------------------------------------ simulación
    def simular(self, plan: Plan, detalle=True) -> Resultado:
        self.comprobar(plan)
        seq = self.reparar(plan.secuencia)
        libre_robot, libre_zona, fin = {}, {}, {}
        inicio_ant = 0.0
        filas, energia = [], 0.0
        for op in seq:
            o = self.ops[op]
            r, s = plan.robots[op], plan.escalado[op]
            t0 = max([inicio_ant, libre_robot.get(r, 0.0)] + [fin[p] for p in o["precedentes"]])
            if o["zona"] != "FreeZone":
                t0 = max(t0, libre_zona.get(o["zona"], 0.0))
            dur = o["duracion"] * s
            t1 = t0 + dur
            e = o["energia_base"] * self.factor_energia(r, s)
            libre_robot[r] = t1
            if o["zona"] != "FreeZone":
                libre_zona[o["zona"]] = t1
            fin[op] = t1
            inicio_ant = t0
            energia += e
            if detalle:
                filas.append({"op": op, "robot": r, "zona": o["zona"], "inicio": t0, "fin": t1,
                              "escalado": s, "energia_Wh": e})
        df = pd.DataFrame(filas) if detalle else None
        return Resultado(energia=energia, makespan=max(fin.values()), deadline=self.deadline,
                         detalle=df, plan=plan)

    # ------------------------------------------------------------------ codificación (para optimizar)
    @property
    def dim(self):
        return 3 * len(self.ids)

    def decodificar(self, x) -> Plan:
        """x en [0,1]^30 -> Plan. Bloques: prioridades | robot | escalado."""
        n = len(self.ids)
        x = np.clip(np.asarray(x, dtype=float), 0, 1)
        prio, rob, esc = x[:n], x[n:2 * n], x[2 * n:]
        seq = [self.ids[i] for i in np.argsort(prio, kind="stable")]
        robots, escalado = {}, {}
        for k, i in enumerate(self.ids):
            cand = self.ops[i]["robots"]
            robots[i] = int(cand[min(int(rob[k] * len(cand)), len(cand) - 1)])
            escalado[i] = float(self.ops[i]["s_min"] + esc[k] * (self.ops[i]["s_max"] - self.ops[i]["s_min"]))
        return Plan(seq, robots, escalado)


def tabla_operaciones(celda: Celda):
    filas = [{"op": i, "robots compatibles": o["robots"], "duración (min)": o["duracion"],
              "precedentes": o["precedentes"], "energía base (Wh)": o["energia_base"], "zona": o["zona"]}
             for i, o in celda.ops.items()]
    return pd.DataFrame(filas).set_index("op")
