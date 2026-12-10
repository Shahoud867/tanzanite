// ============================================================================
// TANZANITE STUDIO — Scroll Storytelling Scenes
// 1. Choreographed Hero Entrance Sequence
// 2. Pinned Obsidian Transformation Aperture (Scroll-Scrubbed 3-Beat Narrative)
// 3. Scroll-Driven Horizontal Director's Reel (Desktop Pin / Mobile Swipe)
// 4. Sticky Method Active Stepper + Scroll-Scrubbed SVG Production Workflow
// 5. Global Editorial Reveals & Hairline Draws
// ============================================================================

import { getGsap, getScrollTrigger, isReducedMotion } from './motion.js';

const STORY_READOUTS = [
  'STAGE 01 · ORIGINAL COUNTER SNAPSHOT',
  'STAGE 02 · REAL PRODUCT & LABEL LOCKED',
  'STAGE 03 · BROADCAST STUDIO FINISH · 48H'
];

export function initScenes() {
  const gsap = getGsap();
  const ScrollTrigger = getScrollTrigger();
  if (!gsap || !ScrollTrigger) return;

  if (isReducedMotion()) {
    revealAllImmediately();
    return;
  }

  initHeroSequence(gsap);
  initStoryTransformation(gsap, ScrollTrigger);
  initHorizontalReel(gsap, ScrollTrigger);
  initMethodAndWorkflow(gsap, ScrollTrigger);
  initEditorialReveals(gsap, ScrollTrigger);
}

function revealAllImmediately() {
  document.querySelectorAll('.mask-line__in, .hero-reveal, .hero-float, .reveal-up').forEach((el) => {
    el.style.opacity = '1';
    el.style.transform = 'none';
  });
  document.querySelectorAll('.story-step').forEach((s) => s.classList.add('is-active'));
  const wipe = document.getElementById('storyWipe');
  const seam = document.getElementById('storySeam');
  if (wipe) wipe.style.clipPath = 'inset(0 50% 0 0)';
  if (seam) seam.style.left = '50%';
}

// ── Scene 01: Art-Directed Hero Entrance Timeline ────────────────────────────
function initHeroSequence(gsap) {
  const tl = gsap.timeline({ defaults: { ease: 'power4.out' } });

  tl.fromTo(
    '.hero-bg__grid',
    { opacity: 0 },
    { opacity: 1, duration: 0.9 },
    0
  )
    .fromTo(
      '.mask-line__in',
      { yPercent: 112, opacity: 0 },
      { yPercent: 0, opacity: 1, duration: 0.95, stagger: 0.11 },
      0.08
    )
    .fromTo(
      '.hero-monolith',
      { y: 42, scale: 0.94, opacity: 0 },
      { y: 0, scale: 1, opacity: 1, duration: 0.95, ease: 'power3.out' },
      0.16
    )
    .fromTo(
      '.depth-card--left',
      { x: -34, y: 28, opacity: 0, rotate: -6 },
      { x: 0, y: 0, opacity: 1, rotate: -3.5, duration: 0.9, ease: 'power3.out' },
      0.28
    )
    .fromTo(
      '.depth-card--right',
      { x: 34, y: -24, opacity: 0, rotate: 6 },
      { x: 0, y: 0, opacity: 1, rotate: 3.5, duration: 0.9, ease: 'power3.out' },
      0.34
    )
    .fromTo(
      '.hero-spec-badge',
      { y: 16, opacity: 0 },
      { y: 0, opacity: 1, duration: 0.7, ease: 'power3.out' },
      0.44
    )
    .fromTo(
      '.hero-reveal',
      { y: 18, opacity: 0 },
      { y: 0, opacity: 1, duration: 0.75, stagger: 0.08, ease: 'power3.out' },
      0.24
    );
}

