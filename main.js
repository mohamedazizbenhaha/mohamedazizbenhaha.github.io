/* Interactions. Copy and data: data.js (and programmes.js, generated). Canvas and SVG art: art.js. */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const stills = [];  // reduced motion: repaints of the frozen art, run again on language change
const store = { get: k => { try { return localStorage.getItem(k) } catch { return null } }, set: (k, v) => { try { localStorage.setItem(k, v) } catch {} } };

/* ---------- training programmes ---------- */
let pgroup = 'infra';
const hrsHTML = c => `<b class="hrs">${c.h}<small>h</small></b>`;
function renderProgs() {
  const items = PROGS[pgroup];
  const row = (c, i) => `<li><button type="button" class="prog" data-p="${i}" aria-haspopup="dialog">${hrsHTML(c)}`
    + `<span class="prog-txt"><b class="prog-h">${pick(c.title)}</b><span class="prog-p">${pick(c.sub)}</span></span>`
    + `<span class="prog-go">${PUI[lang].open}<svg><use href="#i-arrow"/></svg></span></button></li>`;
  $('#progs').innerHTML = items.map(row).join('');
  $('#moreProgs').parentElement.hidden = items.length <= 3;
}
$$('#training .seg button').forEach(b => b.addEventListener('click', () => {
  setGroup(b.dataset.group); setHash('#training/' + groupSlug(pgroup));
}));
/* shareable links: #training/<tab> and #training/<tab>/<course> */
function setGroup(g) { pgroup = g; $$('#training .seg button').forEach(x => x.setAttribute('aria-pressed', x.dataset.group === g)); renderProgs() }
const setHash = h => { try { history.replaceState(null, '', location.pathname + location.search + h) } catch {} };
const groupSlug = g => ({ infra: 'infrastructure', cloud: 'devops-cloud', data: lang === 'fr' ? 'IA-data' : 'AI-data', sec: lang === 'fr' ? 'securite' : 'security' })[g] || g;  // the tab as written in the link
const ALIAS = { infrastructure: 'infra', 'devops-cloud': 'cloud', 'ai-data': 'data', 'ia-data': 'data', security: 'sec', securite: 'sec' };  // older short links (infra, sec) still open
const groupFromSlug = s => ALIAS[s.toLowerCase()] || s;
const slug = c => c.file.en.replace(/-\d+h$/, '').toLowerCase();
let hashBefore = '';  // what to put back when the course window closes
const progDlg = $('#progDlg');
const COURSE = {}; Object.values(PROGS).flat().forEach(c => COURSE[c.n] = c);
const mailTo = (s, b, t) => `mailto:mohamedaziz.benhaha@gmail.com?subject=${encodeURIComponent(s + t)}&body=${encodeURIComponent(b(t))}`;
const actionLink = (kind, href, icon, label) => `<a class="btn ${kind}" href="${href}" target="_blank" rel="noopener"><svg><use href="#i-${icon}"/></svg><span>${label}</span></a>`;
/* Preview (PDF), Book, Customise; without a pdf (career track) Book is the main button */
const pmActions = (u, t, pdf) => `<div class="pm-actions">${pdf ? actionLink('btn-gold', pdf, 'ext', u.pdf) : ''}`
  + actionLink(pdf ? 'btn-ghost' : 'btn-gold', mailTo(u.bsubj, u.bbody, t), 'mail', u.book)
  + `${actionLink('btn-ghost', mailTo(u.subj, u.body, t), 'arrow', u.cust)}</div>`;
function showDlg(key) { progDlg.dataset.k = key; if (!progDlg.open) progDlg.showModal(); progDlg.scrollTop = 0; $('.pm-in', progDlg).scrollTop = 0 }
const progFacts = (c, u) => [[u.aud, pick(c.aud)], [u.pre, pick(c.pre)], ...(c.cert ? [[u.cert, pick(c.cert).join('<br>')]] : [])]
  .map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
/* phases as [name, focus, hours, optional], then the buffer */
const progPhases = (c, u) => c.ph.map(([name, focus, h, opt]) => `<li><b>${pick(name)}${opt ? ` <em>(${u.opt})</em>` : ''}</b><span>${pick(focus)}</span><i>${h} h</i></li>`).join('')
  + (c.buf ? `<li class="buf"><b>${u.buf}</b><span>${u.bufF}</span><i>${c.buf} h</i></li>` : '');
