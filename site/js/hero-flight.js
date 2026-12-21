(() => {
  const video = document.getElementById('hero-flight');
  if (!video?.canPlayType('video/mp4') || navigator.connection?.saveData) return;

  const hero = video.closest('.rd-hero');
  const stage = hero.querySelector('.rd-stage');
  const sky = hero.querySelector('.rd-sky');
  const actions = sky.querySelector('.rd-hero-actions');
  const control = hero.querySelector('.rd-playback');
  const label = control.querySelector('span');
  // The actual badges stay below the hero so replay never moves the rest of the page.
  const features = hero.querySelector('.rd-features').cloneNode(true);
  features.inert = true;
  stage.insertBefore(features, control);
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = n => Math.max(0, Math.min(n, 1));
  let visible = false;
  let wanted = true;
  let failed = false;
  let tick = 0;

  // Drag horizontally without consuming vertical page gestures.
  const seals = hero.querySelectorAll('.rd-seal');
  seals.forEach(button => {
    const disc = button.firstElementChild;
    let origin = 0;
    let angle = 0;
    function turn(from, to) {
      disc.getAnimations().forEach(animation => animation.cancel());
      disc.style.transform = '';
      disc.animate([{ transform: `rotateY(${from}deg)` }, { transform: `rotateY(${to}deg)` }],
        { duration: 680, easing: 'cubic-bezier(.18,.64,.28,1)' });
    }
    button.addEventListener('pointerdown', event => {
      if (!event.isPrimary || event.button !== 0 || button.disabled) return;
      button.setPointerCapture(event.pointerId);
      origin = event.clientX;
      angle = 0;
      disc.getAnimations().forEach(animation => animation.cancel());
    });
    button.addEventListener('pointermove', event => {
      if (!button.hasPointerCapture(event.pointerId)) return;
      angle = (event.clientX - origin) * 240 / button.offsetWidth;
      disc.style.transform = `rotateY(${angle}deg)`;
    });
    button.addEventListener('lostpointercapture', () => {
      if (Math.abs(angle) > 6) turn(angle, Math.round(angle / 180) * 180);
      else disc.style.transform = '';
    });
    button.addEventListener('click', event => {
      if (event.detail === 0 || Math.abs(angle) <= 6) turn(0, 360);
    });
  });

  // The last scene is an overlay. At 12s return to the opening still and links.
  const sceneSeconds = 3;
  function render() {
    const time = video.ended ? 0 : video.currentTime;
    const scene = Math.min(4, 1 + Math.floor(time / sceneSeconds));
    const badges = scene === 4;
    if (sky.dataset.scene !== String(scene)) {
      sky.dataset.scene = scene;
      features.classList.toggle('is-open', badges);
      features.inert = !badges;
      actions.inert = badges;
    }
    stage.style.setProperty('--reveal', clamp((time - 3 * sceneSeconds) / 0.3));
    control.style.setProperty('--progress', clamp(video.currentTime / (4 * sceneSeconds)));
  }

  function updateControl() {
    control.hidden = failed || reduced.matches || video.ended;
    control.classList.toggle('is-playing', !video.paused);
    label.textContent = video.paused ? '動画を再生' : '一時停止';
  }

  function animate() {
    render();
    if (!video.paused) tick = requestAnimationFrame(animate);
  }

  function sync() {
    if (failed || reduced.matches || !visible || document.hidden || !wanted || video.ended) {
      video.pause();
      return;
    }
    video.play().catch(error => {
      if (error.name === 'AbortError') return;
      // If autoplay is blocked, leave the poster and a working play button.
      wanted = false;
      updateControl();
    });
  }

  function configure() {
    const enabled = !failed && !reduced.matches;
    hero.classList.toggle('is-interactive', enabled);
    updateControl();
    seals.forEach(button => { button.disabled = reduced.matches; });
    video.parentElement.classList.toggle('has-frame', enabled && !video.ended && video.readyState >= 2);
    if (enabled) {
      render();
    } else {
      actions.inert = false;
      features.inert = true;
      delete sky.dataset.scene;
      features.classList.remove('is-open');
      stage.style.removeProperty('--reveal');
    }
    sync();
  }

  function fallback() {
    failed = true;
    configure();
  }

  video.muted = true;
  // Play at the original 24 fps.
  video.defaultPlaybackRate = video.playbackRate = 1;
  video.addEventListener('error', fallback);
  video.lastElementChild.addEventListener('error', fallback);
  video.addEventListener('playing', () => {
    video.parentElement.classList.add('has-frame');
    updateControl();
    cancelAnimationFrame(tick);
    animate();
  });
  video.addEventListener('pause', () => {
    cancelAnimationFrame(tick);
    if (!control.hidden) render();
    updateControl();
  });
  video.addEventListener('ended', () => {
    cancelAnimationFrame(tick);
    video.parentElement.classList.remove('has-frame');
    if (!failed && !reduced.matches) render();
    updateControl();
  });
  control.addEventListener('click', () => {
    wanted = video.paused;
    sync();
  });
  reduced.addEventListener('change', configure);
  document.addEventListener('visibilitychange', sync);
  configure();
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    hero.classList.toggle('in-view', visible);
    sync();
  }).observe(stage);
})();
