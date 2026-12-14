const header = document.querySelector('.site-header');
const videoShells = [...document.querySelectorAll('.video-shell')];
const canAnimate = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const setHeader = () => header?.classList.toggle('scrolled', window.scrollY > 20);
setHeader();
window.addEventListener('scroll', setHeader, { passive: true });

const players = new Map();
let youtubeReady = Boolean(window.YT?.Player);
function markVideoError(shell) {
  shell.classList.add('has-error');
  shell.classList.remove('has-started', 'is-playing');
  const control = shell.querySelector('.video-control');
  if (control) { control.textContent = 'Voir sur YouTube'; control.setAttribute('aria-label', 'Ouvrir la démonstration sur YouTube'); }
}
function updateControl(shell, playing) {
  const control = shell.querySelector('.video-control');
  if (!control) return;
  control.textContent = playing ? 'Pause' : 'Lire la vidéo';
  control.setAttribute('aria-label', playing ? 'Mettre la vidéo en pause' : 'Lire la vidéo');
}
function createPlayer(shell) {
  if (players.has(shell)) return players.get(shell);
  if (!youtubeReady || !window.YT?.Player) return null;
  const frame = shell.querySelector('.video-player');
  const target = document.createElement('div');
  frame.appendChild(target);
  const id = shell.dataset.videoId;
  const state = { player: null, ready: false, desiredPlay: shell.dataset.wantsPlayback === 'true' };
  players.set(shell, state);
  state.player = new YT.Player(target, {
    videoId: id,
    playerVars: { autoplay: 0, controls: 0, disablekb: 1, fs: 0, loop: 1, playlist: id, playsinline: 1, rel: 0 },
    events: {
      onReady(event) {
        clearTimeout(state.timeout);
        state.ready = true;
        event.target.mute();
        if (state.desiredPlay) event.target.playVideo();
      },
      onStateChange(event) {
        const playing = event.data === YT.PlayerState.PLAYING;
        shell.classList.toggle('is-playing', playing);
        if (playing) { shell.classList.add('has-started'); shell.classList.remove('has-error'); }
        updateControl(shell, playing);
      },
      onError() { markVideoError(shell); }
    }
  });
  state.timeout = setTimeout(() => { if (!state.ready) markVideoError(shell); }, 12000);
  return state;
}
function requestPlay(shell, userInitiated = false) {
  if (userInitiated) shell.dataset.userPaused = 'false';
  shell.dataset.wantsPlayback = 'true';
  if (shell.classList.contains('has-error')) {
    if (userInitiated) shell.querySelector('.video-fallback')?.click();
    return;
  }
  if (!youtubeReady) { if (userInitiated) loadYouTubeAPI(); return; }
  const state = players.get(shell) || createPlayer(shell);
  if (!state) return;
  state.desiredPlay = true;
  if (state.ready) { state.player.mute(); state.player.playVideo(); }
}
function requestPause(shell, userInitiated = false) {
  if (userInitiated) shell.dataset.userPaused = 'true';
  shell.dataset.wantsPlayback = 'false';
  const state = players.get(shell);
  if (!state) return;
  state.desiredPlay = false;
  if (state.ready) state.player.pauseVideo();
}
window.onYouTubeIframeAPIReady = () => {
  youtubeReady = true;
  videoShells.forEach((shell) => {
    if (shell.dataset.wantsPlayback === 'true') createPlayer(shell);
  });
};
videoShells.forEach((shell) => {
  shell.querySelector('.video-control')?.addEventListener('click', () => {
    if (shell.classList.contains('is-playing')) requestPause(shell, true);
    else requestPlay(shell, true);
  });
});
if ('IntersectionObserver' in window) {
  const videoObserver = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      const shell = entry.target;
      if (!entry.isIntersecting) { requestPause(shell); return; }
      if (canAnimate && shell.dataset.userPaused !== 'true') requestPlay(shell);
    });
  }, { threshold: 0.55 });
  videoShells.forEach((shell) => videoObserver.observe(shell));
}
document.addEventListener('visibilitychange', () => {
  videoShells.forEach((shell) => {
    if (document.hidden) requestPause(shell);
    else if (canAnimate && shell.dataset.userPaused !== 'true') {
      const rect = shell.getBoundingClientRect();
      const visibleHeight = Math.max(0, Math.min(rect.bottom, window.innerHeight) - Math.max(rect.top, 0));
      if (visibleHeight / rect.height >= 0.55) requestPlay(shell);
    }
  });
});
// Defer the external video API until the page is loaded; a manual click loads it immediately.
let youtubeApiRequested = false;
function loadYouTubeAPI() {
  if (!videoShells.length || youtubeReady || youtubeApiRequested) return;
  youtubeApiRequested = true;
  const apiScript = document.createElement('script');
  apiScript.src = 'https://www.youtube.com/iframe_api';
  apiScript.async = true;
  apiScript.onerror = () => videoShells.forEach(markVideoError);
  document.head.appendChild(apiScript);
  setTimeout(() => { if (!youtubeReady) videoShells.forEach(markVideoError); }, 12000);
}
function scheduleVideoAPI() {
  // Give the first screen time to paint before downloading the heavy video player.
  // A visitor who presses Play bypasses this delay in requestPlay().
  setTimeout(() => {
    if ('requestIdleCallback' in window) window.requestIdleCallback(loadYouTubeAPI, { timeout: 1500 });
    else loadYouTubeAPI();
  }, 3000);
}
if (document.readyState === 'complete') scheduleVideoAPI();
else window.addEventListener('load', scheduleVideoAPI, { once: true });
