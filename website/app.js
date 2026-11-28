// ============================================================================
// TANZANITE STUDIO v4 — Locked 120fps Anime.js v4.5.0 Engine
// Optimizations:
// - Single-decoder viewport & hover video governor (never >1–2 H.264 streams)
// - GPU transform-only scroll bar (scaleX), cursor ring, and FLIP AutoLayout
// - Offscreen animation pausing via IntersectionObserver
// ============================================================================

import {
  animate,
  createTimeline,
  stagger,
  splitText,
  scrambleText,
  createAnimatable,
  createDraggable,
  createLayout,
  createDrawable,
  createMotionPath,
  createSpring,
  onScroll
} from './vendor/anime.esm.min.js';

let shelfLayout = null;
let motionEnabled = true;

// 1. Snappy Preloader Curtain + Studio Intro Timeline
function runPreloaderAndIntro() {
  const loader = document.getElementById('loader');
  const loadN = document.getElementById('loadN');
  const counter = { v: 0 };

  const introTl = createTimeline({ defaults: { ease: 'outExpo' } });

  introTl
    .add(counter, {
      v: 100,
      duration: 420,
      ease: 'inOutCubic',
      onUpdate: () => {
        if (loadN) loadN.textContent = String(Math.round(counter.v));
      }
    }, 0)
    .add(loader, {
      y: '-101%',
      duration: 480,
      ease: 'inOutQuint',
      onComplete: () => {
        if (loader) loader.remove();
      }
    }, 390);

  const wm = document.getElementById('heroWordmark');
  if (wm) {
    const sp = splitText(wm, { chars: true });
    if (sp && sp.chars && sp.chars.length) {
      introTl.add(sp.chars, {
        y: ['100%', '0%'],
        opacity: [0, 1],
        duration: 720,
        delay: stagger(22)
      }, 520);
    }
  }

  introTl.add('[data-scr]', {
    innerHTML: scrambleText({ chars: 'uppercase', duration: 680 }),
    delay: stagger(55)
  }, 580);

  introTl.add('.ribbon-plane', {
    y: [28, 0],
    opacity: [0, 1],
    delay: stagger(50),
    duration: 700,
    ease: 'outQuint'
  }, 620);
}

// 2. Zero-Reflow 120fps Custom Cursor (`createAnimatable`)
function initCursor() {
  const dot = document.getElementById('curDot');
  const ring = document.getElementById('curRing');
  const lbl = document.getElementById('curLabel');
  if (!dot || !ring || !window.matchMedia('(hover: hover) and (pointer: fine)').matches) return;

  const animDot = createAnimatable(dot, { x: 0, y: 0 });
  const animRing = createAnimatable(ring, { x: 180, y: 180, ease: 'out(3)' });

  window.addEventListener('pointermove', (e) => {
    animDot.x(e.clientX);
    animDot.y(e.clientY);
    animRing.x(e.clientX);
    animRing.y(e.clientY);
  }, { passive: true });

  document.querySelectorAll('[data-cur]').forEach((el) => {
    el.addEventListener('pointerenter', () => {
      if (lbl) lbl.textContent = el.getAttribute('data-cur') || 'PLAY';
      document.body.classList.add('cur-active');
    }, { passive: true });
    el.addEventListener('pointerleave', () => {
      document.body.classList.remove('cur-active');
    }, { passive: true });
  });
}

// 3. Single-Decoder Viewport & Hover Video Governor (Eliminates Multi-Video Lag!)
function initVideoGovernor() {
  const leadVid = document.querySelector('.lead-vid');
  const hookVid = document.getElementById('hookLabVideo');

  // Hover-to-play on secondary ribbon planes (pauses lead showreel while hovering another)
  document.querySelectorAll('.hover-vid').forEach((v) => {
    const plane = v.closest('.ribbon-plane');
    if (!plane) return;
    plane.addEventListener('pointerenter', () => {
      if (!motionEnabled) return;
      if (leadVid) leadVid.pause();
      v.play().catch(() => {});
    }, { passive: true });
    plane.addEventListener('pointerleave', () => {
      v.pause();
      if (motionEnabled && leadVid) leadVid.play().catch(() => {});
    }, { passive: true });
  });

  // Pause offscreen autoplay videos immediately when scrolled out of viewport
  const visObs = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      const v = entry.target;
      if (entry.isIntersecting && motionEnabled) {
        v.play().catch(() => {});
      } else {
        v.pause();
      }
    });
  }, { threshold: 0.2 });

  if (leadVid) visObs.observe(leadVid);
  if (hookVid) visObs.observe(hookVid);
}