function openProg(n, back) {
  const c = COURSE[n], u = PUI[lang], t = pick(c.title);
  const backBtn = back != null ? `<button type="button" class="pm-back" data-t="${back}"><svg><use href="#i-arrow"/></svg>${pick(TRACKS[back].t)}</button>` : '';
  $('#progBody').innerHTML = `${backBtn}<header class="pm-head">${hrsHTML(c)}<div><p class="pm-kicker">${u.kicker}${c.opt ? ` · +${c.opt} h ${u.opt}` : ''}</p><h2 id="pTitle">${t}</h2></div></header>
    <p class="pm-lede">${pick(c.sub)}</p>
    <dl class="pm-facts">${progFacts(c, u)}</dl>
    <h3 class="pm-sub">${u.struct}</h3>
    <ol class="pm-phases">${progPhases(c, u)}</ol>
    ${pmActions(u, t, `/res/programmes/pdf/${c.file[lang]}.pdf`)}`;
  if (!progDlg.open || progDlg.dataset.k[0] !== 'c') hashBefore = location.hash;  // also from a career track's window
  showDlg('c' + n + (back != null ? ':' + back : ''));
  setHash('#training/' + groupSlug(Object.keys(PROGS).find(g => PROGS[g].includes(c))) + '/' + slug(c));
}
function renderTracks() { $('#tracks').innerHTML = TRACKS.map((k, i) => `<li><button type="button" data-t="${i}" aria-haspopup="dialog">${pick(k.tag)} · ${k.h} h</button></li>`).join('') }
function openTrack(i) {
  const k = TRACKS[i], u = PUI[lang], v = TUI[lang], t = pick(k.t), rest = k.h - k.c.reduce((a, n) => a + COURSE[n].h, 0);
  const course = n => { const c = COURSE[n]; return `<li><button type="button" data-n="${n}"><b>${pick(c.title)}</b><span>${pick(c.sub)}</span><i>${c.h} h</i><svg><use href="#i-arrow"/></svg></button></li>` };
  const review = rest ? `<li class="buf"><b>${v.rest}</b><span>${v.restF}</span><i>${rest} h</i></li>` : '';
  $('#progBody').innerHTML = `<header class="pm-head">${hrsHTML(k)}<div><p class="pm-kicker">${v.kicker}</p><h2 id="pTitle">${t}</h2></div></header>
    <p class="pm-lede">${pick(k.s)}</p>
    <h3 class="pm-sub">${v.courses}</h3>
    <ol class="pm-phases pm-courses">${k.c.map(course).join('')}${review}</ol>
    ${pmActions(u, t)}`;
  if (progDlg.open && progDlg.dataset.k[0] === 'c') setHash(hashBefore);
  showDlg('t' + i);
}
$('#tracks').addEventListener('click', e => { const b = e.target.closest('[data-t]'); if (b) openTrack(+b.dataset.t) });
$('#progBody').addEventListener('click', e => { const b = e.target.closest('[data-n],[data-t]'); if (b) b.dataset.t ? openTrack(+b.dataset.t) : openProg(+b.dataset.n, +progDlg.dataset.k.slice(1)) });
/* redraw the open dialog (language change). dataset.k: x<group>:<i> experience, s subprojects, t<i> track, c<n>[:<track>] course */
const reopenDlg = () => {
  const k = progDlg.dataset.k;
  if (!progDlg.open || !k) return;
  if (k[0] === 'x') return openExp(...k.slice(1).split(':'));
  if (k[0] === 's') return openSubs();
  const [a, b] = k.slice(1).split(':');
  k[0] === 't' ? openTrack(+a) : openProg(+a, b == null ? null : +b);
};
$('#progs').addEventListener('click', e => { const b = e.target.closest('[data-p]'); if (b) openProg(PROGS[pgroup][+b.dataset.p].n, null) });

/* ---------- dialogs: close button, backdrop click ---------- */
$$('.modal').forEach(d => {
  $$('[data-close]', d).forEach(b => b.addEventListener('click', () => d.close()));
  d.addEventListener('click', e => { if (e.target === d) d.close() });
});

/* ---------- platform film: the player loads on click and is removed on close.
   On an upright phone: "Turn your phone" first, then the film, always wide (style.css turns it). ---------- */
