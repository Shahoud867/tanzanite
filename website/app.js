// ============================================================================
// TANZANITE STUDIO v6 — 120fps Anime.js v4.5.0 Engine + Dual-Channel Intake
// - Instant editorial hero reveal (no blocking preloader curtain)
// - Single-decoder viewport & hover video governor
// - Guaranteed lead delivery: FormSubmit AJAX (with photo attachment) + WhatsApp (0330-3077077)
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

const STUDIO_WA_NUMBER = '923303077077';
const STUDIO_DISPLAY_PHONE = '0330-3077077';
const STUDIO_EMAIL = 'tanzanitestudio.pk@gmail.com';
const FORMSUBMIT_ENDPOINT = `https://formsubmit.co/ajax/${STUDIO_EMAIL}`;

let shelfLayout = null;
let motionEnabled = true;

function escapeHtml(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

// 1. Instant Editorial Studio Intro Timeline
function runStudioIntro() {
  const introTl = createTimeline({ defaults: { ease: 'outExpo' } });

  const wm = document.getElementById('heroWordmark');
  if (wm) {
    const sp = splitText(wm, { chars: true });
    if (sp && sp.chars && sp.chars.length) {
      introTl.add(sp.chars, {
        y: ['100%', '0%'],
        opacity: [0, 1],
        duration: 680,
        delay: stagger(20)
      }, 0);
    }
  }

  introTl.add('[data-scr]', {
    innerHTML: scrambleText({ chars: 'uppercase', duration: 600 }),
    delay: stagger(45)
  }, 60);

  introTl.add('.ribbon-plane', {
    y: [22, 0],
    opacity: [0, 1],
    delay: stagger(45),
    duration: 640,
    ease: 'outQuint'
  }, 120);
}

// 2. Media-Only Custom Cursor Pill (`createAnimatable`)
function initCursor() {
  const ring = document.getElementById('curRing');
  const lbl = document.getElementById('curLabel');
  if (!ring || !window.matchMedia('(hover: hover) and (pointer: fine)').matches) return;

  const animRing = createAnimatable(ring, { x: 140, y: 140, ease: 'out(3)' });

  window.addEventListener('pointermove', (e) => {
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

// 3. Single-Decoder Viewport & Hover Video Governor
function initVideoGovernor() {
  const leadVid = document.querySelector('.lead-vid');
  const hookVid = document.getElementById('hookLabVideo');

  document.querySelectorAll('.hover-vid').forEach((v) => {
    const plane = v.closest('.ribbon-plane');
    if (!plane) return;
    plane.addEventListener('pointerenter', () => {
      if (!motionEnabled) return;
      if (leadVid) leadVid.pause();
      v.play().catch(() => { });
    }, { passive: true });
    plane.addEventListener('pointerleave', () => {
      v.pause();
      if (motionEnabled && leadVid) leadVid.play().catch(() => { });
    }, { passive: true });
  });

  const visObs = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      const v = entry.target;
      if (entry.isIntersecting && motionEnabled) {
        v.play().catch(() => { });
      } else {
        v.pause();
      }
    });
  }, { threshold: 0.2 });

  if (leadVid) visObs.observe(leadVid);
  if (hookVid) visObs.observe(hookVid);
}

// 4. Draggable Film Ribbon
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

// 5. Scroll Progress & Scroll-Synced SVG Workflow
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

// 6. Portfolio Shelf with Anime.js 4.5 AutoLayout FLIP Engine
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

// 7. Proof Lab: Optical Wipe + 3-Hook Switcher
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
    v.play().catch(() => { });
  }
};

// 8. Sound, Lightbox, Drawer, Theme & Market Controls
window.toggleInlineSound = (btn) => {
  const v = btn.closest('.work-media').querySelector('video');
  if (!v) return;
  document.querySelectorAll('video').forEach((o) => {
    if (o !== v) { o.muted = true; }
  });
  v.muted = !v.muted;
  if (!v.muted) v.play().catch(() => { });
  btn.textContent = v.muted ? 'Sound on' : 'Mute';
};

window.toggleById = (id, btn) => {
  const v = document.getElementById(id);
  if (!v) return;
  v.muted = !v.muted;
  if (!v.muted) v.play().catch(() => { });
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
  lv.play().catch(() => { });
};

window.closeLightbox = () => {
  const lb = document.getElementById('lb');
  const lv = document.getElementById('lbVideo');
  if (lv) { lv.pause(); lv.removeAttribute('src'); }
  if (lb) lb.classList.remove('open');
  document.body.classList.remove('lb-open');
  const lead = document.querySelector('.lead-vid');
  if (lead && motionEnabled) lead.play().catch(() => { });
};

