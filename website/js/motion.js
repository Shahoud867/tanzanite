// ============================================================================
// TANZANITE STUDIO — Core Motion Engine (GSAP 3 + ScrollTrigger + Lenis)
// Handles smooth scrolling, ScrollTrigger sync, adaptive navbar, and reduced motion.
// ============================================================================

let lenisInstance = null;
let tickerCallback = null;

export function isReducedMotion() {
  return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

export function isFinePointer() {
  return window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches;
}

export function getGsap() {
  return window.gsap || null;
}

export function getScrollTrigger() {
  return window.ScrollTrigger || null;
}

export function refreshScroll() {
  const ST = getScrollTrigger();
  if (ST) ST.refresh();
}

export function scrollToTarget(selector) {
  const el = typeof selector === 'string' ? document.querySelector(selector) : selector;
  if (!el) return;
  if (lenisInstance) {
    lenisInstance.scrollTo(el, { offset: -64, duration: 1.05 });
  } else {
    el.scrollIntoView({ behavior: isReducedMotion() ? 'auto' : 'smooth', block: 'start' });
  }
}

export function initMotionCore() {
  const gsap = getGsap();
  const ScrollTrigger = getScrollTrigger();
  if (gsap && ScrollTrigger) {
    gsap.registerPlugin(ScrollTrigger);
    ScrollTrigger.config({ ignoreMobileResize: true });
  }

  // Smooth scrolling via Lenis on desktop fine-pointer devices only when motion is allowed
  if (!isReducedMotion() && isFinePointer() && typeof window.Lenis === 'function' && gsap && ScrollTrigger) {
    lenisInstance = new window.Lenis({
      duration: 1.08,
      easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
      orientation: 'vertical',
      smoothWheel: true,
      wheelMultiplier: 0.95,
      touchMultiplier: 1.5
    });

    lenisInstance.on('scroll', ScrollTrigger.update);

    tickerCallback = (time) => {
      if (lenisInstance) lenisInstance.raf(time * 1000);
    };
    gsap.ticker.add(tickerCallback);
    gsap.ticker.lagSmoothing(0);
  }

  // Global top scroll progress hairline (compositor-only scaleX)
  const progBar = document.getElementById('progF');
  let ticking = false;
  const updateProgress = () => {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    const ratio = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
    if (progBar) progBar.style.transform = `scaleX(${ratio})`;

    const nav = document.getElementById('siteNav');
    if (nav) nav.classList.toggle('is-scrolled', window.scrollY > 28);
    ticking = false;
  };
  window.addEventListener('scroll', () => {
    if (!ticking) {
      requestAnimationFrame(updateProgress);
      ticking = true;
    }
  }, { passive: true });
  updateProgress();

  // Adaptive dark-surface navbar detection + active nav link indicators
  if (ScrollTrigger) {
    const nav = document.getElementById('siteNav');
    document.querySelectorAll('[data-dark-surface="true"]').forEach((sec) => {
      ScrollTrigger.create({
        trigger: sec,
        start: 'top 64px',
        end: 'bottom 64px',
        onEnter: () => nav && nav.setAttribute('data-nav-tone', 'dark'),
        onEnterBack: () => nav && nav.setAttribute('data-nav-tone', 'dark'),
        onLeave: () => nav && nav.removeAttribute('data-nav-tone'),
        onLeaveBack: () => nav && nav.removeAttribute('data-nav-tone')
      });
    });

    const navLinks = Array.from(document.querySelectorAll('[data-nav-sec]'));
    navLinks.forEach((link) => {
      const id = link.getAttribute('data-nav-sec');
      const sec = id ? document.getElementById(id) : null;
      if (!sec) return;
      ScrollTrigger.create({
        trigger: sec,
        start: 'top 42%',
        end: 'bottom 42%',
        onToggle: (self) => {
          if (self.isActive) {
            navLinks.forEach((l) => l.classList.toggle('is-current', l === link));
          }
        }
      });
    });
  }

  // Smooth anchor scrolling synced with Lenis
  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener('click', (e) => {
      const href = anchor.getAttribute('href');
      if (!href || href === '#') return;
      const target = document.querySelector(href);
      if (!target) return;
      e.preventDefault();
      if (document.body.classList.contains('nav-open')) {
        document.body.classList.remove('nav-open');
      }
      scrollToTarget(target);
    });
  });

  // Refresh ScrollTrigger cleanly after fonts/images settle
  window.addEventListener('load', () => refreshScroll(), { once: true });
}

export function setLenisPaused(paused) {
  if (!lenisInstance) return;
  if (paused) lenisInstance.stop();
  else lenisInstance.start();
}

export function cleanupMotion() {
  const gsap = getGsap();
  const ScrollTrigger = getScrollTrigger();
  if (tickerCallback && gsap) {
    gsap.ticker.remove(tickerCallback);
    tickerCallback = null;
  }
  if (lenisInstance) {
    lenisInstance.destroy();
    lenisInstance = null;
  }
  if (ScrollTrigger) {
    ScrollTrigger.getAll().forEach((st) => st.kill());
  }
}