const FILM = { en: 'cneTgiqh5IM', fr: '_GUqf6zkR_8' }, filmDlg = $('#filmDlg'), upright = matchMedia('(max-width:720px) and (orientation:portrait)');
let filmWait;
function playFilm() {
  clearTimeout(filmWait);
  if (!filmDlg.open || !filmDlg.classList.replace('wait', 'play')) return;
  $('#filmBox').innerHTML = `<iframe src="https://www.youtube-nocookie.com/embed/${FILM[lang]}?autoplay=1&rel=0&playsinline=1&hl=${lang}&enablejsapi=1&origin=${encodeURIComponent(location.origin)}" title="${$('#filmBtn span').textContent}" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>`;
}
$('#filmBtn').addEventListener('click', () => {
  filmDlg.classList.add('wait'); filmDlg.showModal();
  if (upright.matches) filmWait = setTimeout(playFilm, 2200); else playFilm();
});
upright.addEventListener('change', playFilm);
/* On phones YouTube starts a film muted, with its automatic captions. Ask its player for sound (once) and for no captions (all along: they come back by themselves). */
const YT = 'https://www.youtube-nocookie.com', tellFilm = m => $('#filmBox iframe')?.contentWindow.postMessage(JSON.stringify(m), YT);
const filmDo = (func, ...args) => tellFilm({ event: 'command', func, args });
$('#filmBox').addEventListener('load', () => tellFilm({ event: 'listening', id: 1 }), true);
let soundAsked = false, askedAt = 0;
addEventListener('message', e => {
  if (e.origin !== YT) return;
  let t; try { t = JSON.parse(e.data).info?.currentTime } catch { return }
  if (!(t > 0) || Date.now() - askedAt < 1000) return; // once a second: each request makes the player answer, and a flood slows the film
  askedAt = Date.now();
  filmDo('unloadModule', 'captions');
  if (!soundAsked) { soundAsked = true; filmDo('unMute') }
});
filmDlg.addEventListener('close', () => { clearTimeout(filmWait); soundAsked = false; filmDlg.classList.remove('wait', 'play'); $('#filmBox').innerHTML = '' });

/* ---------- contact mailto links get a default subject ---------- */
const MAIL = 'mailto:mohamedaziz.benhaha@gmail.com';
function setMailSubjects() { $$(`a[href^="${MAIL}"]:not(.pm-actions a)`).forEach(a => a.href = `${MAIL}?subject=${encodeURIComponent(UI[lang].subj)}`) }

/* ---------- motto: both lines start and end at the same edges ---------- */
function fitMotto() {
  const q = $('.motto blockquote'), W = q.clientWidth;
  $$('.motto .ml').forEach(l => {
    l.style.fontSize = '100px';
    for (let k = 0; k < 3; k++) l.style.fontSize = Math.min(parseFloat(l.style.fontSize) * W / l.getBoundingClientRect().width, 140) + 'px';
  });
}

/* « J’ » before a vowel: « J’entraîne », not « Je entraîne » */
const elided = word => lang === 'fr' && /^[aeéèiouh]/i.test(word);

/* ---------- hero name: both lines share the same width ---------- */
function fitName() {
  const [a, b] = $$('.name .nl'), box = $('.hero-text');
  const m = $('.rotator').cloneNode();
  m.style.cssText = 'position:absolute;visibility:hidden;white-space:nowrap;min-height:0';
  m.innerHTML = 'I <span class="rot">' + ROLES.en[0] + '</span>';
  box.append(m);
  const W = Math.min(m.getBoundingClientRect().width * .96, box.clientWidth);
  m.remove();
  $('.rotator').style.maxWidth = lang === 'fr' ? W + 'px' : '';  // French lines wrap at the name's width instead of running past it
  a.style.fontSize = b.style.fontSize = '100px';
  for (let k = 0; k < 3; k++) a.style.fontSize = Math.min(parseFloat(a.style.fontSize) * W / a.getBoundingClientRect().width, 112) + 'px';
  b.style.fontSize = a.style.fontSize;
  for (let k = 0; k < 3; k++) b.style.fontSize = parseFloat(b.style.fontSize) * a.getBoundingClientRect().width / b.getBoundingClientRect().width + 'px';
  // the role line is as tall as its longest role, so typing never moves the page
  m.style.cssText = `position:absolute;visibility:hidden;min-height:0;width:${lang === 'fr' ? Math.min(W, box.clientWidth) : box.clientWidth}px`;
  box.append(m);
  $('.rotator').style.minHeight = Math.max(...ROLES[lang].map(w => { m.innerHTML = `${lang === 'fr' ? (elided(w) ? 'J’' : 'Je ') : 'I '}${w}<span class="caret"></span>`; return m.getBoundingClientRect().height })) + 'px';
  m.remove();
}

/* ---------- language ---------- */
let lang = location.pathname.startsWith('/fr') ? 'fr' : (store.get('lang') || ((navigator.language || '').startsWith('fr') ? 'fr' : 'en'));  // /fr/ is the pre-rendered French page
const EN = window.EN_COPY || {};  // /fr/ ships the English copy (its own HTML is French); / reads it from the page
if (!window.EN_COPY) $$('[data-i18n]').forEach(el => { EN[el.dataset.i18n] = el.innerHTML });
const pick = v => (v && typeof v === 'object' && !Array.isArray(v)) ? v[lang] : v;