// ── Scene 02: Pinned Obsidian Cinema Transformation ──────────────────────────
function initStoryTransformation(gsap, ScrollTrigger) {
  const pinWrap = document.getElementById('storyPin');
  const wipe = document.getElementById('storyWipe');
  const seam = document.getElementById('storySeam');
  const imgAfter = document.getElementById('storyImgAfter');
  const progBar = document.getElementById('storyProgBar');
  const ambient = document.getElementById('storyAmbient');
  const ghostTop = document.getElementById('storyGhostTop');
  const ghostBot = document.getElementById('storyGhostBot');
  const readoutTxt = document.getElementById('storyReadoutTxt');
  const steps = Array.from(document.querySelectorAll('.story-step'));
  const dots = Array.from(document.querySelectorAll('.story-dot'));

  if (!pinWrap || !wipe || !seam) return;

  const setActiveBeat = (idx) => {
    steps.forEach((s, i) => s.classList.toggle('is-active', i === idx));
    dots.forEach((d, i) => d.classList.toggle('is-active', i === idx));
    if (readoutTxt && STORY_READOUTS[idx]) {
      readoutTxt.textContent = STORY_READOUTS[idx];
    }
  };

  const mm = gsap.matchMedia();

  // Desktop: Full pinned scroll-scrubbed optical transformation
  mm.add('(min-width: 1024px)', () => {
    const state = { pct: 6 };
    gsap.set(wipe, { clipPath: 'inset(0 6% 0 0)' });
    gsap.set(seam, { left: '94%' });
    if (imgAfter) gsap.set(imgAfter, { scale: 1.07 });
    if (progBar) gsap.set(progBar, { scaleX: 0 });

    const tl = gsap.timeline({
      scrollTrigger: {
        trigger: pinWrap,
        start: 'top top',
        end: '+=210%',
        pin: true,
        scrub: 0.6,
        anticipatePin: 1,
        onUpdate: (self) => {
          const p = self.progress;
          const idx = p < 0.34 ? 0 : p < 0.72 ? 1 : 2;
          setActiveBeat(idx);
        }
      }
    });

    // Optical aperture wipe: raw phone photo clips cleanly left-to-right revealing broadcast cut
    tl.to(state, {
      pct: 100,
      ease: 'none',
      duration: 1,
      onUpdate: () => {
        wipe.style.clipPath = `inset(0 ${state.pct.toFixed(2)}% 0 0)`;
        seam.style.left = `${(100 - state.pct).toFixed(2)}%`;
      }
    }, 0);

    if (imgAfter) {
      tl.to(imgAfter, { scale: 1.0, ease: 'none', duration: 1 }, 0);
    }
    if (progBar) {
      tl.to(progBar, { scaleX: 1, ease: 'none', duration: 1 }, 0);
    }
    if (ambient) {
      tl.fromTo(ambient, { opacity: 0.35, scale: 0.88 }, { opacity: 0.95, scale: 1.15, ease: 'none', duration: 1 }, 0);
    }
    if (ghostTop) {
      tl.fromTo(ghostTop, { y: 40, rotate: -5 }, { y: -48, rotate: 2, ease: 'none', duration: 1 }, 0);
    }
    if (ghostBot) {
      tl.fromTo(ghostBot, { y: -32, rotate: 5 }, { y: 44, rotate: -3, ease: 'none', duration: 1 }, 0);
    }
  });

  // Tablet & Mobile: Clean non-pinned scroll-scrubbed aperture wipe so users never feel trapped
  mm.add('(max-width: 1023px)', () => {
    steps.forEach((s) => s.classList.add('is-active'));
    const state = { pct: 18 };
    ScrollTrigger.create({
      trigger: '#storyAperture',
      start: 'top 80%',
      end: 'bottom 25%',
      scrub: 0.5,
      onUpdate: (self) => {
        state.pct = 15 + self.progress * 78;
        wipe.style.clipPath = `inset(0 ${state.pct.toFixed(1)}% 0 0)`;
        seam.style.left = `${(100 - state.pct).toFixed(1)}%`;
        const idx = self.progress < 0.33 ? 0 : self.progress < 0.68 ? 1 : 2;
        if (readoutTxt) readoutTxt.textContent = STORY_READOUTS[idx];
      }
    });
  });
}

