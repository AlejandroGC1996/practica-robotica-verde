/* Núcleo de la celda en el navegador: el mismo modelo que greenrob/brazo.py y greenrob/celda.py.
   window.OPS lo inyecta Python desde greenrob/datos/operaciones.csv. */
window.CELDA = (() => {
  // ------------------------------------------------------------------ modelo del brazo (energía por ciclo)
  const G = 9.81, L = 0.5, CARGA = 2.0, LC = 0.2, A = 120*Math.PI/180/2;
  const MASA = {acero:6.0, aluminio:3.0, fibra_carbono:1.6};
  const MOTOR = {J:1e-4, kt:0.1, R:1.0, b:2e-5, P_dormido:1.0};
  const masa = d => MASA[d.material]*L/0.5, inercia = d => masa(d)*L*L/3 + d.contrapeso*LC*LC;
  function pot(d, th, w, a, c) { const J = inercia(d) + c*L*L, N = d.N;
    const tm = (J*a + G*(masa(d)*L/2 + c*L - d.contrapeso*LC)*Math.cos(th) + d.k*th)/N + MOTOR.J*N*a + MOTOR.b*N*w;
    const i = tm/MOTOR.kt; return MOTOR.R*i*i + tm*N*w; }
  function trapz(y, x) { let s = 0; for (let i = 1; i < x.length; i++) s += (x[i]-x[i-1])*(y[i]+y[i-1])/2; return s; }
  function energiaCiclo(d, t, n = 300) {
    let E = 0; const net = P => P > 0 ? P : d.reg*P;
    if (t.tipo === "vaiven") { const T = 2*t.tmov, om = 2*Math.PI/T, tt = [], P = [];
      for (let i = 0; i < 2*n; i++) { const x = T*i/(2*n-1), q = -A*Math.cos(om*x); tt.push(x); P.push(net(pot(d, q, A*om*Math.sin(om*x), A*om*om*Math.cos(om*x), CARGA))); }
      return trapz(P, tt) + d.preposo*T; }
    let T0 = 0;
    for (const [t0, t1, c] of [[-A, A, CARGA], [A, -A, 0]]) { const dd = t1-t0, T = t.tmov, tt = [], P = [];
      for (let i = 0; i < n; i++) { const x = T*i/(n-1), u = x/T;
        P.push(net(pot(d, t0 + dd*(10*u**3-15*u**4+6*u**5), dd/T*(30*u**2-60*u**3+30*u**4), dd/T**2*(60*u-180*u**2+120*u**3), c))); tt.push(x); }
      E += trapz(P, tt) + d.preposo*T; T0 += T;
      if (t.tesp > 0) { if (t.modo === "motor") E += net(pot(d, t1, 0, 0, t1 > 0 ? c : 0))*t.tesp + d.preposo*t.tesp;
        else E += (t.modo === "freno" ? d.preposo : MOTOR.P_dormido)*t.tesp; } }
    return E;
  }
  const BASE_D = {material:"aluminio", N:100, contrapeso:0, k:0, reg:0, preposo:5};
  const BASE_T = {tipo:"pick_place", tmov:0.6, tesp:0.3, modo:"motor"};   // ×1 = ritmo nominal rápido: movimientos de 0,6 s
  const muelleSint = (d, tmov) => { const om = 2*Math.PI/(2*tmov); return (inercia(d) + CARGA*L*L + MOTOR.J*d.N*d.N)*om*om; };
  const ROBOTS = [
    {id:0, nombre:"R0 · estándar", corto:"R0", desc:"Brazo de aluminio sin extras", d:{...BASE_D}, t:{...BASE_T}},
    {id:1, nombre:"R1 · con contrapeso", corto:"R1", desc:"Contrapeso que equilibra brazo y pieza: bueno despacio, malo deprisa",
     d:{...BASE_D, contrapeso:(masa(BASE_D)*L/2 + CARGA*L)/LC}, t:{...BASE_T}},
    {id:2, nombre:"R2 · con muelle", corto:"R2", desc:"Muelle sintonizado a un ritmo lento (pasadas de 1,2 s): muy eficiente cerca de ×1,5, peor si va más rápido o más lento",
     d:{...BASE_D, k:muelleSint(BASE_D, 1.2)}, t:{tipo:"vaiven", tmov:0.6, tesp:0, modo:"motor"}},
  ];
  // ------------------------------------------------------------------ operaciones y curvas
  const OPS = {}; for (const o of window.OPS) OPS[o.id] = o;
  const IDS = Object.keys(OPS).map(Number).sort((a, b) => a-b);
  const DEADLINE = Math.max(...IDS.map(i => OPS[i].deadline));
  const SMIN = Math.min(...IDS.map(i => OPS[i].s_min)), SMAX = Math.max(...IDS.map(i => OPS[i].s_max));
  const REF = energiaCiclo(BASE_D, BASE_T);
  const SG = Array.from({length:80}, (_, i) => SMIN + (SMAX-SMIN)*i/79);
  const CURVAS = ROBOTS.map(r => SG.map(s => energiaCiclo(r.d, {...r.t, tmov:r.t.tmov*s, tesp:r.t.tesp*s})/REF));
  function factor(r, s) { if (s <= SG[0]) return CURVAS[r][0]; if (s >= SG[79]) return CURVAS[r][79];
    const k = (s - SG[0])/(SG[1]-SG[0]), i = Math.floor(k), f = k - i; return CURVAS[r][i]*(1-f) + CURVAS[r][i+1]*f; }

  // ------------------------------------------------------------------ simulación (generador en serie, como celda.py)
  function reparar(seq) { seq = [...seq]; let cambio = true;
    while (cambio) { cambio = false;
      for (const op of [...seq]) for (const p of OPS[op].precedentes) if (seq.indexOf(p) > seq.indexOf(op)) { seq.splice(seq.indexOf(p), 1); seq.splice(seq.indexOf(op), 0, p); cambio = true; } }
    return seq; }
  function simular(plan, detalle = true) {
    const seq = reparar(plan.sec), libR = {}, libZ = {}, fin = {}, filas = [];
    let iniAnt = 0, E = 0;
    for (const op of seq) { const o = OPS[op], r = plan.rob[op], s = plan.s[op];
      let t0 = Math.max(iniAnt, libR[r] || 0, ...o.precedentes.map(p => fin[p]));
      if (o.zona !== "FreeZone") t0 = Math.max(t0, libZ[o.zona] || 0);
      const t1 = t0 + o.duracion*s, e = o.energia_base*factor(r, s);
      libR[r] = t1; if (o.zona !== "FreeZone") libZ[o.zona] = t1; fin[op] = t1; iniAnt = t0; E += e;
      if (detalle) filas.push({op, robot:r, zona:o.zona, ini:t0, fin:t1, s, e}); }
    const mk = Math.max(...Object.values(fin)), ret = Math.max(0, mk - DEADLINE);
    return {energia:E, makespan:mk, retraso:ret, cumple:ret <= 1e-9, detalle:filas, plan, secReal:seq};
  }
  const objetivo = r => r.energia + (r.retraso > 0 ? 300 + 200*r.retraso : 0);
  const energiaSinSimular = plan => IDS.reduce((a, i) => a + OPS[i].energia_base*factor(plan.rob[i], plan.s[i]), 0);
  const planBase = (s = 1) => ({sec:[...IDS], rob:Object.fromEntries(IDS.map(i => [i, OPS[i].robots[0]])), s:Object.fromEntries(IDS.map(i => [i, s]))});
  function rng(semilla) { let a = semilla >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const DIM = 3*IDS.length;
  function decodificar(x) { const n = IDS.length, idx = IDS.map((_, k) => k).sort((a, b) => x[a] - x[b] || a - b);
    const rob = {}, s = {};
    IDS.forEach((i, k) => { const c = OPS[i].robots; rob[i] = c[Math.min(Math.floor(x[n+k]*c.length), c.length-1)];
      s[i] = OPS[i].s_min + x[2*n+k]*(OPS[i].s_max - OPS[i].s_min); });
    return {sec:idx.map(k => IDS[k]), rob, s}; }
  const planAleatorio = R => decodificar(Array.from({length:DIM}, R));

  // ------------------------------------------------------------------ optimización con coste de cómputo
  function Registro(metodo, coste) { this.metodo = metodo; this.n = 0; this.mejor = Infinity; this.mejorRes = null; this.mejorX = null; this.hist = []; this.coste = coste; }
  Registro.prototype.evaluar = function (x) { const res = simular(decodificar(x), false), f = objetivo(res); this.n++;
    if (f < this.mejor) { this.mejor = f; this.mejorRes = res; this.mejorX = [...x]; }
    this.hist.push({n:this.n, Ecomp:this.n*this.coste.seg*this.coste.W/3600, f:this.mejor, E:this.mejorRes.energia, cumple:this.mejorRes.cumple});
    return [f, res]; };
  function aleatoria(n, semilla, coste) { const R = rng(semilla), reg = new Registro("Búsqueda aleatoria", coste);
    for (let i = 0; i < n; i++) reg.evaluar(Array.from({length:DIM}, R)); return reg; }
  function hijo(pob, i, F, CR, R) { const n = pob.length; let a, b, c;
    do a = Math.floor(R()*n); while (a === i); do b = Math.floor(R()*n); while (b === i || b === a); do c = Math.floor(R()*n); while (c === i || c === a || c === b);
    const jr = Math.floor(R()*DIM);
    return pob[i].map((v, j) => (R() < CR || j === jr) ? Math.min(1, Math.max(0, pob[a][j] + F*(pob[b][j] - pob[c][j]))) : v); }
  function de(presupuesto, semilla, coste, pobl = 30, F = 0.5, CR = 0.8) {
    const R = rng(semilla), reg = new Registro("Evolución diferencial", coste);
    const pob = Array.from({length:pobl}, () => Array.from({length:DIM}, R)), fit = pob.map(x => reg.evaluar(x)[0]);
    while (reg.n < presupuesto) for (let i = 0; i < pobl && reg.n < presupuesto; i++) { const h = hijo(pob, i, F, CR, R), [f] = reg.evaluar(h); if (f <= fit[i]) { pob[i] = h; fit[i] = f; } }
    return reg; }
  function deSubrogado(presupuesto, semilla, coste, participacion = 0.3, pobl = 30, cand = 5, F = 0.5, CR = 0.8, K = 5) {
    // híbrido: energía con el modelo físico (barato); el makespan lo predice un subrogado k-NN entrenado con lo ya simulado
    const R = rng(semilla), reg = new Registro(`Evolución diferencial + subrogado (${Math.round(participacion*100)} %)`, coste);
    const pob = Array.from({length:pobl}, () => Array.from({length:DIM}, R)), X = [], Y = [], fit = [];
    for (const x of pob) { const [f, res] = reg.evaluar(x); X.push(x); Y.push(res.makespan); fit.push(f); }
    const k = Math.max(1, Math.round(participacion*pobl));
    const predMk = x => { const d = X.map((xi, j) => { let s = 0; for (let q = 0; q < DIM; q++) { const z = xi[q] - x[q]; s += z*z; } return [s, j]; });
      d.sort((a, b) => a[0] - b[0]); let num = 0, den = 0; for (let q = 0; q < Math.min(K, d.length); q++) { const w = 1/(Math.sqrt(d[q][0]) + 1e-9); num += w*Y[d[q][1]]; den += w; } return num/den; };
    while (reg.n < presupuesto) {
      const mejores = [];
      for (let i = 0; i < pobl; i++) { let best = null;
        for (let c = 0; c < cand; c++) { const h = hijo(pob, i, F, CR, R), plan = decodificar(h), mk = predMk(h);
          const fp = objetivo({energia:energiaSinSimular(plan), retraso:Math.max(0, mk - DEADLINE)});
          if (!best || fp < best.fp) best = {h, fp, i}; }
        mejores.push({...best, mejora:best.fp - fit[i]}); }
      mejores.sort((a, b) => a.mejora - b.mejora);
      for (const m of mejores.slice(0, k)) { if (reg.n >= presupuesto) break; const [f, res] = reg.evaluar(m.h); X.push(m.h); Y.push(res.makespan);
        if (f <= fit[m.i]) { pob[m.i] = m.h; fit[m.i] = f; } } }
    return reg; }

  return {ROBOTS, OPS, IDS, DEADLINE, SMIN, SMAX, SG, CURVAS, factor, reparar, simular, objetivo, planBase, planAleatorio, rng, decodificar,
          aleatoria, de, deSubrogado, energiaSinSimular};
})();