// 4. Draggable Film Ribbon (`createDraggable` + Drag State Guard)
function initFilmRibbon() {
  const ribbon = document.getElementById('filmRibbon');
  const wrap = document.getElementById('ribbonWrap');
  if (!ribbon || !wrap) return;

  const minX = -Math.max(0, ribbon.scrollWidth - wrap.clientWidth);
  createDraggable(ribbon, {
    x: { snap: false },
    y: false,
    container: [0, 0, 0, minX],
    releaseEase: createSpring({ stiffness: 150, damping: 20 }),
    onGrab: () => wrap.classList.add('is-dragging'),
    onRelease: () => setTimeout(() => wrap.classList.remove('is-dragging'), 40)
  });
}

// 5. Lightweight 16×3 Stagger Signal Matrix (`48` GPU-Transform Nodes)
function initStaggerMatrix() {
  const matrix = document.getElementById('dotMatrix');
  const readout = document.getElementById('matrixReadout');
  if (!matrix) return;

  const cols = window.innerWidth <= 1024 ? 12 : 16;
  const rows = 3;
  const total = cols * rows;
  matrix.style.gridTemplateColumns = `repeat(${cols}, 1fr)`;

  const frag = document.createDocumentFragment();
  for (let i = 0; i < total; i++) {
    const d = document.createElement('div');
    d.className = 'matrix-node';
    d.dataset.idx = String(i);
    frag.appendChild(d);
  }
  matrix.appendChild(frag);
  const nodes = matrix.querySelectorAll('.matrix-node');

  const triggerWave = (originIdx) => {
    animate(nodes, {
      scale: [
        { to: 1.85, ease: 'outQuad', duration: 180 },
        { to: 1.0, ease: 'outBack', duration: 420 }
      ],
      opacity: [
        { to: 1, duration: 150 },
        { to: 0.45, duration: 420 }
      ],
      delay: stagger(24, { grid: [cols, rows], from: originIdx })
    });
    if (readout) {
      readout.textContent = `VBENCH WAVE ORIGIN #${String(originIdx + 1).padStart(2, '0')} · MEAN SCORE 0.92`;
    }
  };

  matrix.addEventListener('click', (e) => {
    const t = e.target.closest('.matrix-node');
    triggerWave(t ? parseInt(t.dataset.idx, 10) : Math.floor(total / 2));
  });
}

// 6. Compositor-Only Scroll Progress (`scaleX`) & Viewport-Gated SVG Pipeline
function initScrollChoreography() {
  const bar = document.getElementById('progF');
  let ticking = false;
  window.addEventListener('scroll', () => {
    if (!ticking) {
      requestAnimationFrame(() => {
        const max = document.documentElement.scrollHeight - window.innerHeight;
        const ratio = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
        if (bar) bar.style.transform = `scaleX(${ratio})`;
        ticking = false;
      });
      ticking = true;
    }
  }, { passive: true });

  document.querySelectorAll('.anim-rule').forEach((rule) => {
    animate(rule, {
      scaleX: [0, 1],
      duration: 750,
      ease: 'outQuint',
      autoplay: onScroll({ target: rule, enter: 'bottom-=30 top' })
    });
  });

  const pipePath = document.getElementById('pipePath');
  const pipeSvg = document.getElementById('pipeSvg');
  if (pipePath && pipeSvg) {
    animate(createDrawable(pipePath), {
      draw: ['0 0', '0 1'],
      ease: 'linear',
      autoplay: onScroll({
        target: pipeSvg,
        enter: 'bottom-=10% top',
        leave: 'top+=25% bottom',
        sync: true
      })
    });

    // Only tick the orb animation while `#pipeSvg` is actually in viewport!
    const orbAnim = animate('#pipeOrb', {
      ...createMotionPath(pipePath),
      duration: 3600,
      loop: true,
      autoplay: false,
      ease: 'inOutSine'
    });

    const svgObs = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting && motionEnabled) orbAnim.play();
        else orbAnim.pause();
      });
    }, { threshold: 0.05 });
    svgObs.observe(pipeSvg);
  }
}

