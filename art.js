/* Canvas and SVG art: project cards, Life OS card, background tiles, hero network.
   Only declarations here; main.js calls the start/draw functions once the page state (lang, pick, reduced, stills) exists. */

/* ---------- Life OS card: a sentence types itself, then becomes actions for the right module ---------- */
async function startLifeCard() {
  const box = $('#lifeArt'), typed = $('.typed', box), acts = $('.acts', box), wait = ms => new Promise(r => setTimeout(r, ms));
  const chip = ([m, v]) => `<b><i>+ ${m}</i>${v}</b>`;
  if (reduced) { stills.push(() => { const [t, a] = LIFE[lang][0]; typed.textContent = t; acts.innerHTML = a.map(chip).join('') }); return }
  for (let k = 0; ; k++) {
    const [t, a] = LIFE[lang][k % LIFE.en.length];
    acts.innerHTML = ''; typed.textContent = '';
    for (const ch of t) { typed.textContent += ch; await wait(45) }
    await wait(350);
    for (const x of a) { acts.insertAdjacentHTML('beforeend', chip(x)); await wait(300) }
    await wait(2200);
  }
}

/* ---------- project art on canvas: runs only while on screen ---------- */
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, easeOut = t => 1 - Math.pow(1 - t, 3);
const GOLD = '#d4a024', GOLD2 = '#f2c45a';
function artLoop(c, draw, still) {  // still: the second of the story shown with reduced motion
  const x = c.getContext('2d'); let W = 0, H = 0, on = false, t = 0, last = 0;
  const fit = () => { const r = c.getBoundingClientRect(), d = devicePixelRatio || 1; W = r.width; H = r.height; c.width = W * d; c.height = H * d; x.setTransform(d, 0, 0, d, 0, 0) };
  const frame = now => { if (!on) return; const dt = Math.min(.05, (now - last) / 1000); last = now; t += dt; x.clearRect(0, 0, W, H); draw(x, W, H, t, dt); requestAnimationFrame(frame) };
  if (reduced) {
    const paint = () => {
      fit(); if (!W) return;
      for (; t < still; t += .05) { x.clearRect(0, 0, W, H); draw(x, W, H, t, .05) }  // play up to the still once, so the story's state exists
      x.clearRect(0, 0, W, H); draw(x, W, H, still, 0);
    };
    new ResizeObserver(paint).observe(c); stills.push(paint); document.fonts?.ready.then(paint); return;
  }
  new IntersectionObserver(([e]) => { const was = on; on = e.isIntersecting; if (on && !was) { fit(); last = performance.now(); requestAnimationFrame(frame) } }).observe(c);
  addEventListener('resize', fit);
}

function startProjectArt() {
  startCreateLife();
  startGreenWaterGuard();
  startThesisJourney();
  startLearningPlatform();
}

/* Create Life: the whole system. Gold core = local LLaMA; voice ring = voice ID (a stranger bounces off, the owner gets in);
   sparks = knowledge filling the gauge; full gauge = shockwave + code rewrite (version up); three locks = core principles; log lines. 14 s story. */
