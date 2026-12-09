"""Interfaces interactivas de la práctica (páginas HTML que se muestran dentro del notebook).

`web/laboratorio.html` es una única página que se configura con un ESCENARIO: qué está
fijado, qué puede decidir el alumno, qué decisiones se comparan y qué gráfica se ve.
El cálculo se hace en el navegador con el mismo modelo que `brazo.py` (comprobado
que da los mismos números), así que responde al instante y no necesita el kernel.

Las mismas páginas, ya configuradas, están en `docs/` para abrirlas sin Colab.
"""
import html
import json
import os

WEB = os.path.join(os.path.dirname(__file__), "web")

ESCENARIOS = {
    "lab1": dict(
        titulo="Caso 1 · Aligerar el brazo y elegir la reductora",
        intro="Misma tarea y mismo ritmo. Solo cambias <b>de qué está hecho el brazo</b> y <b>la reductora</b> "
              "entre el motor y el brazo.",
        pregunta="Un brazo más ligero gasta menos… ¿siempre lo mismo? ¿Hay una reductora mejor que las demás?",
        tipo="pick_place", inicial=dict(tmov=0.8, tesp=0.4, material="aluminio", N=100),
        controles=["material", "N"], grafica="material_N",
        decisiones=[dict(nombre="Acero, N=100", valores=dict(material="acero", N=100)),
                    dict(nombre="Aluminio, N=100", valores=dict(material="aluminio", N=100)),
                    dict(nombre="Fibra de carbono, N=100", valores=dict(material="fibra_carbono", N=100)),
                    dict(nombre="Aluminio, N=50", valores=dict(material="aluminio", N=50)),
                    dict(nombre="Acero, N=200", valores=dict(material="acero", N=200)),
                    dict(nombre="Fibra de carbono, N=200", valores=dict(material="fibra_carbono", N=200))]),
    "lab2": dict(
        titulo="Caso 2 · ¿Añadir peso para gastar menos?",
        intro="Un <b>contrapeso</b> al otro lado del eje compensa el peso del brazo, pero también hay que acelerarlo. "
              "Lo probamos en dos líneas: una <b>lenta</b>, con esperas largas sujetando la pieza, y una <b>rápida</b>.",
        pregunta="¿En qué línea compensa el contrapeso? ¿Y en la otra?",
        tipo="pick_place", inicial=dict(cadencia=7, cp=0),
        controles=["cadencia", "cp"], grafica="contrapeso",
        decisiones=[dict(nombre="Sin contrapeso", valores=dict(cp=0)),
                    dict(nombre="Contrapeso que equilibra el brazo (3,75 kg)", valores=dict(cp=3.75))]),
    "lab3": dict(
        titulo="Caso 3 · Un muelle que almacena energía",
        intro="Ahora el robot <b>pinta un panel</b>: sube y baja sin parar. Un muelle en la articulación puede guardar "
              "la energía al frenar y devolverla al arrancar, como un péndulo. Está sintonizado para el ritmo nominal "
              "(pasadas de 0,8 s). Luego la planta decide ir más despacio…",
        pregunta="El muelle ahorra al ritmo nominal. Si la planta reduce el ritmo «para ahorrar», ¿qué pasa?",
        tipo="vaiven", muelleNominal=0.8, tmovMin=0.4, tmovMax=2.0, inicial=dict(tmov=0.8, k=0),
        controles=["k", "tmov"], grafica="muelle_ritmo", grafica2="muelle_k",
        decisiones=[dict(nombre="Sin muelle, ritmo nominal", valores=dict(muelle=False, tmov=0.8)),
                    dict(nombre="Con muelle, ritmo nominal", valores=dict(muelle=True, tmov=0.8)),
                    dict(nombre="Sin muelle, planta lenta (1,6 s)", valores=dict(muelle=False, tmov=1.6)),
                    dict(nombre="Con muelle, planta lenta (1,6 s)", valores=dict(muelle=True, tmov=1.6))]),
    "lab4": dict(
        titulo="Caso 4 · ¿Rápido o despacio?",
        intro="Un <b>UR5e</b> sube piezas de una cinta a una estantería. La línea entrega <b>una pieza cada 3 segundos</b> (o cada 6, si lo cambias). "
              "El robot puede subirla deprisa y esperar, o moverse despacio y aprovechar toda la ventana. "
              "También decides qué hace mientras espera.",
        pregunta="¿Moverse lo más despacio posible es siempre lo que menos gasta? ¿Depende del controlador?",
        tipo="pick_place", robot="ur5e", amplitud=60, ventana=3.0, tmovMin=0.2,
        inicial=dict(tmov=1.0, modo="motor", preposo=5, pieza=2.0, ventana=3),
        controles=["ventana", "pieza", "tmov", "modo", "preposo"], grafica="ritmo",
        decisiones=[dict(nombre="Rápido y esperar (0,7 s)", valores=dict(tmov=0.7)),
                    dict(nombre="Intermedio (1,0 s)", valores=dict(tmov=1.0)),
                    dict(nombre="Toda la ventana (1,5 s)", valores=dict(tmov=1.5))]),
    "lab5": dict(
        titulo="Caso 5 · La energía de frenar",
        intro="Dos <b>UR5e</b> suben piezas sin parar. Cada vez que <b>frenan</b>, el motor actúa como generador. "
              "Esa energía se pierde en una resistencia, salvo que cada robot la <b>guarde</b> con un recuperador propio "
              "o que los dos compartan un <b>bus de continua</b> y uno use lo que frena el otro.",
        pregunta="¿Se puede ahorrar sin comprar nada, solo cambiando cuándo se mueve cada robot?",
        tipo="pick_place", robot="ur5e", amplitud=60, dosRobots=True, inicial=dict(tmov=0.8, tesp=0.0, reg=0, bus=False, desfase=0, perfil="suave"),
        controles=["desfase", "reg", "bus", "perfil"], grafica="bus",
        decisiones=[dict(nombre="Buses separados, sin recuperar", valores=dict(reg=0, bus=False, desfase=0)),
                    dict(nombre="Buses separados, recuperando el 70 %", valores=dict(reg=0.7, bus=False, desfase=0)),
                    dict(nombre="Bus común, en fase", valores=dict(reg=0, bus=True, desfase=0)),
                    dict(nombre="Bus común, desfase 50 %", valores=dict(reg=0, bus=True, desfase=0.5))]),
    "libre": dict(
        titulo="Simulador libre",
        intro="Todos los controles a la vez. Útil para explorar, pero ojo: si cambias la tarea o el ritmo, "
              "los resultados ya no son comparables entre sí.",
        pregunta="¿Qué combinación de diseño y forma de moverse gasta menos para tu tarea?",
        tipo="pick_place", controles=["tarea", "tmov", "tesp", "modo", "material", "N", "cp", "k", "reg"],
        decisiones=[], grafica="ritmo_libre"),
}


