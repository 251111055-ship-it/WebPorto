gsap.registerPlugin(ScrollTrigger);
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

if (!calm) {
  // Scroll halus Lenis, disinkronkan dengan ScrollTrigger
  const lenis = new Lenis({ lerp: 0.08, smoothWheel: true });
  lenis.on('scroll', ScrollTrigger.update);
  gsap.ticker.add(t => lenis.raf(t * 1000));
  gsap.ticker.lagSmoothing(0);
  document.querySelectorAll('a[href^="#"]').forEach(a =>
    a.addEventListener('click', e => {
      e.preventDefault();
      lenis.scrollTo(a.getAttribute('href'), { offset: -20 });
    }));
}

// Pecah teks judul menjadi kata per kata
function splitWords(el) {
  const words = el.textContent.trim().split(/\s+/);
  el.textContent = '';
  return words.map((w, i) => {
    const wrap = document.createElement('span');
    const inner = document.createElement('span');
    wrap.className = 'w'; inner.className = 'wi'; inner.textContent = w;
    wrap.appendChild(inner);
    el.appendChild(wrap);
    if (i < words.length - 1) el.appendChild(document.createTextNode(' '));
    return inner;
  });
}

if (!calm) {
  // Judul utama: kata muncul satu per satu saat halaman dibuka
  const hero = document.querySelector('[data-hero]');
  const tl = gsap.timeline({ defaults: { ease: 'power4.out' } });
  gsap.from('.hero-photo img', { clipPath: 'inset(0 0 100% 0)', duration: 1.3, ease: 'power4.out', delay: 0.2 });
  tl.from(splitWords(hero), { yPercent: 115, duration: 1.1, stagger: 0.15 })
    .from('.hero .reveal', { y: 30, opacity: 0, duration: 0.9, stagger: 0.12 }, '-=0.6');

  // Judul section: kata muncul bergantian mengikuti gerakan scroll
  document.querySelectorAll('[data-split]').forEach(el => {
    const words = splitWords(el);
    gsap.fromTo(words, { yPercent: 110, opacity: 0 },
      { yPercent: 0, opacity: 1, ease: 'none', stagger: 0.2,
        scrollTrigger: { trigger: el, start: 'top 88%', end: 'top 40%', scrub: 0.6 } });
  });

  // Animasi masuk kartu, chip, dan baris riwayat
  gsap.set('section .reveal, footer .reveal', { y: 40, opacity: 0 });
  ScrollTrigger.batch('section .reveal, footer .reveal', {
    start: 'top 90%', once: true,
    onEnter: els => gsap.to(els, { y: 0, opacity: 1, duration: 0.9, stagger: 0.12, ease: 'power3.out' })
  });
}

// Progress scroll, hitung angka, dan efek miring pada foto
gsap.to('.progress', { scaleX: 1, ease: 'none',
  scrollTrigger: { start: 0, end: 'max', scrub: true } });
if (!calm) {
  document.querySelectorAll('[data-count]').forEach(el => {
    const o = { v: 0 }, n = +el.dataset.count;
    gsap.to(o, { v: n, duration: 1.4, ease: 'power2.out',
      scrollTrigger: { trigger: el, start: 'top 95%', once: true },
      onUpdate: () => { el.textContent = Math.round(o.v); } });
  });
  const hero = document.querySelector('.hero');
  if (matchMedia('(pointer:fine)').matches) {
    hero.addEventListener('pointermove', e => {
      const r = hero.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
      gsap.to('.hero-photo', { rotationY: x * 8, rotationX: -y * 8, transformPerspective: 900, duration: 0.6, ease: 'power2.out' });
    });
    hero.addEventListener('pointerleave', () =>
      gsap.to('.hero-photo', { rotationY: 0, rotationX: 0, duration: 0.8, ease: 'power3.out' }));
  }
}
