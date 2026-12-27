/* Shared by the main page and every course page: helpers, section addresses, top bar, dialogs, contact, footer year. */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const store = { get: k => { try { return localStorage.getItem(k) } catch { return null } }, set: (k, v) => { try { localStorage.setItem(k, v) } catch {} } };

/* each section has its own address (/projects, /fr/projets): _redirects serves this same page there. GitHub Pages cannot, so # stays */
const CLEAN = !location.hostname.endsWith('.github.io');
const SECTIONS = { about: ['about', 'a-propos'], experience: ['experience', 'experience'], projects: ['projects', 'projets'], certs: ['certifications', 'certifications'],
  training: ['training', 'formations'], publications: ['publications', 'publications'], contact: ['contact', 'contact'] };
const home = () => lang === 'fr' ? '/fr/' : '/';

/* ---------- dialogs: close button, backdrop click ---------- */
$$('.modal').forEach(d => {
  $$('[data-close]', d).forEach(b => b.addEventListener('click', () => d.close()));
  d.addEventListener('click', e => { if (e.target === d) d.close() });
});

/* ---------- nav: solid on scroll, hide on scroll down, active link, burger ---------- */
const nav = $('#nav'), links = $('#links'), burger = $('#burger'), bar = $('.progress');
let lastY = 0;
addEventListener('scroll', () => {
  const y = scrollY;
  nav.classList.toggle('solid', y > 30);
  nav.classList.toggle('hide', y > lastY && y > 500 && !links.classList.contains('open'));
  lastY = y;
  if (bar) bar.style.transform = `scaleX(${y / (document.documentElement.scrollHeight - innerHeight)})`;
}, { passive: true });
burger.addEventListener('click', () => { const o = links.classList.toggle('open'); burger.setAttribute('aria-expanded', o) });
links.addEventListener('click', e => { if (e.target.closest('a')) { links.classList.remove('open'); burger.setAttribute('aria-expanded', false) } });

/* ---------- buttons that lean towards the pointer ---------- */
if (matchMedia('(hover:hover) and (pointer:fine)').matches && !reduced) {
  $$('.magnetic').forEach(b => {
    b.addEventListener('pointermove', e => { const r = b.getBoundingClientRect(); b.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * .25}px,${(e.clientY - r.top - r.height / 2) * .35}px)` });
    b.addEventListener('pointerleave', () => b.style.transform = '');
  });
}

/* ---------- contact modal (Hire me, Contact) ---------- */
const dlg = $('#contactDlg');
$$('[data-contact]').forEach(b => b.addEventListener('click', e => {
  e.preventDefault(); links.classList.remove('open'); burger.setAttribute('aria-expanded', false); dlg.showModal();
}));

/* ---------- motto: both lines start and end at the same edges ---------- */
function fitMotto() {
  const q = $('.motto blockquote'), W = q.clientWidth;
  $$('.motto .ml').forEach(l => {
    l.style.fontSize = '100px';
    for (let k = 0; k < 3; k++) l.style.fontSize = Math.min(parseFloat(l.style.fontSize) * W / l.getBoundingClientRect().width, 140) + 'px';
  });
}

/* ---------- copy email ---------- */
const toast = $('#toast');
$('#copy').addEventListener('click', async () => {
  try { await navigator.clipboard.writeText('mohamedaziz.benhaha@gmail.com') } catch { location.href = 'mailto:mohamedaziz.benhaha@gmail.com'; return }
  toast.textContent = document.documentElement.lang === 'fr' ? 'E-mail copié' : 'Email copied'; toast.classList.add('show'); setTimeout(() => toast.classList.remove('show'), 1800);
});
$('#year').textContent = new Date().getFullYear();