WEB_PUBLICA = "https://alejandrogc1996.github.io/practica-robotica-verde/"

# Botón de pantalla completa: solo aparece si el navegador lo permite (en una pestaña propia sí; dentro de Colab, no)
BOTON_PANTALLA = """
<style>
#btnPantalla{position:fixed;bottom:12px;right:12px;z-index:9999;padding:6px 12px;border:1px solid #3b6fb6;border-radius:6px;
  background:#fff;color:#3b6fb6;font:600 14px system-ui,sans-serif;cursor:pointer;box-shadow:0 1px 4px rgba(0,0,0,.15)}
#btnPantalla:hover{background:#3b6fb6;color:#fff}
</style>
<button id="btnPantalla" hidden>Pantalla completa</button>
<script>
(function(){
  var b = document.getElementById("btnPantalla"), d = document.documentElement;
  if (!document.fullscreenEnabled || !d.requestFullscreen) return;
  b.hidden = false;
  b.onclick = function(){ document.fullscreenElement ? document.exitFullscreen() : d.requestFullscreen(); };
  document.addEventListener("fullscreenchange", function(){
    b.textContent = document.fullscreenElement ? "Salir de pantalla completa" : "Pantalla completa";
  });
})();
</script>
"""


AYUDA_COPIAR = r"""
<style>
.copiar{font-size:13px;padding:3px 10px;margin-left:8px;vertical-align:middle}
#cajaCopia{position:fixed;inset:0;background:rgba(0,0,0,.35);display:none;align-items:center;justify-content:center;z-index:10000}
#cajaCopia div{background:#fff;border-radius:8px;padding:14px;width:min(640px,92vw);font:14px system-ui,sans-serif}
#cajaCopia textarea{width:100%;height:220px;font:12px monospace;margin:8px 0}
</style>
<div id="cajaCopia"><div>No se ha podido copiar automáticamente. Selecciona el texto (Ctrl+A) y cópialo (Ctrl+C):
<textarea readonly></textarea><button onclick="document.getElementById('cajaCopia').style.display='none'">Cerrar</button></div></div>
<script>
// Copiar resultados: texto plano en Markdown (celdas del cuaderno) y HTML (Word, Google Docs)
window.tablaMarkdown = function (tabla) {
  const visible = el => el && getComputedStyle(el).display !== "none";
  const ths = [...tabla.querySelectorAll("thead th")];
  const cols = ths.map((th, i) => i).filter(i => visible(ths[i]) && ths[i].textContent.trim() && !ths[i].classList.contains("sin_copia"));
  const limpia = t => t.replace(/[↺✕▲▼]/g, "").replace(/\s+/g, " ").replace(/\|/g, "/").trim();
  const filas = [...tabla.querySelectorAll("tbody tr")].map(tr => { const tds = [...tr.children];
    return "| " + cols.map(i => limpia(tds[i] ? tds[i].textContent : "")).join(" | ") + " |"; });
  return ["| " + cols.map(i => limpia(ths[i].textContent)).join(" | ") + " |", "|" + cols.map(() => "---").join("|") + "|", ...filas].join("\n");
};
// El mismo texto en HTML (negritas, párrafos, listas y tablas con bordes): así Word o Google Docs lo pegan como tabla
window.mdAHtml = function (md) {
  const esc = t => t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const inl = t => esc(t).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>");
  const celdas = l => l.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map(c => c.trim());
  const B = "border:1px solid #9aa3b2;padding:2px 6px;", out = [], ls = md.split("\n"); let i = 0;
  while (i < ls.length) { const l = ls[i];
    if (/^\s*\|/.test(l)) { const fs = []; while (i < ls.length && /^\s*\|/.test(ls[i])) fs.push(ls[i++]);
      const cab = celdas(fs[0]), cuerpo = fs.slice(1).filter(f => !/^\s*\|[\s\-:|]+\|\s*$/.test(f)).map(celdas);
      out.push(`<table style="border-collapse:collapse;font-family:Calibri,Arial,sans-serif;font-size:10pt"><tr>${cab.map(c => `<th style="${B}background:#e8edf3;text-align:left"><p style="margin:0">${inl(c)}</p></th>`).join("")}</tr>` +
        cuerpo.map(r => `<tr>${r.map(c => `<td style="${B}"><p style="margin:0">${inl(c)}</p></td>`).join("")}</tr>`).join("") + "</table><p style=\"margin:0\">&nbsp;</p>"); continue; }
    if (/^\s*- /.test(l)) { const it = []; while (i < ls.length && /^\s*- /.test(ls[i])) it.push(ls[i++].replace(/^\s*- /, ""));
      out.push(`<ul>${it.map(x => `<li>${inl(x)}</li>`).join("")}</ul>`); continue; }
    if (l.trim()) out.push(`<p style="margin:0 0 6pt">${inl(l)}</p>`); i++; }
  return `<div style="font-family:Calibri,Arial,sans-serif;font-size:11pt">${out.join("\n")}</div>`;
};
window.copiarTexto = function (texto, boton) {
  const html = window.mdAHtml(texto);
  const ok = () => { if (!boton) return; const t = boton.textContent; boton.textContent = "Copiado: pégalo en tu documento"; setTimeout(() => boton.textContent = t, 2500); };
  const aMano = () => { const c = document.getElementById("cajaCopia"); c.querySelector("textarea").value = texto; c.style.display = "flex"; c.querySelector("textarea").select(); };
  const soloTexto = () => { const ta = document.createElement("textarea"); ta.value = texto; ta.style.position = "fixed"; ta.style.opacity = "0";
    document.body.appendChild(ta); ta.select(); let r = false; try { r = document.execCommand("copy"); } catch (e) {} ta.remove(); r ? ok() : aMano(); };
  const viejo = () => { // copia lo seleccionado con formato y, a la vez, el texto plano
    const d = document.createElement("div"); d.innerHTML = html; d.style.position = "fixed"; d.style.left = "-9999px"; document.body.appendChild(d);
    const al = ev => { ev.clipboardData.setData("text/html", html); ev.clipboardData.setData("text/plain", texto); ev.preventDefault(); };
    document.addEventListener("copy", al); const sel = getSelection(), rg = document.createRange(); rg.selectNodeContents(d); sel.removeAllRanges(); sel.addRange(rg);
    let r = false; try { r = document.execCommand("copy"); } catch (e) {} document.removeEventListener("copy", al); sel.removeAllRanges(); d.remove(); r ? ok() : soloTexto(); };
  if (navigator.clipboard && window.isSecureContext && window.ClipboardItem)
    navigator.clipboard.write([new ClipboardItem({"text/html":new Blob([html], {type:"text/html"}), "text/plain":new Blob([texto], {type:"text/plain"})})]).then(ok, viejo);
  else viejo();
};
</script>
"""


