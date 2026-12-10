// ============================================================================
// TANZANITE STUDIO — Interactive Controls & Dual-Channel Lead Delivery
// Preserves 100% of existing product functionality:
// - Single-decoder viewport & hover video governor
// - Portfolio filter, Optical Before/After wipe, 3-Hook Switcher, Lightbox
// - Dark/Light theme, EN/UR switcher, PKR/USD toggle, FAQ accordion
// - Guaranteed FormSubmit AJAX (with photo attachment) + WhatsApp (0330-3077077)
// ============================================================================

import { getGsap, isFinePointer, isReducedMotion, refreshScroll, setLenisPaused } from './motion.js';

const STUDIO_WA_NUMBER = '923303077077';
const STUDIO_DISPLAY_PHONE = '0330-3077077';
const STUDIO_EMAIL = 'tanzanitestudio.pk@gmail.com';
const FORMSUBMIT_ENDPOINT = `https://formsubmit.co/ajax/${STUDIO_EMAIL}`;

let lastFocusedEl = null;

function escapeHtml(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

// 1. Media-Only Custom Cursor Pill (`gsap.quickTo`)
export function initCursor() {
  const ring = document.getElementById('curRing');
  const lbl = document.getElementById('curLabel');
  const gsap = getGsap();
  if (!ring || !gsap || !isFinePointer() || isReducedMotion()) return;

  const qx = gsap.quickTo(ring, 'x', { duration: 0.24, ease: 'power3.out' });
  const qy = gsap.quickTo(ring, 'y', { duration: 0.24, ease: 'power3.out' });

  window.addEventListener('pointermove', (e) => {
    qx(e.clientX);
    qy(e.clientY);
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

// 2. Single-Decoder Viewport & Hover Video Governor (Locked 60+ FPS)
export function initVideoGovernor() {
  const leadVid = document.querySelector('.lead-vid');
  const hookVid = document.getElementById('hookLabVideo');

  document.querySelectorAll('.hover-vid').forEach((v) => {
    const card = v.closest('.reel-card') || v.parentElement;
    if (!card) return;
    card.addEventListener('pointerenter', () => {
      if (isReducedMotion()) return;
      v.play().catch(() => { });
    }, { passive: true });
    card.addEventListener('pointerleave', () => {
      v.pause();
    }, { passive: true });
  });

  const visObs = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      const v = entry.target;
      if (entry.isIntersecting && !isReducedMotion()) {
        v.play().catch(() => { });
      } else {
        v.pause();
      }
    });
  }, { threshold: 0.2 });

  if (leadVid) visObs.observe(leadVid);
  if (hookVid) visObs.observe(hookVid);
}

// 3. Proof Lab: Tactile Before/After Optical Slider
export function initBeforeAfter() {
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
    const gsap = getGsap();
    const state = { p: parseFloat(clip.style.width || '50') };
    if (gsap && !isReducedMotion()) {
      gsap.to(state, {
        p: target,
        duration: 0.55,
        ease: 'power3.out',
        onUpdate: () => setPct(state.p)
      });
    } else {
      setPct(target);
    }
  };
}

// 4. Saved Theme Preference
export function initSavedTheme() {
  try {
    const saved = localStorage.getItem('tanzanite_theme');
    if (saved === 'dark' || saved === 'light') {
      document.documentElement.setAttribute('data-theme', saved);
    }
  } catch (_e) { }
}

