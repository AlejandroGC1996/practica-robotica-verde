"""greenrob: práctica de Robótica Verde (Cátedra de Algoritmos Verdes)."""
from .brazo import (Diseno, Tarea, MATERIALES, simular_ciclo, energia_ciclo, muelle_sintonizado,
                    contrapeso_equilibrado, barrido_escalado, retorno_energetico, bus_comun, tabla_disenos,
                    energia_incorporada_eslabon, ur5e, limites, UR5E)
from .celda import Celda, Plan, Resultado, objetivo_base, robots_por_defecto, tabla_operaciones
from .optim import (CosteComputo, busqueda_aleatoria, evolucion_diferencial, de_con_subrogado,
                    balance_energetico)
from . import viz

__version__ = "2026.1"