function startCreateLife() {
  const LOOP = 14, FUNCS = ['listen()', 'respond()', 'learn()', 'evaluate()', 'remember()'], BASE = 26;  // BASE: radius of the voice ring
  let sparks = [], fill = .35, waves = [], nextSpark = 0, flare = 0, ver = 12, logs = [], said = {}, cycle = -1, now = 0;
  const log = s => { logs.push({ s, t: now }); if (logs.length > 3) logs.shift() };
  const once = (key, cond, fn) => { if (cond && !said[key]) { said[key] = 1; fn() } };

  const drawCore = (x, cx, cy, r, glow) => {
    const g = x.createRadialGradient(cx, cy, 1, cx, cy, r * 2.2);
    g.addColorStop(0, '#fff6d8'); g.addColorStop(.25, GOLD2); g.addColorStop(.55, `rgba(212,160,36,${Math.min(1, .35 * glow)})`); g.addColorStop(1, 'rgba(212,160,36,0)');
    x.fillStyle = g; x.beginPath(); x.arc(cx, cy, r * 2.2, 0, 7); x.fill();
  };
  const drawRing = (x, cx, cy, r0, amp, t, alpha) => {
    x.lineCap = 'round'; x.lineWidth = 2;
    for (let i = 0; i < 64; i++) {
      const a = i / 64 * Math.PI * 2, v = Math.abs(Math.sin(i * .7 + t * 3) * Math.sin(i * .23 - t * 1.7)), len = 3 + v * amp;
      x.strokeStyle = `rgba(242,196,90,${clamp(alpha * (.3 + .7 * v))})`;
      x.beginPath(); x.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0); x.lineTo(cx + Math.cos(a) * (r0 + len), cy + Math.sin(a) * (r0 + len)); x.stroke();
    }
  };
  const drawLock = (x, px, py, s) => {
    x.strokeStyle = GOLD2; x.lineWidth = 1.4; x.beginPath(); x.arc(px, py - s * .35, s * .38, Math.PI, 0); x.stroke();
    x.fillStyle = GOLD; x.fillRect(px - s * .55, py - s * .35, s * 1.1, s * .85);
  };
  /* a voice wave from the bottom-right corner; bounce = the ring refuses it */
  const drawVoice = (x, { W, H, cx, cy }, t, prog, rgb, bounce) => {
    if (prog <= 0 || prog >= 1) return;
    const sx = W - 6, sy = H - 6, len0 = Math.hypot(cx - sx, cy - sy), ux = (cx - sx) / len0, uy = (cy - sy) / len0;
    const reach = len0 - BASE - 12, head = bounce ? (prog < .6 ? lerp(0, reach, prog / .6) : lerp(reach, reach * .55, (prog - .6) / .4)) : lerp(0, reach + 4, prog);
    const a = bounce && prog > .6 ? 1 - (prog - .6) / .4 : 1, x0 = Math.max(0, head - 150);
    x.beginPath();
    for (let d = x0; d <= head; d += 2) {
      const o = Math.sin(d * .11 - t * 10) * Math.sin(d * .03 + t) * 20 * clamp((d - (head - 150)) / 60);
      const px = sx + ux * d - uy * o, py = sy + uy * d + ux * o;
      d === x0 ? x.moveTo(px, py) : x.lineTo(px, py);
    }
    x.strokeStyle = `rgba(${rgb},${a})`; x.lineWidth = 2; x.stroke();
  };
  /* knowledge sparks spiral in; each one absorbed fills the gauge */
  const moveSparks = (x, { W, cx, cy }, t, dt) => {
    if (t > nextSpark) {
      const a = -Math.PI / 2 + (Math.random() - .5) * Math.PI * 1.1, d = W * .45;
      sparks.push({ x: cx + Math.cos(a) * d, y: cy + Math.sin(a) * d, v: 60 + Math.random() * 40, sw: (Math.random() - .5) * 1.2 });
      nextSpark = t + .4 + Math.random() * .4;
    }
    flare = Math.max(0, flare - dt * 2);
    for (let i = sparks.length - 1; i >= 0; i--) {
      const s = sparks[i], dx = cx - s.x, dy = cy - s.y, d = Math.hypot(dx, dy);
      if (d < BASE + 6) { sparks.splice(i, 1); fill += .07; flare = Math.max(flare, .7); if (Math.random() < .35) log({ en: '[learn] new source absorbed', fr: '[apprend] nouvelle source assimilée' }); continue }
      const sp = s.v * (1 + 110 / (d + 20)) * dt;
      s.x += (dx / d) * sp + (-dy / d) * s.sw * sp; s.y += (dy / d) * sp + (dx / d) * s.sw * sp;
      x.fillStyle = 'rgba(243,239,230,.9)'; x.shadowColor = GOLD2; x.shadowBlur = 8; x.beginPath(); x.arc(s.x, s.y, 1.7, 0, 7); x.fill(); x.shadowBlur = 0;
    }
  };
  /* full gauge: rewrite, version up, shockwave */
  const evolve = (x, { cx, cy }, t) => {
    if (fill >= 1) { fill = 0; ver++; waves.push({ t }); const f = FUNCS[ver % FUNCS.length]; log({ en: `[evolve] v${ver}: ${f} rewritten`, fr: `[évolue] v${ver} : ${f} réécrite` }); setTimeout(() => log({ en: '[core] principles intact 🔒', fr: '[noyau] principes intacts 🔒' }), 900) }
    for (let i = waves.length - 1; i >= 0; i--) {
      const a = t - waves[i].t; if (a > 1.6) { waves.splice(i, 1); continue }
      x.strokeStyle = `rgba(242,196,90,${.8 * (1 - a / 1.6)})`; x.lineWidth = 2.5 * (1 - a / 1.6) + .5; x.beginPath(); x.arc(cx, cy, BASE + a * 200, 0, 7); x.stroke();
    }
  };
  const drawMind = (x, { W, H, cx, cy }, t, block, listening) => {
    if (block > 0) { x.strokeStyle = `rgba(200,80,70,${.7 * block})`; x.lineWidth = 2; x.beginPath(); const ba = Math.atan2(H - 6 - cy, W - 6 - cx); x.arc(cx, cy, BASE + 30, ba - .65, ba + .65); x.stroke() }
    x.strokeStyle = 'rgba(212,160,36,.18)'; x.lineWidth = 2; x.beginPath(); x.arc(cx, cy, BASE + 34, 0, 7); x.stroke();
    x.strokeStyle = GOLD2; x.beginPath(); x.arc(cx, cy, BASE + 34, -Math.PI / 2, -Math.PI / 2 + fill * Math.PI * 2); x.stroke();
    drawRing(x, cx, cy, BASE, 6 + 16 * Math.max(flare, listening * .9) + 4 * fill, t, .45 + .55 * Math.max(flare, listening, fill * .6));
    drawCore(x, cx, cy, 9 + fill * 3 + flare * 2, 1 + flare);
    x.strokeStyle = 'rgba(212,160,36,.12)'; x.lineWidth = 1; x.setLineDash([2, 5]); x.beginPath(); x.arc(cx, cy, BASE + 50, 0, 7); x.stroke(); x.setLineDash([]);
    for (let i = 0; i < 3; i++) { const a = t * .25 + i * Math.PI * 2 / 3; drawLock(x, cx + Math.cos(a) * (BASE + 50), cy + Math.sin(a) * (BASE + 50) + 2, 8) }
  };
  /* version, speaker label and the last three log lines */
  const drawHud = (x, { W, H }, t, p, stranger, owner) => {
    x.font = '600 10.5px ui-monospace, Consolas, monospace'; x.textAlign = 'right'; x.fillStyle = '#9d978a';
    x.fillText('version ', W - 14 - x.measureText('v' + ver).width, 22); x.fillStyle = GOLD2; x.fillText('v' + ver, W - 14, 22);
    x.textAlign = 'left';
    if (stranger > .5 && stranger < 1) { x.fillStyle = `rgba(200,110,100,${1 - clamp((stranger - .85) / .15)})`; x.fillText(pick({ en: 'unknown ✗', fr: 'inconnu ✗' }), 14, 22) }
    else if (owner > .3 && p < 9) { x.fillStyle = `rgba(243,239,230,${1 - clamp((p - 8.4) / .6)})`; x.fillText(pick({ en: 'owner ✓', fr: 'propriétaire ✓' }), 14, 22) }
    x.textAlign = 'left';
    logs.forEach((l, i) => { const age = t - l.t; x.fillStyle = `rgba(157,151,138,${clamp(age / .3) * (1 - clamp((age - 5) / 1))})`; x.fillText(pick(l.s), 14, H - 14 - (logs.length - 1 - i) * 14) });
  };

  artLoop($('#lifeCore'), (x, W, H, t, dt) => {
    now = t;
    const box = { W, H, cx: W * .5, cy: H * .5 }, p = t % LOOP, k = Math.floor(t / LOOP);
    if (k !== cycle) { cycle = k; said = {} }
    const stranger = clamp((p - 1) / 2.5), owner = clamp((p - 5) / 3);
    drawVoice(x, box, t, stranger, '120,118,112', true);
    drawVoice(x, box, t, owner, '243,239,230', false);
    once('s', stranger > .6, () => log({ en: '[voice] unknown speaker ✗ ignored', fr: '[voix] voix inconnue ✗ ignorée' }));
    once('o', owner > .97, () => { log({ en: '[voice] owner verified ✓', fr: '[voix] propriétaire vérifié ✓' }); flare = 1 });
    const block = stranger > .55 && stranger < .8 ? 1 - Math.abs((stranger - .675) / .125) : 0, listening = owner > .5 && owner < 1 ? 1 : 0;
    moveSparks(x, box, t, dt);
    evolve(x, box, t);
    drawMind(x, box, t, block, listening);
    drawHud(x, box, t, p, stranger, owner);
  }, 8);
}