window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    window.closeLightbox();
    document.body.classList.remove('nav-open');
  }
});

window.toggleDrawer = () => {
  const open = document.body.classList.toggle('nav-open');
  const burger = document.getElementById('burger');
  if (burger) burger.setAttribute('aria-expanded', String(open));
};

function initSavedTheme() {
  try {
    const saved = localStorage.getItem('tanzanite_theme');
    if (saved === 'dark' || saved === 'light') {
      document.documentElement.setAttribute('data-theme', saved);
    }
  } catch (_e) { }
}

window.toggleTheme = () => {
  const html = document.documentElement;
  const next = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  html.setAttribute('data-theme', next);
  try {
    localStorage.setItem('tanzanite_theme', next);
  } catch (_e) { }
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
    nav_contact: 'Contact',
    nav_cta: 'Free 10s concept →',
    hero_lead: 'Your ordinary product photos in. Broadcast-finish Reels and Meta ad sets out — in 48 hours. Your real packaging stays untouched in every shot, paired with three tested hooks and zero studio shoots.',
    hero_cta_1: 'Get a free 10s concept →',
    work_h2: 'Nine commercial pieces. Built from static photos.',
    method_h2: 'Four standards we hold to on every job, so nothing reads as generic.',
    price_h2: 'Start with one risk-free Trial Reel. Scale on retainers.',
    cta_h2: 'Send one photo. Receive a custom 10-second concept today.'
  },
  ur: {
    nav_work: 'پورٹ فولیو · 09',
    nav_lab: 'پروف لیب',
    nav_method: 'طریقہ کار',
    nav_pricing: 'پیکجز',
    nav_faq: 'سوالات',
    nav_contact: 'رابطہ',
    nav_cta: 'مفت 10 سیکنڈ کانسپٹ',
    hero_lead: 'آپ کی عام پروڈکٹ فوٹو سے براڈکاسٹ لیول رِیلز اور میٹا ایڈز — صرف 48 گھنٹوں میں۔ ہر شاٹ میں آپ کا اصلی پروڈکٹ اور لیبل محفوظ رہتا ہے، بغیر کسی شوٹ کے۔',
    hero_cta_1: 'مفت 10 سیکنڈ کانسپٹ حاصل کریں ←',
    work_h2: 'صرف عام فوٹوز سے تیار کردہ 9 کمرشل نمونے۔',
    method_h2: 'چار اصول جن کی وجہ سے ہر ویڈیو براڈکاسٹ لیول کی لگتی ہے۔',
    price_h2: 'صرف 4,000 روپے کی ٹرائل رِیل سے آغاز کریں۔',
    cta_h2: 'صرف ایک تصویر یا پیغام بھیجیں — آج ہی مفت 10 سیکنڈ کانسپٹ پائیں۔'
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

function resetUploadPreview() {
  const img = document.getElementById('thumbImg');
  const txt = document.getElementById('dropTxt');
  if (img) {
    img.removeAttribute('src');
    img.style.display = 'none';
  }
  if (txt) txt.textContent = 'Click to attach 1 product photo (phone snapshots welcome)';
}

function buildWhatsAppText({ name, business, whatsapp, ig, language, pkg, message, hasPhoto }) {
  const lines = [
    'Assalam o Alaikum Tanzanite Studio!',
    `Name: ${name}`,
    `Brand: ${business}`,
    `Phone/WhatsApp: ${whatsapp}`
  ];
  if (ig) lines.push(`Instagram/Web: ${ig}`);
  lines.push(`Audio Direction: ${language}`);
  lines.push(`Package: ${pkg}`);
  if (message) lines.push(`Message: ${message}`);
  if (hasPhoto) lines.push('(I also have a product photo ready to share here.)');
  return lines.join('\n');
}

// 9. Dual-Channel Guaranteed Message Delivery (Local API / FormSubmit Email + WhatsApp 0330-3077077)
window.submitIdeaForm = async (e) => {
  e.preventDefault();
  const form = e.target;
  const btn = document.getElementById('submitBtn');
  const msg = document.getElementById('formStatus');
  const rawFd = new FormData(form);

  const name = String(rawFd.get('name') || '').trim();
  const business = String(rawFd.get('business') || '').trim() || 'Brand';
  const whatsapp = String(rawFd.get('whatsapp') || '').trim();
  const ig = String(rawFd.get('instagram_or_web') || '').trim();
  const language = String(rawFd.get('language') || 'english').trim();
  const pkg = String(rawFd.get('product_note') || 'Free 10s Concept').trim();
  const userMessage = String(rawFd.get('message') || '').trim();
  const photoInput = document.getElementById('fPhoto');
  const photoFile = photoInput && photoInput.files && photoInput.files[0] ? photoInput.files[0] : null;

  const waText = buildWhatsAppText({
    name,
    business,
    whatsapp,
    ig,
    language,
    pkg,
    message: userMessage,
    hasPhoto: Boolean(photoFile)
  });
  const waUrl = `https://wa.me/${STUDIO_WA_NUMBER}?text=${encodeURIComponent(waText)}`;
  const mailtoUrl = `mailto:${STUDIO_EMAIL}?subject=${encodeURIComponent(`New Inquiry — ${business}`)}&body=${encodeURIComponent(waText)}`;

  btn.disabled = true;
  btn.textContent = 'Sending your message...';

  const isLocalBackend = ['localhost', '127.0.0.1'].includes(window.location.hostname);

  try {
    // 1. If running on local FastAPI studio server, submit to /api/free-idea
    if (isLocalBackend) {
      const apiFd = new FormData(form);
      if (userMessage) {
        apiFd.set('product_note', `${pkg} | ${userMessage}`.trim());
      }
      const res = await fetch('/api/free-idea', { method: 'POST', body: apiFd });
      if (res.ok) {
        const data = await res.json();
        msg.className = 'form-msg show';
        msg.innerHTML = `${escapeHtml(data.message)} (Ticket #${escapeHtml(data.lead_id)}). <br/><a href="${waUrl}" target="_blank" rel="noopener">Also send directly on WhatsApp (${STUDIO_DISPLAY_PHONE}) ↗</a>`;
        form.reset();
        resetUploadPreview();
        return;
      }
    }

    // 2. Live static deployment (GitHub Pages): deliver directly to studio inbox via FormSubmit AJAX
    const emailFd = new FormData();
    emailFd.append('_subject', `New Project Inquiry from ${name} (${business}) — Tanzanite Studio`);
    emailFd.append('_template', 'table');
    emailFd.append('_captcha', 'false');
    emailFd.append('Name', name);
    emailFd.append('Brand / Business', business);
    emailFd.append('WhatsApp / Phone', whatsapp);
    emailFd.append('Instagram / Web / Email', ig || '—');
    emailFd.append('Audio Direction', language);
    emailFd.append('Package', pkg);
    emailFd.append('Message', userMessage || '—');

    let photoNote = '';
    if (photoFile) {
      if (photoFile.size <= 10 * 1024 * 1024) {
        emailFd.append('attachment', photoFile, photoFile.name);
      } else {
        photoNote = ' (Note: photo exceeded 10 MB email limit — please share it on WhatsApp below.)';
      }
    }

    const res = await fetch(FORMSUBMIT_ENDPOINT, {
      method: 'POST',
      body: emailFd,
      headers: { Accept: 'application/json' }
    });

    const data = await res.json().catch(() => ({}));
    const delivered = res.ok && data.success !== false && data.success !== 'false';

    if (!delivered) {
      throw new Error(data.message || 'Email gateway unavailable');
    }

    msg.className = 'form-msg show';
    msg.innerHTML =
      `Message received! Thank you, <strong>${escapeHtml(name)}</strong> — our studio has your brief for <strong>${escapeHtml(business)}</strong> and will reach out to <strong>${escapeHtml(whatsapp)}</strong> shortly.${escapeHtml(photoNote)}<br/>` +
      `<a href="${waUrl}" target="_blank" rel="noopener">Want an even faster reply? Send directly on WhatsApp (${STUDIO_DISPLAY_PHONE}) ↗</a>`;
    form.reset();
    resetUploadPreview();
  } catch (_err) {
    // 3. Guaranteed fallback: direct 1-tap WhatsApp (0330-3077077) & Email so zero inquiries are lost
    msg.className = 'form-msg show warn';
    msg.innerHTML =
      `Your brief for <strong>${escapeHtml(business)}</strong> is ready to send immediately:<br/>` +
      `<a href="${waUrl}" target="_blank" rel="noopener">Send via WhatsApp (${STUDIO_DISPLAY_PHONE}) ↗</a> &nbsp;·&nbsp; ` +
      `<a href="${mailtoUrl}">Send via Email ↗</a>`;
  } finally {
    btn.disabled = false;
    btn.textContent = 'Send message & request free 10s concept →';
  }
};

document.addEventListener('DOMContentLoaded', () => {
  initSavedTheme();
  runStudioIntro();
  initCursor();
  initVideoGovernor();
  initFilmRibbon();
  initScrollChoreography();
  initAutoLayoutShelf();
  initBeforeAfter();
});
