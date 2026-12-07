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
| `practica_robotica_verde.ipynb` | El notebook: guía de los 7 laboratorios interactivos |
| `docs/` | Los mismos laboratorios como páginas web (`index.html`, `lab1.html` … `lab7.html`, `libre.html`); se abren con doble clic, con internet |
| `greenrob/web/` | Las interfaces: `laboratorio.html` (labs 1-5 y libre, configurados por escenario), `celda.html` (lab 6), `optimizacion.html` (lab 7) y `nucleo_celda.js` |
| `greenrob/apps.py` | Escenarios de cada laboratorio y funciones que los muestran en el notebook |
| `greenrob/brazo.py`, `celda.py`, `optim.py` | El mismo modelo en Python (brazo, celda, optimización con subrogado) |
| `greenrob/viz.py` | Gráficas con matplotlib para la parte de código |
| `salidas/` | El notebook ya ejecutado y el zip para subir a Colab a mano |
| `_dev/generar_notebook.py` | Fuente del notebook y de `docs/` (para el profesorado) |

Los modelos son **didácticos**: sus parámetros son del orden de un brazo industrial pequeño y sirven para ver tendencias, no para dimensionar un robot real.

**Créditos:** el modelo del UR5e (labs 4 y 5) usa los parámetros físicos y las mallas 3D simplificadas de [Universal_Robots_ROS2_Description](https://github.com/UniversalRobots/Universal_Robots_ROS2_Description) (v4.4.1, licencia BSD-3-Clause, © Universal Robots A/S), cargadas desde jsDelivr. Motor y reductora del UR5e son estimaciones propias. Esta práctica no está asociada a Universal Robots.