/* GreenWaterGuard: water -> fuel cell -> ESP32 -> cloud; readings travel as packets, the on-device model answers. 12 s: clean, pollution, clears */
function startGreenWaterGuard() {
  const RED = '#e0675a', WATER = '#8fd3ff', OK = '#5ef0a0', smooth = v => v * v * (3 - 2 * v);
  const LABELS = { en: ['water', 'fuel cell', 'ESP32', 'cloud', 'water OK', 'pollution detected', 'on-device model'],
                   fr: ['eau', 'pile microbienne', 'ESP32', 'cloud', 'eau conforme', 'pollution détectée', 'modèle embarqué'] };
  let pollution = 0;  // 0 (clean) to 1
  const READINGS = [
    ['pH', () => (7.2 - pollution * .6).toFixed(1)],
    ['T', () => '18.4 °C'],
    ['EC', () => (1.4 + pollution * .9).toFixed(1) + ' mS'],
    ['DO', () => (6.8 - pollution * 3.1).toFixed(1) + ' mg/L'],
    ['MFC', () => Math.round(470 - pollution * 330) + ' mV']
  ];
  const mono = s => `600 ${s}px ui-monospace, Consolas, monospace`;

  /* the icon inside stage i, drawn around (0, 0) */
  const ICONS = [
    (x, t, bad) => { x.fillStyle = bad ? '#b08455' : WATER; x.beginPath(); x.moveTo(0, -9); x.bezierCurveTo(7, 0, 7, 8, 0, 8); x.bezierCurveTo(-7, 8, -7, 0, 0, -9); x.fill() },
    (x, t) => { x.fillStyle = GOLD2; for (let k = 0; k < 6; k++) { x.beginPath(); x.arc(-7 + k * 2.8, 2 + Math.sin(k + t * 3), 1.6, 0, 7); x.fill() } x.fillStyle = '#3a3a46'; x.fillRect(-9, 5, 18, 3) },
    x => { x.strokeStyle = GOLD2; x.lineWidth = 1.3; x.strokeRect(-7, -7, 14, 14); for (let k = -4; k <= 4; k += 4) { x.beginPath(); x.moveTo(k, -7); x.lineTo(k, -10); x.moveTo(k, 7); x.lineTo(k, 10); x.stroke() } },
    x => { x.strokeStyle = GOLD2; x.lineWidth = 1.4; x.beginPath(); x.arc(-4, 2, 5, Math.PI * .5, Math.PI * 1.5); x.arc(1, -2, 6, Math.PI, 0); x.arc(6, 2, 4, -Math.PI * .5, Math.PI * .5); x.closePath(); x.stroke() }
  ];
  const drawStage = (x, nx, cy, i, label, t, bad) => {
    x.fillStyle = '#121219'; x.strokeStyle = i ? GOLD : WATER; x.lineWidth = 1.5;
    x.beginPath(); x.arc(nx, cy, 17, 0, 7); x.fill(); x.stroke();
    x.save(); x.translate(nx, cy);
    ICONS[i](x, t, bad);
    x.restore();
    x.font = mono(9); x.textAlign = 'center'; x.fillStyle = '#9d978a'; x.fillText(label, nx, cy + 30);
  };
  const drawPackets = (x, nodeX, cy, t, bad) => {
    for (let i = 0; i < 4; i++) { const q = (t * .6 + i / 4) % 1; x.fillStyle = bad ? 'rgba(176,132,85,.9)' : 'rgba(143,211,255,.9)'; x.beginPath(); x.arc(lerp(nodeX[0] + 18, nodeX[1] - 18, q), cy, 2, 0, 7); x.fill() }
    READINGS.forEach(([name, value], i) => {
      const q = (t * .22 + i / READINGS.length) % 1, px = lerp(nodeX[1], nodeX[3], q), hot = bad && (name === 'MFC' || name === 'DO');
      x.font = mono(9.5); const s = `${name} ${value()}`, w = x.measureText(s).width + 10, py = cy - 26 - (i % 3) * 16;  // three rows: with five readings, two rows put neighbours on top of each other
      x.globalAlpha = clamp(q / .08) * clamp((1 - q) / .08);
      x.fillStyle = 'rgba(18,18,25,.92)'; x.strokeStyle = hot ? RED : '#4a3e26'; x.lineWidth = 1;
      x.beginPath(); x.roundRect(px - w / 2, py - 10, w, 14, 7); x.fill(); x.stroke();
      x.fillStyle = hot ? RED : GOLD2; x.textAlign = 'center'; x.fillText(s, px, py + 1);
      x.globalAlpha = 1;
    });
  };

  artLoop($('#phdArt'), (x, W, H, t) => {
    const p = t % 12, label = LABELS[lang];
    pollution = smooth(clamp((p - 4) / 1.2)) * (1 - smooth(clamp((p - 8) / 1.5)));
    const bad = pollution > .5, cy = H * .5, nodeX = [W * .09, W * .33, W * .6, W * .87];
    x.setLineDash([3, 5]); x.strokeStyle = '#3a3427'; x.lineWidth = 1.5; x.beginPath(); x.moveTo(nodeX[0], cy); x.lineTo(nodeX[3], cy); x.stroke(); x.setLineDash([]);
    nodeX.forEach((nx, i) => drawStage(x, nx, cy, i, label[i], t, bad));
    drawPackets(x, nodeX, cy, t, bad);
    x.font = '700 11px Manrope, sans-serif'; x.textAlign = 'right'; x.fillStyle = bad ? RED : OK; x.fillText(bad ? label[5] : label[4], W - 12, H - 12);
    x.textAlign = 'left'; x.font = mono(9); x.fillStyle = '#9d978a'; x.fillText(label[6], 12, H - 12);
  }, 7);
}

