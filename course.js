/* Course programme: one source for the window on the main page (main.js) and for each course's own page
   (scripts/site/course_pages.py runs this file with node). Needs PROGS, PUI, lang and pick. */
const hrsHTML = c => `<b class="hrs">${c.h}<small>h</small></b>`;
const groupSlug = g => ({ infra: 'infrastructure', cloud: 'devops-cloud', data: lang === 'fr' ? 'IA-data' : 'AI-data', sec: lang === 'fr' ? 'securite' : 'security' })[g] || g;  // the tab as written in the link
const groupOf = c => Object.keys(PROGS).find(g => PROGS[g].includes(c));
const slug = c => c.file.en.replace(/-\d+h$/, '').toLowerCase();
/* the course's own page: /training/<field>/<course>/ or /fr/formations/<domaine>/<cours>/ */
const coursePath = c => `${lang === 'fr' ? '/fr/formations' : '/training'}/${groupSlug(groupOf(c)).toLowerCase()}/${c.file[lang].replace(/-\d+h(-FR)?$/, '').toLowerCase()}/`;
const mailTo = (s, b, t) => `mailto:mohamedaziz.benhaha@gmail.com?subject=${encodeURIComponent(s + t)}&body=${encodeURIComponent(b(t))}`;
const actionLink = (kind, href, icon, label) => `<a class="btn ${kind}" href="${href}" target="_blank" rel="noopener"><svg><use href="#i-${icon}"/></svg><span>${label}</span></a>`;
/* Preview (PDF), Book, Customise; without a pdf (career track) Book is the main button */
const pmActions = (u, t, pdf) => `<div class="pm-actions">${pdf ? actionLink('btn-gold', pdf, 'ext', u.pdf) : ''}`
  + actionLink(pdf ? 'btn-ghost' : 'btn-gold', mailTo(u.bsubj, u.bbody, t), 'mail', u.book)
  + `${actionLink('btn-ghost', mailTo(u.subj, u.body, t), 'arrow', u.cust)}</div>`;
const progFacts = (c, u) => [[u.aud, pick(c.aud)], [u.pre, pick(c.pre)], ...(c.cert ? [[u.cert, pick(c.cert).join('<br>')]] : [])]
  .map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
/* phases as [name, focus, hours, optional], then the buffer */
const progPhases = (c, u) => c.ph.map(([name, focus, h, opt]) => `<li><b>${pick(name)}${opt ? ` <em>(${u.opt})</em>` : ''}</b><span>${pick(focus)}</span><i>${h} h</i></li>`).join('')
  + (c.buf ? `<li class="buf"><b>${u.buf}</b><span>${u.bufF}</span><i>${c.buf} h</i></li>` : '');
/* page: the course's own page, with { overview, outcome, rows } from its programme file (h1, its PDF alongside, facts further down);
   otherwise the window, whose small icon opens that page */
const howHTML = u => `<p class="pm-how">${u.how.map(x => x.icon ? `<span title="${x.label}"><svg aria-hidden="true"><use href="#i-${x.icon}"/></svg>${x.t}</span>` : `<span>${x}</span>`).join(' ')}</p>`;
function courseHTML(c, page) {
  const u = PUI[lang], t = pick(c.title), h = page ? 'h1' : 'h2', sub = page ? 'h2' : 'h3';
  const kicker = u.kicker + (c.opt ? ` · +${c.opt} h ${u.opt}` : '');
  const top = page ? kicker : `<a href="${coursePath(c)}" target="_blank" rel="noopener" title="${u.page}">${kicker}<svg aria-hidden="true"><use href="#i-ext"/></svg></a>`;
  const pdf = `/res/programmes/pdf/${c.file[lang]}.pdf`, plan = `<${sub} class="pm-sub">${u.struct}</${sub}>
    <ol class="pm-phases">${progPhases(c, u)}</ol>`;
  const html = `<header class="pm-head">${hrsHTML(c)}<div><p class="pm-kicker">${top}</p><${h} id="pTitle">${t}</${h}></div></header>
    <p class="pm-lede">${pick(c.sub)}</p>
    ${howHTML(u)}
    ${page ? `<p class="co-out">${page.outcome}</p>` : `<dl class="pm-facts">${progFacts(c, u)}</dl>`}
    ${plan}${pmActions(u, t, page ? '' : pdf)}`;
  return page ? `<div class="co-two"><div>${html}${actionLink('btn-ghost co-pdf', pdf, 'ext', u.pdf)}</div>
    <div class="co-view"><iframe src="${pdf}#toolbar=0&amp;navpanes=0&amp;view=FitH" title="${t} (PDF)" loading="lazy"></iframe></div></div>
    <div class="co-two co-about"><section><h2 class="pm-sub">${u.about}</h2><p>${u.one(t, c.h)} ${page.overview}</p><dl class="co-spec">${progFacts(c, u)}</dl></section>
    <section><h2 class="pm-sub">${u.build}</h2><ol class="pm-phases">${page.rows.map(([name, shows]) => `<li><b>${name}</b><span>${shows}</span></li>`).join('')}</ol></section></div>` : html;
}
/* Audience, prerequisites, certification side by side: the widths that give the lowest boxes, then the most even ones */
function fitFacts(root) {
  const dl = root.querySelector('.pm-facts');
  if (!dl) return;
  dl.style.gridTemplateColumns = '';
  const cells = [...dl.children], n = cells.length, min = 150, W = Math.floor(dl.clientWidth) - 12 * (n - 1);
  if (W < n * 170) return;  // phones: stacked
  const probe = cells.map(cell => {
    const dd = cell.querySelector('dd'), copy = dd.cloneNode(true), memo = {}, s = getComputedStyle(cell);
    const line = parseFloat(getComputedStyle(dd).lineHeight), pad = parseFloat(s.paddingLeft) + parseFloat(s.paddingRight) + 2;
    copy.style.cssText = 'position:absolute;visibility:hidden;margin:0;font-weight:600';
    dl.parentElement.append(copy);
    const lines = w => {
      if (!(w in memo)) { copy.style.width = w - pad + 'px'; memo[w] = Math.round(copy.getBoundingClientRect().height / line) }
      return memo[w];
    };
    return { copy, lines };
  });
  let best;
  const less = (a, b) => { const i = a.findIndex((x, k) => x !== b[k]); return i >= 0 && a[i] < b[i] };
  const test = ws => {
    const L = ws.map((w, i) => probe[i].lines(w)), top = Math.max(...L);
    const score = [top, L.reduce((a, l) => a + top - l, 0), ws.reduce((a, w) => a + (w - W / n) ** 2, 0)];
    if (!best || less(score, best.score)) best = { score, ws };
  };
  (function split(ws, left) {
    const rest = n - ws.length - 1;
    if (!rest) return test([...ws, left]);
    for (let w = min; w <= left - rest * min; w += 10) split([...ws, w], left - w);
  })([], W);
  probe.forEach(x => x.copy.remove());
  dl.style.gridTemplateColumns = best.ws.map(w => `minmax(0,${w}fr)`).join(' ');
}
