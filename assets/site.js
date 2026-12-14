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