/* Thesis ecosystem: a dot travels the four tools; the stops add pages, ThesisVault adds the cover and the cap */
function startThesisJourney() {
  const ROUTE = 'M42 58 C 72 26, 102 26, 132 58 S 192 90, 222 58 S 282 26, 312 58', NS = 'http://www.w3.org/2000/svg';
  const path = document.createElementNS(NS, 'path'); path.setAttribute('d', ROUTE);  // SVG path: where the dot is
  const route2d = new Path2D(ROUTE), total = path.getTotalLength();
  const STOPS = [[42, 'ThesisMatcher', { en: 'subject', fr: 'sujet' }], [132, 'ThesisPilot', { en: 'research', fr: 'recherche' }], [222, 'ThesisLens', { en: 'sources', fr: 'sources' }], [312, 'ThesisVault', { en: 'publish', fr: 'publication' }]];
  const LOOP = 9, TRAVEL = 6, at = i => TRAVEL * i / 3;
  const PAGES = [[0, 0], [1, 0], [1, .25], [1, .5], [2, 0], [2, .25]];  // [stop, delay after the dot reaches it]
  const SX = 392, SY = 132, PW = 62, PH = 7, GAP = 8.5;  // the thesis stack: position and page size

  const drawStops = (x, tt) => STOPS.forEach(([sx, name, sub], i) => {
    const lit = tt >= at(i) - .05;
    x.beginPath(); x.arc(sx, 58, 10, 0, 7); x.fillStyle = '#0b0b10'; x.fill(); x.lineWidth = 2; x.strokeStyle = lit ? GOLD : '#3a3427'; x.stroke();
    if (lit) { x.beginPath(); x.arc(sx, 58, 4, 0, 7); x.fillStyle = GOLD; x.fill() }
    x.textAlign = 'center'; x.font = '700 11px Manrope, sans-serif'; x.fillStyle = '#f3efe6'; x.fillText(name, sx, 96);
    x.font = '600 10px Manrope, sans-serif'; x.fillStyle = '#9d978a'; x.fillText(pick(sub), sx, 111);
  });
  const drawPages = (x, tt) => PAGES.forEach(([stop, delay], j) => {
    const st = at(stop) + delay; if (tt < st) return;
    const q = easeOut(clamp((tt - st) / .7)), px = lerp(STOPS[stop][0], SX, q), py = lerp(58, SY - PH - j * GAP, q) - Math.sin(q * Math.PI) * 40, w = PW * (.4 + .6 * q);
    x.save(); x.translate(px, py); x.rotate((1 - q) * -.5); x.fillStyle = '#e9e3d6'; x.fillRect(-w / 2, 0, w, PH); x.restore();
  });
  const drawCover = (x, top, cv) => {
    const y = lerp(top - 70, top, cv);
    x.fillStyle = GOLD; x.fillRect(SX - PW / 2 - 3, y, PW + 6, 11);
    x.font = '800 8px "Bricolage Grotesque", sans-serif'; x.fillStyle = '#120d02'; x.textAlign = 'center'; x.fillText(lang === 'fr' ? 'THÈSE' : 'THESIS', SX, y + 8.5);
  };
  const drawCap = (x, top, cp) => {
    x.save(); x.translate(SX + 4, lerp(top - 70, top - 1, cp)); x.rotate(lerp(-.6, -.12, cp));
    x.fillStyle = '#1b1b23'; x.strokeStyle = GOLD; x.lineWidth = 1;
    x.beginPath(); x.moveTo(-26, -11); x.lineTo(0, -20); x.lineTo(26, -11); x.lineTo(0, -2); x.closePath(); x.fill(); x.stroke();
    x.fillRect(-13, -8, 26, 8); x.strokeRect(-13, -8, 26, 8);
    x.strokeStyle = GOLD2; x.beginPath(); x.moveTo(0, -12); x.lineTo(21, -9); x.lineTo(21, 4); x.stroke();
    x.restore();
  };

  artLoop($('#thesisArt'), (x, W, H, t) => {
    const s = Math.min(W / 440, H / 150), tt = t % LOOP, fade = 1 - clamp((tt - (LOOP - .5)) / .5);
    x.save(); x.translate((W - 440 * s) / 2, (H - 150 * s) / 2); x.scale(s, s);
    x.setLineDash([5, 6]); x.strokeStyle = '#3a3427'; x.lineWidth = 2; x.stroke(route2d); x.setLineDash([]);
    drawStops(x, tt);
    if (tt < TRAVEL + .3) { const p = path.getPointAtLength(total * clamp(tt / TRAVEL)); x.fillStyle = GOLD2; x.shadowColor = GOLD; x.shadowBlur = 12; x.beginPath(); x.arc(p.x, p.y, 6, 0, 7); x.fill(); x.shadowBlur = 0 }
    x.globalAlpha = fade;
    x.fillStyle = 'rgba(212,160,36,.25)'; x.fillRect(SX - 42, SY + 1, 84, 1);
    drawPages(x, tt);
    const top = SY - 11 - PAGES.length * GAP, cv = easeOut(clamp((tt - at(3) - .1) / .6)), cp = easeOut(clamp((tt - at(3) - .7) / .6));
    if (cv > 0) drawCover(x, top, cv);
    if (cp > 0) drawCap(x, top, cp);
    x.restore();
  }, 8);
}