// 7. Portfolio Shelf with Anime.js 4.5 `AutoLayout` FLIP Engine
function initAutoLayoutShelf() {
  const grid = document.getElementById('workGrid');
  if (grid) {
    shelfLayout = createLayout(grid, { children: '.work-card' });
  }
}

window.filterShelf = (cat, btn) => {
  btn.parentElement.querySelectorAll('.seg-btn').forEach((b) => b.classList.remove('active'));
  btn.classList.add('active');

  const applyFilter = () => {
    document.querySelectorAll('#workGrid .work-card').forEach((card) => {
      const tags = (card.getAttribute('data-cat') || '').split(' ');
      const show = cat === 'all' || tags.includes(cat);
      card.hidden = !show;
      const vid = card.querySelector('video');
      if (!show && vid) vid.pause();
    });
  };

  if (shelfLayout) {
    shelfLayout.update(applyFilter, {
      duration: 460,
      ease: 'outQuint',
      enterFrom: { opacity: 0, scale: 0.95 },
      leaveTo: { opacity: 0, scale: 0.95 }
    });
  } else {
    applyFilter();
  }
};

// 8. Proof Lab: rAF-Throttled Optical Wipe + 3-Hook Switcher
function initBeforeAfter() {
  const slider = document.getElementById('baSlider');
  const clip = document.getElementById('baBeforeWrap');
  const bImg = document.getElementById('baBeforeImg');
  const knob = document.getElementById('baHandle');
  if (!slider || !clip || !bImg || !knob) return;

  const syncW = () => { bImg.style.width = `${slider.clientWidth}px`; };
  syncW();
  window.addEventListener('resize', syncW, { passive: true });

  const setPct = (p) => {
    const c = Math.max(4, Math.min(96, p));
    clip.style.width = `${c}%`;
    knob.style.left = `${c}%`;
  };

  let down = false;
  let sliderRect = null;
  slider.addEventListener('pointerdown', (e) => {
    down = true;
    sliderRect = slider.getBoundingClientRect();
    setPct(((e.clientX - sliderRect.left) / sliderRect.width) * 100);
  });
  window.addEventListener('pointermove', (e) => {
    if (down && sliderRect) setPct(((e.clientX - sliderRect.left) / sliderRect.width) * 100);
  }, { passive: true });
  window.addEventListener('pointerup', () => { down = false; }, { passive: true });

  window.springWipe = (target, btn) => {
    if (btn) {
      btn.parentElement.querySelectorAll('.seg-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
    }
    const state = { p: parseFloat(clip.style.width || '50') };
    animate(state, {
      p: target,
      duration: 520,
      ease: 'outQuint',
      onUpdate: () => setPct(state.p)
    });
  };
}

window.switchLabHook = (src, title, pctTxt, pctVal, btn) => {
  btn.parentElement.querySelectorAll('.seg-btn').forEach((b) => b.classList.remove('active'));
  btn.classList.add('active');

  const tEl = document.getElementById('hookLabTitle');
  const nEl = document.getElementById('hookHoldNum');
  if (tEl) tEl.textContent = title;
  if (nEl) nEl.textContent = pctTxt;
  animate('#hookMeter', { width: `${pctVal}%`, duration: 450, ease: 'outExpo' });

  const v = document.getElementById('hookLabVideo');
  if (v) {
    const muted = v.muted;
    v.src = src;
    v.muted = muted;
    v.play().catch(() => {});
  }
};

// 9. Sound, Lightbox, Drawer, Theme & Market Controls
window.toggleInlineSound = (btn) => {
  const v = btn.closest('.work-media').querySelector('video');
  if (!v) return;
  document.querySelectorAll('video').forEach((o) => {
    if (o !== v) { o.muted = true; }
  });
  v.muted = !v.muted;
  if (!v.muted) v.play().catch(() => {});
  btn.textContent = v.muted ? 'Sound on' : 'Mute';
};

window.toggleById = (id, btn) => {
  const v = document.getElementById(id);
  if (!v) return;
  v.muted = !v.muted;
  if (!v.muted) v.play().catch(() => {});
  btn.textContent = v.muted ? 'Sound on' : 'Mute';
};

window.openLightbox = (src, caption) => {
  const lb = document.getElementById('lb');
  const lv = document.getElementById('lbVideo');
  const lc = document.getElementById('lbCap');
  if (!lb || !lv) return;
  document.querySelectorAll('main video').forEach((v) => v.pause());
  lv.src = src;
  lv.muted = false;
  if (lc) lc.textContent = caption || '';
  lb.classList.add('open');
  document.body.classList.add('lb-open');
  lv.play().catch(() => {});
};

window.closeLightbox = () => {
  const lb = document.getElementById('lb');
  const lv = document.getElementById('lbVideo');
  if (lv) { lv.pause(); lv.removeAttribute('src'); }
  if (lb) lb.classList.remove('open');
  document.body.classList.remove('lb-open');
  const lead = document.querySelector('.lead-vid');
  if (lead && motionEnabled) lead.play().catch(() => {});
};

window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    window.closeLightbox();
    document.body.classList.remove('nav-open');
  }
});

