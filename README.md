# Práctica de Robótica Verde

Práctica del **Curso experto en IA y Algoritmos Verdes** (Cátedra de Algoritmos Verdes, CITIC, Universidade da Coruña).

Vas a diseñar un brazo robótico, programar una celda de tres robots y optimizarla midiendo siempre la energía: la de operar los robots y la de calcular la solución.

## Cómo empezar (sin instalar nada)

1. Abre el notebook en Google Colab (necesitas una cuenta de Google):
   **https://colab.research.google.com/github/AlejandroGC1996/practica-robotica-verde/blob/main/practica_robotica_verde.ipynb**
2. Si Colab avisa de que el notebook no es de Google, pulsa **«Ejecutar de todos modos»**.
3. Ejecuta las celdas en orden con **Mayús + Intro**. La primera descarga el código de la práctica (unos segundos).
4. Para guardar tus cambios: **Archivo → Guardar una copia en Drive**.

### En tu ordenador (opcional)

Necesitas Python 3.10 o superior.

```
git clone https://github.com/AlejandroGC1996/practica-robotica-verde
cd practica-robotica-verde
pip install -r requirements.txt jupyter
jupyter notebook practica_robotica_verde.ipynb
```

## Contenido

| Ruta | Qué es |
|---|---|
| `practica_robotica_verde.ipynb` | El notebook de la práctica |
| `greenrob/brazo.py` | Modelo de un brazo de una articulación: material, contrapeso, muelle, reductora, regeneración, esperas; ciclo de vida; bus de continua común |
| `greenrob/celda.py` | Celda de 10 operaciones y 3 robots con zonas compartidas, precedencias y deadline |
| `greenrob/optim.py` | Búsqueda aleatoria, evolución diferencial, evolución diferencial con subrogado y balance entre energía de operación y de cómputo |
| `greenrob/viz.py` | Animaciones y gráficas |
| `salidas/` | El notebook ya ejecutado, como referencia |
| `_dev/generar_notebook.py` | Fuente del notebook (para el profesorado) |

Los modelos son **didácticos**: sus parámetros son del orden de un brazo industrial pequeño y sirven para ver tendencias, no para dimensionar un robot real. Las energías incorporadas de los materiales son orientativas.