/* My learning platform: a course code is typed and unlocks the course; modules fill their progress while an explainer video plays */
function startLearningPlatform() {
  const LOOP = 10, CODE = 'CLD-4F7K-92QX';
  const roundRect = (x, a, b, w, h, r) => { x.beginPath(); x.roundRect(a, b, w, h, r) };

  /* 1. the course code, then the link to the course */
  const drawCode = (x, t, tt) => {
    const typed = clamp((tt - .3) / 1.7), ok = easeOut(clamp((tt - 2.1) / .5));
    roundRect(x, 14, 52, 126, 34, 9); x.fillStyle = '#0b0b10'; x.fill(); x.lineWidth = 1.5; x.strokeStyle = ok > 0 ? GOLD : '#3a3427'; x.stroke();
    x.font = '700 10px Manrope, sans-serif'; x.textAlign = 'left'; x.fillStyle = '#9d978a'; x.fillText(pick({ en: 'course code', fr: 'code du cours' }), 16, 44);
    x.font = '700 11px "JetBrains Mono", monospace, sans-serif'; x.fillStyle = '#f3efe6';
    x.fillText(CODE.slice(0, Math.round(typed * CODE.length)) + (tt < 2.1 && Math.floor(t * 3) % 2 ? '|' : ''), 22, 73);
    if (ok > 0) { x.strokeStyle = GOLD2; x.lineWidth = 2.4; x.lineCap = 'round'; x.beginPath(); x.moveTo(113, 70); x.lineTo(118, 75); x.lineTo(128, 64); x.stroke() }
    x.setLineDash([4, 5]); x.strokeStyle = '#3a3427'; x.lineWidth = 1.6; x.beginPath(); x.moveTo(144, 69); x.lineTo(170, 69); x.stroke(); x.setLineDash([]);
    if (ok > 0) { const p = clamp((tt - 2.4) / .8); x.fillStyle = GOLD2; x.shadowColor = GOLD; x.shadowBlur = 10; x.beginPath(); x.arc(lerp(144, 170, p), 69, 4, 0, 7); x.fill(); x.shadowBlur = 0 }
  };
  /* 2. modules: one row after the other, each fills its progress */
  const drawModules = (x, tt, fade) => {
    for (let i = 0; i < 4; i++) {
      const st = 3 + i * 1.1, vis = easeOut(clamp((tt - st + .4) / .5)), pr = clamp((tt - st) / 1.1), y = 34 + i * 25;
      if (vis <= 0) continue;
      x.globalAlpha = fade * vis;
      roundRect(x, 176, y, 128, 19, 6); x.fillStyle = '#16161d'; x.fill();
      x.fillStyle = pr >= 1 ? GOLD : '#2a2a33'; x.beginPath(); x.arc(188, y + 9.5, 5, 0, 7); x.fill();
      if (pr >= 1) { x.strokeStyle = '#120d02'; x.lineWidth = 1.5; x.beginPath(); x.moveTo(185.5, y + 9.5); x.lineTo(187.5, y + 11.5); x.lineTo(191, y + 7.5); x.stroke() }
      x.font = '700 9px Manrope, sans-serif'; x.fillStyle = '#f3efe6'; x.fillText('Module ' + (i + 1), 198, y + 12.5);
      x.fillStyle = '#2a2a33'; x.fillRect(248, y + 8, 48, 3); x.fillStyle = GOLD2; x.fillRect(248, y + 8, 48 * pr, 3);
    }
  };
  /* 3. the explainer video (YouTube) */
  const drawVideo = (x, t, tt, fade) => {
    const pv = easeOut(clamp((tt - 4.2) / .7));
    if (pv <= 0) return;
    x.save(); x.translate(366, 74); x.scale(.7 + .3 * pv, .7 + .3 * pv); x.globalAlpha = fade * pv;
    roundRect(x, -56, -38, 112, 76, 10); x.fillStyle = '#0b0b10'; x.fill(); x.strokeStyle = '#3a3427'; x.lineWidth = 1.5; x.stroke();
    const pulse = 1 + Math.sin(t * 3) * .04;
    x.fillStyle = '#e70013'; x.shadowColor = 'rgba(231,0,19,.6)'; x.shadowBlur = 14; roundRect(x, -19 * pulse, -19 * pulse, 38 * pulse, 27 * pulse, 8); x.fill(); x.shadowBlur = 0;
    x.fillStyle = '#fff'; x.beginPath(); x.moveTo(-5, -10); x.lineTo(8, -5.5); x.lineTo(-5, -1); x.closePath(); x.fill();
    const vp = clamp((tt - 5) / 4);
    x.fillStyle = '#2a2a33'; x.fillRect(-46, 24, 92, 3); x.fillStyle = '#e70013'; x.fillRect(-46, 24, 92 * vp, 3);
    x.restore();
  };

  artLoop($('#learnArt'), (x, W, H, t) => {
    const s = Math.min(W / 440, H / 150), tt = t % LOOP, fade = 1 - clamp((tt - (LOOP - .6)) / .6);
    x.save(); x.translate((W - 440 * s) / 2, (H - 150 * s) / 2); x.scale(s, s); x.globalAlpha = fade;
    drawCode(x, t, tt);
    drawModules(x, tt, fade);
    x.globalAlpha = fade;
    drawVideo(x, t, tt, fade);
    x.restore();
  }, 9);
}