def _con_boton(pagina_html):
    return pagina_html.replace("</body>", BOTON_PANTALLA + AYUDA_COPIAR + "</body>", 1)


def pagina(escenario: str) -> str:
    """HTML completo de un laboratorio ya configurado."""
    esc = dict(ESCENARIOS[escenario], id=escenario)
    with open(os.path.join(WEB, "laboratorio.html"), encoding="utf-8") as f:
        base = f.read()
    inyeccion = "<script>window.ESCENARIO = " + json.dumps(esc, ensure_ascii=False) + ";</script>\n"
    marca = "<script>\n/* Escenario por defecto"
    return _con_boton(base.replace(marca, inyeccion + marca, 1))


def _mostrar(pagina_html, alto, clave):
    from IPython.display import HTML
    p = html.escape(pagina_html, quote=True).encode("ascii", "xmlcharrefreplace").decode("ascii")  # robusto ante codificaciones
    enlace = (f'<p style="margin:4px 0 8px;font:600 15px system-ui,sans-serif"><a href="{WEB_PUBLICA}{clave}.html" '
              f'target="_blank" rel="noopener">Abrir este caso en una pestaña nueva (más espacio)</a></p>')
    return HTML(enlace + f'<iframe srcdoc="{p}" style="width:100%;height:{alto}px;border:0" allow="fullscreen; clipboard-write"></iframe>')


