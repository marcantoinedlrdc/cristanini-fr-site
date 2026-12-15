{
  const m = document.querySelector('.menu'), n = document.getElementById('nav');
  if (m && n) m.addEventListener('click', () => {
    const o = n.classList.toggle('open');
    m.setAttribute('aria-expanded', o);
  });
  for (const b of document.querySelectorAll('.vid button[data-yt]')) {
    b.addEventListener('click', () => {
      const f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(b.dataset.yt) + '?autoplay=1&rel=0';
      f.title = b.getAttribute('aria-label') || 'Vidéo';
      f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
      f.allowFullscreen = true;
      b.parentNode.appendChild(f);
      b.remove();
    });
  }
}
{
  // Boucles vidéo muettes : pause hors écran, et arrêt si l'utilisateur limite les animations.
  const vids = document.querySelectorAll('video[autoplay]');
  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  for (const v of vids) {
    if (still) { v.removeAttribute('autoplay'); v.pause(); continue; }
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(es => { for (const e of es) e.isIntersecting ? v.play().catch(() => {}) : v.pause(); }).observe(v);
    }
  }
}