function tileArt() {
  /* Nabeul-style ceramic tiles, drawn as line art */
  const FRAME = '<rect x="3" y="3" width="94" height="94" rx="2"/><rect x="8" y="8" width="84" height="84" rx="1"/>';
  const CORNERS = '<path d="M23 3A20 20 0 0 1 3 23M77 3A20 20 0 0 0 97 23M3 77A20 20 0 0 1 23 97M97 77A20 20 0 0 1 77 97"/>';
  const square = (r, rot) => `<rect x="${50 - r}" y="${50 - r}" width="${2 * r}" height="${2 * r}" transform="rotate(${rot} 50 50)"/>`;
  const petals = (n, cy, rx, ry, off = 0) => Array.from({ length: n }, (_, k) => `<ellipse cx="50" cy="${cy}" rx="${rx}" ry="${ry}" transform="rotate(${off + k * 360 / n} 50 50)"/>`).join('');
  const diamond = (x, y, r) => `<path d="M${x} ${y - r}L${x + r} ${y}L${x} ${y + r}L${x - r} ${y}z"/><circle cx="${x}" cy="${y}" r="3"/>`;
  const ART = [
    FRAME + CORNERS + square(27, 0) + square(27, 45) + '<circle cx="50" cy="50" r="15"/>' + square(8, 0) + square(8, 45),
    FRAME + CORNERS + petals(4, 28, 9, 19) + petals(4, 32, 5, 12, 45) + '<circle cx="50" cy="50" r="6"/>',
    FRAME + [[25, 25], [75, 25], [25, 75], [75, 75], [50, 50]].map(([x, y]) => diamond(x, y, 20)).join(''),
    FRAME + CORNERS + '<circle cx="50" cy="50" r="38"/><circle cx="50" cy="50" r="31"/><circle cx="50" cy="50" r="22"/>' + square(14, 0) + square(14, 45) + '<circle cx="50" cy="50" r="5"/>',
    FRAME + CORNERS + '<path d="M50 14C70 32 70 68 50 86 30 68 30 32 50 14z"/><path d="M14 50C32 30 68 30 86 50 68 70 32 70 14 50z"/>' + petals(4, 39, 4, 7, 45) + '<circle cx="50" cy="50" r="7"/><circle cx="50" cy="50" r="2"/>'
  ];
  return { ART, FRAME };
}
/* footer tray: the same tiles, quiet until hovered */
function drawTray() {
  const kh = '<g fill="currentColor" stroke="none" transform="translate(29 21) scale(.42)"><path fill-rule="evenodd" d="M50 0C30 0 20 22 17 40C14 56 12 66 0 75C3 82 10 85 19 87L18 112C18 122 24 126 34 128L35 137H65L66 128C76 126 82 122 82 112L81 87C90 85 97 82 100 75C88 66 86 56 83 40C80 22 70 0 50 0ZM50 47A15 15 0 1 0 50.01 47ZM50 51A11 11 0 1 1 49.99 51ZM50 57A5 5 0 1 0 50.01 57Z"/></g>';
  const tray = $('.tray'), { ART, FRAME } = tileArt();
  [...ART, FRAME + kh].forEach(art => { const el = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); el.setAttribute('viewBox', '0 0 100 100'); el.innerHTML = art; tray.append(el) });
}