function applyLang() {
  document.documentElement.lang = lang;
  document.title = lang === 'fr' ? 'Mohamed Aziz BEN HAHA · Formateur Cloud, DevOps & IA (Tunisie, France)' : 'Mohamed Aziz BEN HAHA · Cloud, DevOps & AI Trainer (Tunisia, France)';
  $$('[data-cv]').forEach(a => a.href = `/res/CV-Mohamed-Aziz-Ben-Haha${lang === 'fr' ? '' : '-EN'}.pdf`);  // resume PDF in the page language
  $$('[data-i18n]').forEach(el => { const k = el.dataset.i18n; el.innerHTML = (lang === 'fr' ? FR[k] : EN[k]) ?? EN[k] });
  const [en, fr] = $$('#lang span');
  en.classList.toggle('on', lang === 'en'); fr.classList.toggle('on', lang === 'fr');
  $('#lang').setAttribute('aria-label', lang === 'en' ? 'Passer en français' : 'Switch to English');
  $('#lang').href = lang === 'en' ? '/fr/' : '/'; $('#lang').hreflang = $('#lang').lang = lang === 'en' ? 'fr' : 'en';  // a real link: Google finds /fr/ from the home page
  sizeDeck(); renderDeck(); renderXrows(); renderProgs(); renderTracks(); reopenDlg(); setMailSubjects();
  fitMotto(); subLabels(); fitName(); restartRotator(); stills.forEach(f => f());
  $$('.count.done').forEach(el => el.textContent = fmt(+el.dataset.to) + (el.dataset.suffix || ''));
  setMoreLabel();
}
// name intro (the <head> script decides when): once built, fly to the top bar's logo and name
if (document.documentElement.classList.contains('intro-on')) {
  const intro = $('#intro'), logo = $('.intro-logo', intro), name = $('.intro-text', intro);
  const end = () => { document.documentElement.classList.remove('intro-on'); intro.remove(); };
  const fly = () => {
    if (!intro.isConnected) return;
    const to = $('.brand img'), label = $('.brand span'), a = logo.getBoundingClientRect(), b = to.getBoundingClientRect(), n = name.getBoundingClientRect();
    // on a phone the bar has no room for the name: it folds into the logo and fades
    const shown = label.offsetWidth > 0, t = shown ? label.getBoundingClientRect() : b, k = shown ? t.width / n.width : .1;
    intro.classList.add('landing');
    const go = (el, from, box, s, o) => el.animate([{ transform: 'none', opacity: 1 }, { transform: `translate(${box.left - from.left}px,${box.top + box.height / 2 - (from.top + from.height / 2)}px) scale(${s})`, opacity: o }], { duration: 750, easing: 'cubic-bezier(.65,0,.2,1)', fill: 'forwards' });
    go(name, n, t, k, shown ? 1 : 0);
    go(logo, a, b, b.width / a.width, 1).finished.then(end);
  };
  document.fonts.ready.then(() => intro.style.setProperty('--d', `${$('.intro-name', intro).offsetWidth / 2}px`));
  intro.addEventListener('click', end);  // a tap skips it
  const step = logo.getAnimations().find(x => x.animationName === 'intro-step');
  (step ? step.finished : Promise.resolve()).then(() => setTimeout(fly, 230));
}