window.toggleDrawer = () => { document.body.classList.toggle('nav-open'); };

window.toggleTheme = () => {
  const html = document.documentElement;
  const next = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  html.setAttribute('data-theme', next);
  const chip = document.getElementById('chipTheme');
  if (chip) chip.textContent = next === 'dark' ? 'LIGHT MODE' : 'DARK MODE';
};

window.toggleMotion = (chip) => {
  motionEnabled = chip.getAttribute('aria-pressed') !== 'true';
  chip.setAttribute('aria-pressed', String(motionEnabled));
  chip.textContent = motionEnabled ? 'MOTION · ON' : 'MOTION · OFF';
  document.querySelectorAll('main video').forEach((v) => {
    if (!motionEnabled) v.pause();
  });
  if (motionEnabled) {
    const lead = document.querySelector('.lead-vid');
    if (lead) lead.play().catch(() => {});
  }
};

window.toggleGlobalSound = (chip) => {
  const unmuted = chip.getAttribute('aria-pressed') !== 'true';
  chip.setAttribute('aria-pressed', String(unmuted));
  chip.textContent = unmuted ? 'SOUND · ON' : 'SOUND · OFF';
  const lead = document.querySelector('.lead-vid');
  if (lead) {
    lead.muted = !unmuted;
    if (unmuted) lead.play().catch(() => {});
  }
};

window.setMarket = (m) => {
  const pkr = m === 'pkr';
  document.getElementById('btnPkr').classList.toggle('active', pkr);
  document.getElementById('btnUsd').classList.toggle('active', !pkr);
  document.getElementById('pkrShelf').style.display = pkr ? 'grid' : 'none';
  document.getElementById('usdShelf').style.display = pkr ? 'none' : 'grid';

  document.getElementById('trialNote').innerHTML = pkr
    ? 'Not sure yet? Book 1 Trial Reel for <strong>PKR 4,000</strong> (48h). If it doesn’t beat your last post, your next Reel is free.'
    : 'Testing creative? Book 1 Trial Social Ad (3 ratios) for <strong>$99</strong> (48h). Built for Meta, TikTok &amp; Shopify.';
  document.getElementById('ratePdfLink').href = pkr
    ? 'assets/docs/Tanzanite_Studio_Price_Sheet_PKR.pdf'
    : 'assets/docs/Tanzanite_Studio_Price_Sheet_USD.pdf';

  animate(pkr ? '#pkrShelf .p-card' : '#usdShelf .p-card', {
    y: [16, 0],
    opacity: [0, 1],
    delay: stagger(55),
    duration: 420,
    ease: 'outQuint'
  });
};

window.pickPackage = (pkg) => {
  const f = document.getElementById('fOffer');
  if (f) f.value = pkg;
};