/* ---------- Tunisian motifs: big, faint, scattered behind the sections below the hero ---------- */
function drawMotifs() {
  const ART = tileArt().ART.map(art => ['0 0 100 100', art]);
  /* hand-placed layout: each tile is anchored to a page element so the overlaps hold on any screen.
     [design, size, x, y, rotation]; x and y are functions of the page geometry */
  const box = document.createElement('div'); box.className = 'motifs'; box.setAttribute('aria-hidden', 'true'); document.body.append(box);
  const pageBox = el => { const r = el.getBoundingClientRect(); return { l: r.left, r: r.right, t: r.top + scrollY, b: r.bottom + scrollY } };
  const topOf = sel => pageBox($(sel)).t, nth = (sel, i) => pageBox($$(sel)[i]);
  function place() {
    const top = $('.hero').offsetHeight, W = box.clientWidth || innerWidth, k = innerWidth < 700 ? .6 : 1;
    const proj = $$('#projects article'), tally = pageBox($('.tally')), card3 = pageBox($$('#publications .pub')[1]);
    const LAYOUT = [
      [1, 303, W * .22, topOf('#about') + 28, 160],
      [0, 292, W * .86, topOf('#about') + 731, -41],
      [0, 265, W * .283, tally.b - 27, 14],
      [0, 323, W * .865, topOf('#experience') + 381, -174],
      [0, 344, -W * .04, topOf('#projects') + 269, -120],
      [2, 309, pageBox(proj[1]).r, pageBox(proj[1]).b + 9, -68],
      [1, 233, W * .011, topOf('#certs') + 103, -98],
      [1, 330, W, topOf('#training') + 189, 3],
      [1, 266, 0, topOf('#training') + 832, -122],
      [0, 364, W * .83, card3.t - .2 * 364 * k, -179],
      [4, 225, W * .43, topOf('.motto') + .2 * 225 * k, 86]
    ];
    box.style.top = top + 'px'; box.innerHTML = '';
    for (const [a, s0, x, y, rot] of LAYOUT) {
      const s = s0 * k, el = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      el.setAttribute('viewBox', ART[a][0]); el.innerHTML = ART[a][1];
      el.style.cssText = `width:${s}px;height:${s}px;left:${(x - s / 2).toFixed(0)}px;top:${(y - top - s / 2).toFixed(0)}px;transform:rotate(${rot}deg)`;
      box.append(el);
    }
  }
  new ResizeObserver(place).observe($('main')); document.fonts?.ready.then(place);  // language, Show more and window size all move the anchors
}