// one blink over the page, the change happens while it is covered
function blink(change) {
  const b = $('#blink'); b.classList.remove('swap'); void b.offsetWidth; b.classList.add('swap'); setTimeout(change, 260);
}
function toggleLang() {
  lang = lang === 'en' ? 'fr' : 'en'; store.set('lang', lang); applyLang();
  const hash = location.hash.replace(/^(#training\/)([^/]+)/, (m, a, g) => a + groupSlug(groupFromSlug(g)));  // the tab's name follows the language
  try { history.replaceState(null, '', (lang === 'fr' ? '/fr/' : '/') + hash) } catch {}
}
$('#lang').addEventListener('click', e => { e.preventDefault(); blink(toggleLang) });

/* ---------- experience: a box of tickets to scroll, filters on its left ---------- */
/* one experience entry (see ExpEntry in data.js): heading and lists, shared by the ticket and the phone dialog */
const expStart = e => pick(e[2]).split(' · ')[0];
const expRole = ([org, role]) => `${pick(role)} <span>@ ${pick(org)}</span>`;
const expLists = ([, , , pts, stack]) => `<ul class="pts">${pick(pts).map(p => `<li>${p}</li>`).join('')}</ul><ul class="chips">${stack.map(s => `<li>${s}</li>`).join('')}</ul>`;
const deck = $('#deck'), deckList = $('#deckList'), deckNav = $$('.deck-nav button', deck);
const deckMax = () => deckList.scrollHeight - deckList.clientHeight;
let deckIdx = 0, deckAim = null, deckAimT;  // deckAim: where a running arrow scroll is heading, so quick presses add up
const tickets = g => EXP[g].map(e => {
  const [when, ...where] = pick(e[2]).split(' · ');
  return `<article class="tkt"><p class="tkt-stub"><b>${when}</b>${where.length ? `<span>${where.join(' · ')}</span>` : ''}</p><div class="tkt-body"><h3>${expRole(e)}</h3>${expLists(e)}</div></article>`;
}).join('');
/* Desktop: the box shows three tickets and a quarter of the fourth, so people see it scrolls. One box height for all groups:
   a group of four sets the least, a longer group of three may add to it while the box still fits the screen. */
const DECKW = matchMedia('(min-width:1021px)'), DECK_PAD = 18, DECK_GAP = 12;  // padding and gap of .deck-list in style.css
let deckNat = {}, deckH = 0;
const deckNeed = h => h.length > 3 ? DECK_PAD + h[0] + h[1] + h[2] + 3 * DECK_GAP + h[3] / 4 : 2 * DECK_PAD + h.reduce((x, y) => x + y, 0) + (h.length - 1) * DECK_GAP;
function sizeDeck() {
  if (!DECKW.matches) return;
  const probe = deckList.cloneNode(false); probe.removeAttribute('id');
  probe.style.cssText = `position:absolute;visibility:hidden;height:auto;width:${deckList.offsetWidth}px`;
  deck.append(probe);
  Object.keys(EXP).forEach(g => { probe.innerHTML = tickets(g); deckNat[g] = [...probe.children].map(x => x.offsetHeight) });
  probe.remove();
  const all = Object.values(deckNat), least = Math.max(...all.filter(h => h.length > 3).map(deckNeed));
  deckH = Math.ceil(Math.max(least, Math.min(Math.max(...all.map(deckNeed)), innerHeight - 100)));
  deck.style.setProperty('--deck-h', deckH + 2 + 'px');  // + the border
}
/* the spare height goes to the tickets, equally */
function fitTickets() {
  const h = deckNat[xGroup()], x = DECKW.matches && h.length > 3 ? (deckH - deckNeed(h)) / 3.25 : 0;
  [...deckList.children].forEach((t, i) => t.style.minHeight = x ? h[i] + x + 'px' : '');
}
function renderDeck() {
  $$('.seg button', deck).forEach(b => { b.dataset.n = EXP[b.dataset.group].length; if (b.dataset.group === xGroup()) deckList.setAttribute('aria-label', b.textContent) });
  deckList.innerHTML = tickets(xGroup()); fitTickets();
  deckNav.forEach((b, i) => b.setAttribute('aria-label', UI[lang][i ? 'next' : 'prev']));
  deckMark();
}
/* the gold ticket follows the scroll: the reading line slides from the top of the box to its bottom, so the first and last tickets both get their turn */
function deckMark() {
  const max = deckMax(), s = deckList.scrollTop, line = max > 0 ? s * deckList.scrollHeight / max : 0, t = [...deckList.children];
  deckIdx = t.findIndex(x => line < x.offsetTop + x.offsetHeight); if (deckIdx < 0) deckIdx = t.length - 1;
  t.forEach((x, i) => x.classList.toggle('on', i === deckIdx));
  deckList.classList.toggle('up', s > 4); deckList.classList.toggle('down', s < max - 4);
  $('.deck-nav', deck).hidden = max <= 4;
  const label = `${deckIdx + 1} / ${t.length}`, out = $('.deck-nav span', deck);
  if (out.textContent !== label) out.textContent = label;
  deckNav[0].disabled = deckIdx === 0; deckNav[1].disabled = deckIdx === t.length - 1;
}
function deckGo(i) {
  const t = deckList.children[i], last = deckList.children.length - 1; if (!t) return;
  const top = i === 0 ? 0 : i === last ? deckMax() : (t.offsetTop + t.offsetHeight / 2) * deckMax() / deckList.scrollHeight;
  deckList.scrollTo({ top, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
}
deckList.addEventListener('scroll', deckMark, { passive: true });
deckNav.forEach(b => b.addEventListener('click', () => {
  deckAim = Math.max(0, Math.min(deckList.children.length - 1, (deckAim ?? deckIdx) + +b.dataset.d));
  clearTimeout(deckAimT); deckAimT = setTimeout(() => deckAim = null, 800); deckGo(deckAim);
}));
$$('.seg button', deck).forEach(b => b.addEventListener('click', () => {
  $$('.seg button', deck).forEach(x => x.setAttribute('aria-selected', x === b));
  deckAim = null; renderDeck(); deckList.scrollTop = 0; deckMark();
  deckList.classList.remove('swap'); void deckList.offsetWidth; deckList.classList.add('swap');
}));

/* ---------- phone view (CSS shows these under 720px only) ---------- */
/* Experience: one row per entry (place + dates), details in the dialog */
const xGroup = () => $('#experience .seg [aria-selected=true]').dataset.group;
function renderXrows() {
  const row = (e, i) => `<li><button type="button" class="xrow" data-i="${i}" aria-haspopup="dialog"><span><b>${pick(e[0])}</b><small>${expStart(e)}</small></span>`
    + `<span class="xrow-go">${UI[lang].det}<svg><use href="#i-arrow"/></svg></span></button></li>`;
  $('#xrows').innerHTML = EXP[xGroup()].map(row).join('');
}
function openExp(g, i) {
  const e = EXP[g][+i];
  $('#progBody').innerHTML = `<div class="xp"><p class="pm-kicker">${pick(e[2])}</p><h2 id="pTitle">${expRole(e)}</h2>${expLists(e)}</div>`;
  showDlg('x' + g + ':' + i);
}
$('#xrows').addEventListener('click', e => { const b = e.target.closest('[data-i]'); if (b) openExp(xGroup(), b.dataset.i) });
$$('#experience .seg button').forEach(b => b.addEventListener('click', renderXrows));
/* Projects: the subproject groups, in the dialog */
function openSubs() {
  const box = document.createElement('div'); box.className = 'subs-dlg';
  $$('#projects .subgrp').forEach(g => box.append(g.cloneNode(true)));
  $$('.reveal', box).forEach(el => el.classList.remove('reveal'));
  $('#progBody').innerHTML = `<h2 id="pTitle">${$('#projects .sub').textContent}</h2>`; $('#progBody').append(box);
  showDlg('s');
}
$('#subOpen').addEventListener('click', openSubs);
/* Desktop: the subprojects hide in a drawer under their project's row; the project title opens it. Phones keep the dialog above. */
const SUBW = matchMedia('(min-width: 721px)');
const subWord = n => lang === 'fr' ? `${n} sous-projets` : `${n} subprojects`;
function subLabels() { $$('#projects .sp-badge').forEach(b => b.innerHTML = `${subWord(b.dataset.n)}<i></i>`) }
/* a drawer under the card's row, opened by its title */
function addDrawer(card) {
  const group = $(`#projects>.subgrp[data-subs="${card.dataset.subs}"]`), h = $('h3', card);
  const n = $$('.mini', group).length;
  const panel = document.createElement('div'); panel.className = 'sp-drawer';
  panel.dataset.subs = card.dataset.subs;  // the tablet layout places each drawer under its row
  panel.innerHTML = '<div><div class="sp-drawer-in"></div></div>';
  const inner = $('.sp-drawer-in', panel);
  [$('.subgrp-h', group), $('.minis', group)].forEach(el => { const c = el.cloneNode(true); c.classList.remove('reveal'); $$('.reveal', c).forEach(x => x.classList.remove('reveal')); inner.append(c) });
  inner.style.setProperty('--cols', n <= 4 ? n : n <= 6 || n === 9 ? 3 : 4);  // rows: up to 4 in one line, 3+2, 3+3, 4+3, 4+4, 3+3+3
  card.closest('.hl').after(panel);
  const badge = document.createElement('span'); badge.className = 'sp-badge'; badge.dataset.n = n; h.append(badge);
  card.classList.add('sp-on');
  const title = document.createElement('span'); title.className = 'sp-t'; title.setAttribute('role', 'button'); title.tabIndex = 0; title.setAttribute('aria-expanded', 'false');
  title.append(...[...h.childNodes].filter(node => node !== badge)); h.prepend(title);
  const notch = () => { const r = card.getBoundingClientRect(), pr = panel.getBoundingClientRect(); inner.style.setProperty('--nx', Math.round(r.left + r.width / 2 - pr.left) + 'px') };
  const toggle = () => {
    const open = !card.classList.contains('sp-open');
    $$('#projects .sp-drawer.open').forEach(d => { if (d !== panel) d.classList.remove('open') });
    $$('#projects .proj.sp-open').forEach(x => { if (x !== card) { x.classList.remove('sp-open'); $('.sp-t', x).setAttribute('aria-expanded', 'false') } });
    notch(); panel.classList.toggle('open', open); card.classList.toggle('sp-open', open); title.setAttribute('aria-expanded', open);
    if (open) setTimeout(() => panel.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'nearest' }), 200);
  };
  h.onclick = toggle; title.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle() } };
}
function subDrawers() {
  $$('#projects .sp-drawer, #projects .sp-badge').forEach(e => e.remove());
  $$('#projects .proj').forEach(a => { a.classList.remove('sp-on', 'sp-open'); const h = $('h3', a); const t = $('.sp-t', h); if (t) t.replaceWith(...t.childNodes); h.onclick = null });
  if (!SUBW.matches) return;
  $$('#projects .proj[data-subs]').forEach(addDrawer);
  subLabels();
}
SUBW.addEventListener('change', subDrawers);
subDrawers();
/* Filter bars: a fading edge and an arrow while more buttons sit off-screen; the chosen button scrolls into view */
$$('.seg').forEach(filterBar => {
  const w = document.createElement('div'); w.className = 'segw'; filterBar.before(w); w.append(filterBar);
  const hint = document.createElement('button'); hint.type = 'button'; hint.className = 'seg-hint'; hint.tabIndex = -1; hint.setAttribute('aria-hidden', 'true');
  w.append(hint);
  const upd = () => { w.classList.toggle('more', filterBar.scrollLeft + filterBar.clientWidth < filterBar.scrollWidth - 4); w.classList.toggle('back', filterBar.scrollLeft > 4) };
  filterBar.addEventListener('scroll', upd, { passive: true }); addEventListener('resize', upd); upd();
  hint.addEventListener('click', () => filterBar.scrollBy({ left: filterBar.clientWidth * .7, behavior: 'smooth' }));
  $$('button', filterBar).forEach(b => b.addEventListener('click', () => {
    if (filterBar.scrollWidth > filterBar.clientWidth) filterBar.scrollTo({ left: b.offsetLeft - (filterBar.clientWidth - b.offsetWidth) / 2, behavior: 'smooth' });
  }));
});
let rsz; addEventListener('resize', () => { clearTimeout(rsz); rsz = setTimeout(() => { sizeDeck(); fitTickets(); deckMark(); fitMotto(); fitName() }, 150) });

