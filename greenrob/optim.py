"""Optimización del plan de la celda y su coste energético.

Supuesto (como el año pasado): el simulador de la celda es un gemelo digital de
alta fidelidad que tarda `seg_por_simulacion` segundos en un ordenador de
`potencia_W` vatios. Aquí la simulación es instantánea, pero se contabiliza ese
coste. El subrogado (red neuronal pequeña) sí se mide con su tiempo real.
"""
import time
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .celda import Celda, Resultado, objetivo_base


@dataclass
class CosteComputo:
    seg_por_simulacion: float = 5.0
    potencia_W: float = 100.0

    def wh(self, n_simulaciones=0, segundos_reales=0.0):
        return (n_simulaciones * self.seg_por_simulacion + segundos_reales) * self.potencia_W / 3600


class _Registro:
    """Lleva la cuenta de evaluaciones, la mejor solución y la energía de cómputo."""

    def __init__(self, celda, objetivo, coste, metodo):
        self.celda, self.objetivo, self.coste, self.metodo = celda, objetivo, coste, metodo
        self.n_sim, self.seg_reales = 0, 0.0
        self.mejor_f, self.mejor_res, self.mejor_x = np.inf, None, None
        self.filas = []

    def simular(self, x):
        res = self.celda.simular(self.celda.decodificar(x), detalle=False)
        f = self.objetivo(res)
        self.n_sim += 1
        if f < self.mejor_f:
            self.mejor_f, self.mejor_res, self.mejor_x = f, res, np.array(x)
        self.filas.append({"metodo": self.metodo, "simulaciones": self.n_sim,
                           "E_computo_Wh": self.coste.wh(self.n_sim, self.seg_reales),
                           "mejor_objetivo": self.mejor_f, "mejor_energia_Wh": self.mejor_res.energia,
                           "mejor_makespan": self.mejor_res.makespan, "mejor_cumple": self.mejor_res.cumple})
        return f, res

    def historial(self):
        return pd.DataFrame(self.filas)

    def mejor(self):
        plan = self.celda.decodificar(self.mejor_x)
        return self.celda.simular(plan)


def busqueda_aleatoria(celda: Celda, objetivo=objetivo_base, n_eval=1000, semilla=0, coste=None):
    rng = np.random.default_rng(semilla)
    reg = _Registro(celda, objetivo, coste or CosteComputo(), "aleatoria")
    for _ in range(n_eval):
        reg.simular(rng.random(celda.dim))
    return reg.mejor(), reg.historial()


def evolucion_diferencial(celda: Celda, objetivo=objetivo_base, poblacion=30, generaciones=40,
                          F=0.5, CR=0.8, semilla=0, coste=None, x_inicial=None):
    """DE/rand/1/bin clásico sobre la codificación continua de la celda."""
    rng = np.random.default_rng(semilla)
    reg = _Registro(celda, objetivo, coste or CosteComputo(), "DE")
    dim = celda.dim
    pob = rng.random((poblacion, dim)) if x_inicial is None else np.array(x_inicial, dtype=float)
    fit = np.array([reg.simular(x)[0] for x in pob])
    for _ in range(generaciones):
        for i in range(poblacion):
            a, b, c = pob[rng.choice([j for j in range(poblacion) if j != i], 3, replace=False)]
            mutante = np.clip(a + F * (b - c), 0, 1)
            cruce = rng.random(dim) < CR
            cruce[rng.integers(dim)] = True
            prueba = np.where(cruce, mutante, pob[i])
            f, _ = reg.simular(prueba)
            if f <= fit[i]:
                pob[i], fit[i] = prueba, f
    return reg.mejor(), reg.historial()