def laboratorio(escenario="libre", alto=1250):
    """Muestra un laboratorio: 'lab1' ... 'lab5' o 'libre'."""
    return _mostrar(pagina(escenario), alto, escenario)


def lab1_aligerar():
    return laboratorio("lab1")


def lab2_contrapeso():
    return laboratorio("lab2")


def lab3_muelle():
    return laboratorio("lab3")


def lab4_ritmo():
    return laboratorio("lab4")


def lab5_frenado():
    return laboratorio("lab5")


def laboratorio_libre():
    return laboratorio("libre")


def pagina_celda(nombre):
    """HTML completo de 'celda' (caso 6) u 'optimizacion' (caso 7), con las operaciones y el núcleo incrustados."""
    from .celda import cargar_operaciones
    ops = list(cargar_operaciones().values())
    with open(os.path.join(WEB, "nucleo_celda.js"), encoding="utf-8") as f:
        nucleo = f.read()
    with open(os.path.join(WEB, f"{nombre}.html"), encoding="utf-8") as f:
        base = f.read()
    bloque = "<script>window.OPS = " + json.dumps(ops, ensure_ascii=False) + ";</script>\n<script>\n" + nucleo + "\n</script>"
    return _con_boton(base.replace("<!--NUCLEO_CELDA-->", bloque, 1))


def lab6_celda(alto=1500):
    return _mostrar(pagina_celda("celda"), alto, "lab6")


def lab7_optimizacion(alto=1050):
    return _mostrar(pagina_celda("optimizacion"), alto, "lab7")


PAGINAS = {"lab1": "Caso 1 · Aligerar y reductora", "lab2": "Caso 2 · Contrapeso", "lab3": "Caso 3 · Muelle",
           "lab4": "Caso 4 · ¿Rápido o despacio?", "lab5": "Caso 5 · Energía de frenado", "lab6": "Caso 6 · Programar la celda",
           "lab7": "Caso 7 · Optimizar y su coste", "libre": "Simulador libre del brazo"}


def generar_paginas(destino):
    """Escribe una página HTML por laboratorio + un índice (para GitHub Pages o para abrir en local)."""
    os.makedirs(destino, exist_ok=True)
    for k in PAGINAS:
        contenido = pagina_celda("celda") if k == "lab6" else pagina_celda("optimizacion") if k == "lab7" else pagina(k)
        with open(os.path.join(destino, f"{k}.html"), "w", encoding="utf-8") as f:
            f.write(contenido)
    enlaces = "\n".join(f'<li><a href="{k}.html">{t}</a></li>' for k, t in PAGINAS.items())
    with open(os.path.join(destino, "index.html"), "w", encoding="utf-8") as f:
        f.write(f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Práctica de Robótica Verde</title><style>body{{font:16px/1.6 system-ui,sans-serif;max-width:640px;margin:40px auto;padding:0 16px;color:#1d2433}}
a{{color:#3b6fb6}}li{{margin:6px 0}}</style></head><body><h1>Práctica de Robótica Verde</h1>
<p>Curso experto en IA y Algoritmos Verdes · Cátedra de Algoritmos Verdes</p><ol>{enlaces}</ol></body></html>""")