startLifeCard();
startProjectArt();

/* ---------- rotating roles ---------- */
let rotTimer;
function restartRotator() {
  clearTimeout(rotTimer);
  const el = $('#rot'), words = ROLES[lang], pre = $('.rotator [data-i18n="hero.pre"]');
  const subject = word => { const short = elided(word); pre.textContent = short ? 'J’' : lang === 'fr' ? FR['hero.pre'] : EN['hero.pre']; pre.nextSibling.textContent = short ? '' : ' ' };
  subject(words[0]);
  if (reduced) { el.textContent = words[0]; return }
  let w = 0, c = words[0].length - 1, del = false;  // first tick completes the word, then holds it
  (function tick() {
    const word = words[w];
    subject(word);
    c += del ? -1 : 1; el.textContent = word.slice(0, c);
    let t = del ? 28 : 55;
    if (!del && c === word.length) { del = true; t = 1800 }
    else if (del && c === 0) { del = false; w = (w + 1) % words.length; t = 300 }
    rotTimer = setTimeout(tick, t);
  })();
}

/* ---------- nav: solid on scroll, hide on scroll down, active link, burger ---------- */
const nav = $('#nav'), links = $('#links'), burger = $('#burger'), bar = $('.progress');
let lastY = 0;
addEventListener('scroll', () => {
  const y = scrollY;
  nav.classList.toggle('solid', y > 30);
  nav.classList.toggle('hide', y > lastY && y > 500 && !links.classList.contains('open'));
  lastY = y;
  bar.style.transform = `scaleX(${y / (document.documentElement.scrollHeight - innerHeight)})`;
}, { passive: true });
burger.addEventListener('click', () => { const o = links.classList.toggle('open'); burger.setAttribute('aria-expanded', o) });
links.addEventListener('click', e => { if (e.target.closest('a')) { links.classList.remove('open'); burger.setAttribute('aria-expanded', false) } });
const secObs = new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) $$('.links a').forEach(a => a.classList.toggle('active', a.getAttribute('href') === '#' + e.target.id));
}), { rootMargin: '-45% 0px -50% 0px' });
$$('main section[id]').forEach(s => secObs.observe(s));