def de_con_subrogado(celda: Celda, objetivo=objetivo_base, poblacion=30, generaciones=40,
                     participacion=0.3, F=0.5, CR=0.8, semilla=0, coste=None, capas=(64, 64),
                     candidatos_por_padre=5, modelo="red", energia_fisica=True):
    """DE guiado por un subrogado con reajuste (muestreo adaptativo).

    modelo = "red" (MLP pequeño, por defecto) o "arboles" (ExtraTrees, más lento).
    energia_fisica = True: modelo híbrido. La energía se calcula con el modelo físico
    (barato, no depende del orden) y el subrogado solo predice el makespan.

    En cada generación el subrogado predice energía y makespan de todos los hijos;
    solo la fracción `participacion` más prometedora se simula de verdad (y solo
    esos pueden entrar en la población). Con lo simulado se reentrena el subrogado.
    participacion = 1 equivale a la DE normal (el subrogado no decide nada).
    """
    from sklearn.neural_network import MLPRegressor
    from sklearn.ensemble import ExtraTreesRegressor
    from sklearn.preprocessing import StandardScaler

    rng = np.random.default_rng(semilla)
    reg = _Registro(celda, objetivo, coste or CosteComputo(), f"DE+subrogado ({participacion:.0%})")
    dim = celda.dim
    pob = rng.random((poblacion, dim))
    X, Y, fit = [], [], []
    for x in pob:
        f, res = reg.simular(x)
        X.append(x); Y.append([res.energia, res.makespan]); fit.append(f)
    fit = np.array(fit)
    escala = StandardScaler()
    if modelo == "red":
        red = MLPRegressor(hidden_layer_sizes=capas, max_iter=300, random_state=semilla,
                           learning_rate_init=3e-3, warm_start=True)
    else:
        red = ExtraTreesRegressor(n_estimators=100, min_samples_leaf=2, random_state=semilla)
    k = max(1, int(round(participacion * poblacion)))
    for _ in range(generaciones):
        t0 = time.perf_counter()
        Yarr = escala.fit_transform(np.log(np.array(Y)))
        red.fit(np.array(X), Yarr)
        hijos, padres = [], []
        for i in range(poblacion):
            # el subrogado es barato: generamos varios candidatos por padre y nos quedamos con el que predice mejor
            cands = []
            for _ in range(candidatos_por_padre):
                a, b, c = pob[rng.choice([j for j in range(poblacion) if j != i], 3, replace=False)]
                mutante = np.clip(a + F * (b - c), 0, 1)
                cruce = rng.random(dim) < CR
                cruce[rng.integers(dim)] = True
                cands.append(np.where(cruce, mutante, pob[i]))
            hijos.extend(cands); padres.extend([i] * len(cands))
        pred = np.exp(escala.inverse_transform(red.predict(np.array(hijos))))
        if energia_fisica:   # híbrido: la energía con el modelo físico, el subrogado solo para el makespan
            pred[:, 0] = [celda.energia_sin_simular(celda.decodificar(x)) for x in hijos]
        f_pred = np.array([objetivo(Resultado(energia=e, makespan=m, deadline=celda.deadline)) for e, m in pred])
        mejora = f_pred - fit[padres]           # lo que el subrogado cree que mejora a su padre
        mejor_de_cada = {}
        for j in np.argsort(mejora):            # un candidato por padre como máximo
            mejor_de_cada.setdefault(padres[j], j)
        elegidos = sorted(mejor_de_cada.values(), key=lambda j: mejora[j])[:k]
        reg.seg_reales += time.perf_counter() - t0
        for j in elegidos:
            f, res = reg.simular(hijos[j])
            X.append(hijos[j]); Y.append([res.energia, res.makespan])
            i = padres[j]
            if f <= fit[i]:
                pob[i], fit[i] = hijos[j], f
    return reg.mejor(), reg.historial()


def balance_energetico(historial: pd.DataFrame, repeticiones: int, referencia_Wh=None):
    """Energía total = energía de operar la mejor solución `repeticiones` veces + energía de calcularla.

    Devuelve el historial con columnas nuevas y el punto en que conviene parar.
    """
    h = historial.copy()
    h["E_operacion_Wh"] = h["mejor_energia_Wh"] * repeticiones
    h["E_total_Wh"] = h["E_operacion_Wh"] + h["E_computo_Wh"]
    if referencia_Wh is not None:
        h["ahorro_operacion_Wh"] = referencia_Wh * repeticiones - h["E_operacion_Wh"]
    validos = h[h["mejor_cumple"]]
    parada = validos.loc[validos["E_total_Wh"].idxmin()] if len(validos) else None
    return h, parada