// ── Scene 03: Scroll-Driven Horizontal Director's Reel ───────────────────────
function initHorizontalReel(gsap, ScrollTrigger) {
  const wrap = document.getElementById('hscrollWrap');
  const track = document.getElementById('hscrollTrack');
  const prog = document.getElementById('reelProg');
  if (!wrap || !track) return;

  const mm = gsap.matchMedia();

  mm.add('(min-width: 1024px)', () => {
    const getScrollDistance = () => Math.max(0, track.scrollWidth - wrap.clientWidth + 48);

    const tween = gsap.to(track, {
      x: () => -getScrollDistance(),
      ease: 'none',
      scrollTrigger: {
        trigger: wrap,
        start: 'center center',
        end: () => `+=${Math.max(400, getScrollDistance() * 0.92)}`,
        pin: true,
        scrub: 0.75,
        invalidateOnRefresh: true,
        anticipatePin: 1,
        onUpdate: (self) => {
          if (prog) prog.style.transform = `scaleX(${Math.max(0.08, self.progress)})`;
        }
      }
    });

    // Subtle internal parallax on card metadata labels as track scrolls horizontally
    track.querySelectorAll('.reel-card__meta').forEach((meta) => {
      gsap.fromTo(
        meta,
        { x: 14 },
        {
          x: -14,
          ease: 'none',
          scrollTrigger: {
            trigger: meta,
            containerAnimation: tween,
            start: 'left right',
            end: 'right left',
            scrub: true
          }
        }
      );
    });
  });
}

// ── Scene 04 & 05: Sticky Method Stepper + Scroll-Scrubbed SVG Workflow ──────
function initMethodAndWorkflow(gsap, ScrollTrigger) {
  const counter = document.getElementById('methodCounter');
  const methodCards = document.querySelectorAll('.method-card');
  methodCards.forEach((card) => {
    const stepLbl = card.getAttribute('data-method-step');
    ScrollTrigger.create({
      trigger: card,
      start: 'top 56%',
      end: 'bottom 44%',
      onEnter: () => {
        methodCards.forEach((c) => c.classList.toggle('is-active', c === card));
        if (counter && stepLbl) counter.textContent = `STANDARD ${stepLbl}`;
      },
      onEnterBack: () => {
        methodCards.forEach((c) => c.classList.toggle('is-active', c === card));
        if (counter && stepLbl) counter.textContent = `STANDARD ${stepLbl}`;
      }
    });
  });

  // Scroll-scrubbed SVG path draw + moving orb + sequential node highlights
  const pipePath = document.getElementById('pipePath');
  const pipeSvg = document.getElementById('pipeSvg');
  const pipeOrb = document.getElementById('pipeOrb');
  const nodes = Array.from(document.querySelectorAll('.pipe-node'));

  if (pipePath && pipeSvg && typeof pipePath.getTotalLength === 'function') {
    const totalLen = pipePath.getTotalLength();
    pipePath.style.strokeDasharray = `${totalLen}`;
    pipePath.style.strokeDashoffset = `${totalLen}`;

    ScrollTrigger.create({
      trigger: pipeSvg,
      start: 'top 84%',
      end: 'bottom 36%',
      scrub: 0.45,
      onUpdate: (self) => {
        const p = self.progress;
        pipePath.style.strokeDashoffset = `${totalLen * (1 - p)}`;
        if (pipeOrb) {
          const pt = pipePath.getPointAtLength(p * totalLen);
          pipeOrb.setAttribute('cx', pt.x.toFixed(1));
          pipeOrb.setAttribute('cy', pt.y.toFixed(1));
        }
        nodes.forEach((node, idx) => {
          const threshold = idx / Math.max(1, nodes.length - 1) - 0.08;
          node.classList.toggle('is-lit', p >= threshold);
        });
      }
    });
  }
}

// ── Global Editorial Reveals & Hairline Draws ────────────────────────────────
function initEditorialReveals(gsap, ScrollTrigger) {
  document.querySelectorAll('.anim-rule').forEach((rule) => {
    gsap.fromTo(
      rule,
      { scaleX: 0 },
      {
        scaleX: 1,
        duration: 0.85,
        ease: 'power3.out',
        scrollTrigger: {
          trigger: rule,
          start: 'top 90%',
          once: true
        }
      }
    );
  });

  document.querySelectorAll('.reveal-up').forEach((el) => {
    gsap.fromTo(
      el,
      { y: 28, opacity: 0 },
      {
        y: 0,
        opacity: 1,
        duration: 0.8,
        ease: 'power3.out',
        scrollTrigger: {
          trigger: el,
          start: 'top 88%',
          once: true
        }
      }
    );
  });
}