// 5. Global Window Handlers (Invoked by semantic UI controls)
export function registerGlobalHandlers() {
  window.filterShelf = (cat, btn) => {
    btn.parentElement.querySelectorAll('.seg-btn').forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');

    const shown = [];
    document.querySelectorAll('#workGrid .work-card').forEach((card) => {
      const tags = (card.getAttribute('data-cat') || '').split(' ');
      const show = cat === 'all' || tags.includes(cat);
      card.hidden = !show;
      const vid = card.querySelector('video');
      if (!show && vid) vid.pause();
      if (show) shown.push(card);
    });

    const gsap = getGsap();
    if (gsap && !isReducedMotion() && shown.length) {
      gsap.fromTo(
        shown,
        { y: 18, opacity: 0 },
        { y: 0, opacity: 1, duration: 0.45, stagger: 0.05, ease: 'power3.out' }
      );
    }
    refreshScroll();
  };

  window.switchLabHook = (src, title, pctTxt, pctVal, btn) => {
    btn.parentElement.querySelectorAll('.seg-btn').forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');

    const tEl = document.getElementById('hookLabTitle');
    const nEl = document.getElementById('hookHoldNum');
    const meter = document.getElementById('hookMeter');
    if (tEl) tEl.textContent = title;
    if (nEl) nEl.textContent = pctTxt;

    const gsap = getGsap();
    if (meter) {
      if (gsap && !isReducedMotion()) {
        gsap.to(meter, { width: `${pctVal}%`, duration: 0.45, ease: 'power3.out' });
      } else {
        meter.style.width = `${pctVal}%`;
      }
    }

    const v = document.getElementById('hookLabVideo');
    if (v) {
      const muted = v.muted;
      v.src = src;
      v.muted = muted;
      v.play().catch(() => { });
    }
  };

  window.toggleInlineSound = (btn) => {
    const v = btn.closest('.work-media').querySelector('video');
    if (!v) return;
    document.querySelectorAll('video').forEach((o) => {
      if (o !== v) o.muted = true;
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
    lastFocusedEl = document.activeElement;
    document.querySelectorAll('main video').forEach((v) => v.pause());
    lv.src = src;
    lv.muted = false;
    if (lc) lc.textContent = caption || '';
    lb.classList.add('open');
    document.body.classList.add('lb-open');
    setLenisPaused(true);
    lv.play().catch(() => { });
    const closeBtn = lb.querySelector('.lb__close');
    if (closeBtn) closeBtn.focus();
  };

  window.closeLightbox = () => {
    const lb = document.getElementById('lb');
    const lv = document.getElementById('lbVideo');
    if (lv) { lv.pause(); lv.removeAttribute('src'); }
    if (lb) lb.classList.remove('open');
    document.body.classList.remove('lb-open');
    setLenisPaused(false);
    const lead = document.querySelector('.lead-vid');
    if (lead && !isReducedMotion()) lead.play().catch(() => { });
    if (lastFocusedEl && typeof lastFocusedEl.focus === 'function') {
      lastFocusedEl.focus();
      lastFocusedEl = null;
    }
  };

  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      window.closeLightbox();
      if (document.body.classList.contains('nav-open')) {
        window.toggleDrawer();
      }
    }
  });

  window.toggleDrawer = () => {
    const open = document.body.classList.toggle('nav-open');
    const burger = document.getElementById('burger');
    const drawer = document.getElementById('drawer');
    if (burger) burger.setAttribute('aria-expanded', String(open));
    if (drawer) drawer.setAttribute('aria-hidden', String(!open));
    setLenisPaused(open);
  };

  window.toggleTheme = () => {
    const html = document.documentElement;
    const next = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-theme', next);
    try { localStorage.setItem('tanzanite_theme', next); } catch (_e) { }
  };

  window.toggleFaq = (btn) => {
    const row = btn.closest('.faq-row');
    if (!row) return;
    const isOpen = row.classList.toggle('open');
    btn.setAttribute('aria-expanded', String(isOpen));
    refreshScroll();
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

    const gsap = getGsap();
    if (gsap && !isReducedMotion()) {
      gsap.fromTo(
        pkr ? '#pkrShelf .p-card' : '#usdShelf .p-card',
        { y: 18, opacity: 0 },
        { y: 0, opacity: 1, duration: 0.45, stagger: 0.06, ease: 'power3.out' }
      );
    }
    refreshScroll();
  };

  window.pickPackage = (pkg) => {
    const f = document.getElementById('fOffer');
    if (f) f.value = pkg;
  };

  const DICT = {
    en: {
      nav_story: 'Craft',
      nav_work: 'Work · 09',
      nav_lab: 'Proof Lab',
      nav_method: 'Method',
      nav_pricing: 'Pricing',
      nav_contact: 'Contact',
      nav_cta: 'Free 10s concept →',
      hero_lead: 'Broadcast-finish Reels and Meta ad sets produced from your existing product photos in 48 hours. Your real packaging stays untouched in every shot, paired with three tested hooks and zero studio shoots.',
      hero_cta_1: 'Get a free 10s concept →',
      work_h2: 'Nine commercial pieces. Built from static photos.',
      method_h2: 'Four standards we hold to on every job, so nothing reads as generic.',
      price_h2: 'Start with one risk-free Trial Reel. Scale on retainers.',
      cta_h2: 'Send one photo. Receive a custom 10-second concept today.'
    },
    ur: {
      nav_story: 'تبدیلی',
      nav_work: 'پورٹ فولیو · 09',
      nav_lab: 'پروف لیب',
      nav_method: 'طریقہ کار',
      nav_pricing: 'پیکجز',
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
    refreshScroll();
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

    const lines = [
      'Assalam o Alaikum Tanzanite Studio!',
      `Name: ${name}`,
      `Brand: ${business}`,
      `Phone/WhatsApp: ${whatsapp}`
    ];
    if (ig) lines.push(`Instagram/Web: ${ig}`);
    lines.push(`Audio Direction: ${language}`);
    lines.push(`Package: ${pkg}`);
    if (userMessage) lines.push(`Message: ${userMessage}`);
    if (photoFile) lines.push('(I also have a product photo ready to share here.)');
    const waText = lines.join('\n');

    const waUrl = `https://wa.me/${STUDIO_WA_NUMBER}?text=${encodeURIComponent(waText)}`;
    const mailtoUrl = `mailto:${STUDIO_EMAIL}?subject=${encodeURIComponent(`New Inquiry — ${business}`)}&body=${encodeURIComponent(waText)}`;

    btn.disabled = true;
    btn.textContent = 'Sending your message...';

    const resetPreview = () => {
      const img = document.getElementById('thumbImg');
      const txt = document.getElementById('dropTxt');
      if (img) { img.removeAttribute('src'); img.style.display = 'none'; }
      if (txt) txt.textContent = 'Click to attach 1 product photo (phone snapshots welcome)';
    };

    const isLocalBackend = ['localhost', '127.0.0.1'].includes(window.location.hostname);

    try {
      if (isLocalBackend) {
        const apiFd = new FormData(form);
        if (userMessage) apiFd.set('product_note', `${pkg} | ${userMessage}`.trim());
        const res = await fetch('/api/free-idea', { method: 'POST', body: apiFd });
        if (res.ok) {
          const data = await res.json();
          msg.className = 'form-msg show';
          msg.innerHTML = `${escapeHtml(data.message)} (Ticket #${escapeHtml(data.lead_id)}).<br/><a href="${waUrl}" target="_blank" rel="noopener">Also send directly on WhatsApp (${STUDIO_DISPLAY_PHONE}) ↗</a>`;
          form.reset();
          resetPreview();
          return;
        }
      }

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
      if (!delivered) throw new Error(data.message || 'Email gateway unavailable');

      msg.className = 'form-msg show';
      msg.innerHTML =
        `Message received! Thank you, <strong>${escapeHtml(name)}</strong> — our studio has your brief for <strong>${escapeHtml(business)}</strong> and will reach out to <strong>${escapeHtml(whatsapp)}</strong> shortly.${escapeHtml(photoNote)}<br/>` +
        `<a href="${waUrl}" target="_blank" rel="noopener">Want an even faster reply? Send directly on WhatsApp (${STUDIO_DISPLAY_PHONE}) ↗</a>`;
      form.reset();
      resetPreview();
    } catch (_err) {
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
}