/* ---------- reveal + counters ---------- */
const revObs = new IntersectionObserver(es => es.forEach(e => {
  if (!e.isIntersecting) return;
  const el = e.target; el.classList.add('in'); revObs.unobserve(el);
  el.querySelectorAll('.count').forEach(countUp);
}), { threshold: .15 });
$$('.reveal').forEach((el, i) => { el.style.transitionDelay = (i % 4) * 70 + 'ms'; revObs.observe(el) });
const fmt = n => n.toLocaleString('fr-FR');  // "1 000" in both languages
function countUp(el) {
  const to = +el.dataset.to, suf = el.dataset.suffix || '', t0 = performance.now(), d = 1600;
  (function f(t) {
    const p = Math.min((t - t0) / d, 1);
    el.textContent = fmt(Math.round(to * (1 - Math.pow(1 - p, 4)))) + (p === 1 ? suf : '');
    if (p < 1) requestAnimationFrame(f); else el.classList.add('done');
  })(t0);
}

/* ---------- pointer effects (fine pointers only) ---------- */
if (matchMedia('(hover:hover) and (pointer:fine)').matches && !reduced) {
  const glow = $('.glow');
  addEventListener('pointermove', e => { glow.style.left = e.clientX + 'px'; glow.style.top = e.clientY + 'px' }, { passive: true });
  $$('.spot').forEach(c => c.addEventListener('pointermove', e => {
    const r = c.getBoundingClientRect(); c.style.setProperty('--mx', e.clientX - r.left + 'px'); c.style.setProperty('--my', e.clientY - r.top + 'px');
  }));
  $$('.magnetic').forEach(b => {
    b.addEventListener('pointermove', e => { const r = b.getBoundingClientRect(); b.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * .25}px,${(e.clientY - r.top - r.height / 2) * .35}px)` });
    b.addEventListener('pointerleave', () => b.style.transform = '');
  });
  $$('.tilt').forEach(c => {
    c.addEventListener('pointermove', e => { const r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5; c.style.transform = `perspective(1200px) rotateY(${x * 4}deg) rotateX(${-y * 4}deg)` });
    c.addEventListener('pointerleave', () => c.style.transform = '');
  });
}

/* ---------- Show more / Show less: programmes (first 3 of the filtered rows) and publications (first row) ---------- */
const MORE = [[$('#progs'), $('#moreProgs')], [$('#pubs'), $('#morePubs')]];
function setMoreLabel() { MORE.forEach(([g, b]) => { $('.more-label', b).textContent = UI[lang][g.classList.contains('open') ? 'less' : 'more'] }) }
MORE.forEach(([g, b]) => b.addEventListener('click', () => {
  const open = g.classList.toggle('open'); b.setAttribute('aria-expanded', open); setMoreLabel();
  if (open) $$('.reveal', g).forEach(c => c.classList.add('in'));
  if (!open) g.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' });
}));

/* ---------- contact modal (Hire me, Contact) ---------- */
const dlg = $('#contactDlg');
$$('[data-contact]').forEach(b => b.addEventListener('click', e => {
  e.preventDefault(); links.classList.remove('open'); burger.setAttribute('aria-expanded', false); dlg.showModal();
}));
if (location.hash === '#contact') dlg.showModal();

/* ---------- open a shared training link ---------- */
// close is queued: when route() reopens the dialog it arrives afterwards, and must leave the new address alone
progDlg.addEventListener('close', () => { if (!progDlg.open && location.hash.startsWith('#training/') && progDlg.dataset.k[0] === 'c') setHash(hashBefore) });
function route() {
  const [root, part, s] = location.hash.slice(1).split('/'), g = groupFromSlug(part || '');
  if (root !== 'training' || !Object.hasOwn(PROGS, g)) return;
  setGroup(g);
  $('#training').scrollIntoView({ behavior: 'instant' });
  const c = PROGS[g].find(c => slug(c) === (s || '').toLowerCase());
  if (c) { setHash('#training/' + groupSlug(g)); if (progDlg.open) progDlg.close(); openProg(c.n, null) }
}
addEventListener('hashchange', route);
addEventListener('load', () => { route(); addEventListener('scroll', syncHash, { passive: true }) });

/* the address names the section on screen, so a training link does not stay there once you have left it */
let hashTimer;
function syncHash() {
  clearTimeout(hashTimer);
  hashTimer = setTimeout(() => {
    if ($('dialog[open]')) return;
    const s = $$('main section[id]').filter(s => s.getBoundingClientRect().top < innerHeight * .45).pop();
    const h = !s ? '' : s.id === 'training' ? '#training/' + groupSlug(pgroup) : '#' + s.id;
    if (h !== location.hash) setHash(h);
  }, 150);
}

/* ---------- copy email ---------- */
const toast = $('#toast');
$('#copy').addEventListener('click', async () => {
  try { await navigator.clipboard.writeText('mohamedaziz.benhaha@gmail.com') } catch { location.href = 'mailto:mohamedaziz.benhaha@gmail.com'; return }
  toast.textContent = UI[lang].copied; toast.classList.add('show'); setTimeout(() => toast.classList.remove('show'), 1800);
});
$('#year').textContent = new Date().getFullYear();

drawMotifs();
startHeroNet();

applyLang();
fitName();
document.fonts?.ready.then(() => { sizeDeck(); fitTickets(); deckMark(); fitMotto(); fitName() });