/* ---------- hero network: cloud/IoT nodes that reach for the pointer ---------- */
function startHeroNet() {
  const cv = $('#net'), ctx = cv.getContext('2d');
  let w, h, dpr, pts = [], mouse = { x: -9999, y: -9999 }, raf;
  function size() {
    dpr = Math.min(devicePixelRatio || 1, 2); w = cv.offsetWidth; h = cv.offsetHeight;
    cv.width = w * dpr; cv.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const n = Math.round(Math.min(110, w * h / 14000));
    pts = Array.from({ length: n }, () => ({ x: Math.random() * w, y: Math.random() * h, vx: (Math.random() - .5) * .35, vy: (Math.random() - .5) * .35, r: Math.random() * 1.6 + .6, g: Math.random() < .14 }));
  }
  function move() {
    for (const p of pts) {
      p.x += p.vx; p.y += p.vy;
      if (p.x < 0 || p.x > w) p.vx *= -1;
      if (p.y < 0 || p.y > h) p.vy *= -1;
      const dx = mouse.x - p.x, dy = mouse.y - p.y, d = Math.hypot(dx, dy);
      if (d < 180) { p.x += dx * .006; p.y += dy * .006 }
    }
  }
  /* each dot links to its 5 nearest neighbours at most */
  function drawEdges() {
    const edges = [], count = new Map();
    for (let i = 0; i < pts.length; i++) for (let j = i + 1; j < pts.length; j++) { const d = Math.hypot(pts[i].x - pts[j].x, pts[i].y - pts[j].y); if (d < 130) edges.push([d, pts[i], pts[j]]) }
    edges.sort((x, y) => x[0] - y[0]);
    for (const [d, a, b] of edges) {
      if ((count.get(a) || 0) >= 5 || (count.get(b) || 0) >= 5) continue;
      count.set(a, (count.get(a) || 0) + 1); count.set(b, (count.get(b) || 0) + 1);
      ctx.strokeStyle = `rgba(212,160,36,${(1 - d / 130) * .15})`; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }
  }
  function drawDots() {
    for (const p of pts) {
      const d = Math.hypot(mouse.x - p.x, mouse.y - p.y);
      if (d < 180) { ctx.strokeStyle = `rgba(242,196,90,${(1 - d / 180) * .3})`; ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(mouse.x, mouse.y); ctx.stroke() }
      ctx.fillStyle = p.g ? 'rgba(242,196,90,.6)' : 'rgba(243,239,230,.3)';
      ctx.beginPath(); ctx.arc(p.x, p.y, p.g ? p.r + 1 : p.r, 0, 7); ctx.fill();
    }
  }
  function frame() {
    ctx.clearRect(0, 0, w, h);
    move();
    drawEdges();
    drawDots();
    if (!reduced) raf = requestAnimationFrame(frame);
  }
  size(); addEventListener('resize', () => { size(); if (reduced) frame() });
  const hero = $('.hero');
  hero.addEventListener('pointermove', e => { const r = cv.getBoundingClientRect(); mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top });
  hero.addEventListener('pointerleave', () => { mouse.x = mouse.y = -9999 });
  new IntersectionObserver(([e]) => { cancelAnimationFrame(raf); if (e.isIntersecting) frame() }).observe(hero);
}