const DICT = {
  en: {
    nav_work: 'Work · 09',
    nav_lab: 'Proof Lab',
    nav_method: 'Method',
    nav_pricing: 'Pricing',
    nav_faq: 'FAQ',
    nav_cta: 'Free 10s concept →',
    hero_lead: 'Your ordinary product photos in. Broadcast-finish Reels and Meta ad sets out — in 48 hours. Your real packaging stays untouched in every shot, paired with three tested hooks and zero studio shoots.',
    hero_cta_1: 'Get a free 10s concept →',
    work_h2: 'Nine commercial pieces. Built from static photos.',
    method_h2: 'Four things we hold to on every job, so nothing reads as a prompt.',
    price_h2: 'Start with one risk-free Trial Reel. Scale on retainers.',
    cta_h2: 'Send one photo. Receive a custom 10-second concept today.'
  },
  ur: {
    nav_work: 'پورٹ فولیو · 09',
    nav_lab: 'پروف لیب',
    nav_method: 'طریقہ کار',
    nav_pricing: 'پیکجز',
    nav_faq: 'سوالات',
    nav_cta: 'مفت 10 سیکنڈ کانسپٹ',
    hero_lead: 'آپ کی عام پروڈکٹ فوٹو سے براڈکاسٹ لیول رِیلز اور میٹا ایڈز — صرف 48 گھنٹوں میں۔ ہر شاٹ میں آپ کا اصلی پروڈکٹ اور لیبل محفوظ رہتا ہے، بغیر کسی شوٹ کے۔',
    hero_cta_1: 'مفت 10 سیکنڈ کانسپٹ حاصل کریں ←',
    work_h2: 'صرف عام فوٹوز سے تیار کردہ 9 کمرشل نمونے۔',
    method_h2: 'چار اصول جن کی وجہ سے کوئی ویڈیو نقلی AI نہیں لگتی۔',
    price_h2: 'صرف 4,000 روپے کی ٹرائل رِیل سے آغاز کریں۔',
    cta_h2: 'صرف ایک تصویر بھیجیں — آج ہی مفت 10 سیکنڈ کانسپٹ پائیں۔'
  }
};

window.setLang = (lang) => {
  document.body.classList.toggle('lang-ur', lang === 'ur');
  document.querySelectorAll('.lang-pill button').forEach((b) => {
    b.classList.toggle('active', b.getAttribute('data-lang') === lang);
  });
  const d = DICT[lang] || DICT.en;
  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const k = el.getAttribute('data-i18n');
    if (d[k]) el.textContent = d[k];
  });
};

window.showThumb = (input) => {
  const f = input.files && input.files[0];
  const img = document.getElementById('thumbImg');
  const txt = document.getElementById('dropTxt');
  if (f && img) {
    const r = new FileReader();
    r.onload = (ev) => {
      img.src = ev.target.result;
      img.style.display = 'block';
      if (txt) txt.textContent = `Attached: ${f.name}`;
    };
    r.readAsDataURL(f);
  }
};

window.submitIdeaForm = async (e) => {
  e.preventDefault();
  const form = e.target;
  const btn = document.getElementById('submitBtn');
  const msg = document.getElementById('formStatus');
  const fd = new FormData(form);

  btn.disabled = true;
  btn.textContent = 'Uploading photo & creating ticket...';

  const biz = fd.get('business') || 'Brand';
  const pkg = fd.get('product_note') || 'Free 10s Concept';

  try {
    const res = await fetch('/api/free-idea', { method: 'POST', body: fd });
    if (!res.ok) throw new Error('Static fallback');
    const data = await res.json();
    msg.className = 'form-msg show';
    msg.innerHTML = `${data.message} (Ticket #${data.lead_id}). <a class="arrow" style="text-decoration:underline;margin-left:8px;" href="https://wa.me/923000000000?text=${encodeURIComponent(data.whatsapp_prefill)}" target="_blank" rel="noopener">Open WhatsApp</a>`;
    form.reset();
  } catch (_err) {
    const wa = `Assalam o Alaikum Tanzanite Studio! I'm ${fd.get('name')} from ${biz}. Package: ${pkg}. Sending 1 photo for our free 10s concept.`;
    msg.className = 'form-msg show';
    msg.innerHTML = `Brief ready — <a class="arrow" style="text-decoration:underline;" href="https://wa.me/923000000000?text=${encodeURIComponent(wa)}" target="_blank" rel="noopener">send your photo on WhatsApp</a>`;
    window.open(`https://wa.me/923000000000?text=${encodeURIComponent(wa)}`, '_blank', 'noopener');
  } finally {
    btn.disabled = false;
    btn.textContent = 'Send photo & request free 10s concept →';
  }
};

document.addEventListener('DOMContentLoaded', () => {
  runPreloaderAndIntro();
  initCursor();
  initVideoGovernor();
  initFilmRibbon();
  initStaggerMatrix();
  initScrollChoreography();
  initAutoLayoutShelf();
  initBeforeAfter();
});
