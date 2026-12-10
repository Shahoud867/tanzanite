// ============================================================================
// TANZANITE STUDIO — Multi-Layer Parallax & Pointer Depth Engine
// 3-plane scroll depth (background, midground, foreground) + subtle 3D pointer tilt.
// Automatically adapts via gsap.matchMedia() and disables on reduced motion / touch.
// ============================================================================

import { getGsap, getScrollTrigger, isFinePointer, isReducedMotion } from './motion.js';

export function initParallaxLayers() {
  const gsap = getGsap();
  const ScrollTrigger = getScrollTrigger();
  if (!gsap || !ScrollTrigger || isReducedMotion()) return;

  const mm = gsap.matchMedia();

  // Desktop: Full multi-plane parallax ratios
  mm.add('(min-width: 1024px)', () => {
    bindScrollParallax(gsap, 1.0);
  });

  // Tablet: Calibrated gentler parallax ratios
  mm.add('(min-width: 768px) and (max-width: 1023px)', () => {
    bindScrollParallax(gsap, 0.45);
  });

  // Subtle pointer-responsive 3D depth on the Hero film stage (desktop fine-pointer only)
  if (isFinePointer()) {
    initHeroPointerParallax(gsap);
  }
}

function bindScrollParallax(gsap, factor) {
  const elements = document.querySelectorAll('[data-parallax-y], [data-parallax-x], [data-parallax-scale]');
  elements.forEach((el) => {
    const py = parseFloat(el.getAttribute('data-parallax-y') || '0') * factor;
    const px = parseFloat(el.getAttribute('data-parallax-x') || '0') * factor;
    const pScale = parseFloat(el.getAttribute('data-parallax-scale') || '0');
    const triggerEl = el.closest('section') || el.parentElement || el;

    const isHeroChild = Boolean(el.closest('.hero-scene'));
    const fromVars = {};
    const toVars = {
      ease: 'none',
      scrollTrigger: {
        trigger: triggerEl,
        start: isHeroChild ? 'top top' : 'top bottom',
        end: isHeroChild ? 'bottom top' : 'bottom top',
        scrub: 0.65
      }
    };

    if (py !== 0) {
      if (isHeroChild) {
        toVars.y = py;
      } else {
        fromVars.y = -py * 0.55;
        toVars.y = py * 0.55;
      }
    }
    if (px !== 0) {
      if (isHeroChild) {
        toVars.x = px;
      } else {
        fromVars.x = -px * 0.45;
        toVars.x = px * 0.45;
      }
    }
    if (pScale > 0) {
      toVars.scale = pScale;
    }

    if (Object.keys(fromVars).length > 0) {
      gsap.fromTo(el, fromVars, toVars);
    } else {
      gsap.to(el, toVars);
    }
  });
}

function initHeroPointerParallax(gsap) {
  const hero = document.getElementById('top');
  const stage = document.getElementById('heroVisualStage');
  if (!hero || !stage) return;

  const layers = Array.from(stage.querySelectorAll('[data-pointer-depth]')).map((el) => ({
    el,
    depth: parseFloat(el.getAttribute('data-pointer-depth') || '12'),
    qx: gsap.quickTo(el, 'xPercent', { duration: 0.65, ease: 'power3.out' }),
    qy: gsap.quickTo(el, 'yPercent', { duration: 0.65, ease: 'power3.out' })
  }));

  const qRotY = gsap.quickTo(stage, 'rotateY', { duration: 0.8, ease: 'power3.out' });
  const qRotX = gsap.quickTo(stage, 'rotateX', { duration: 0.8, ease: 'power3.out' });

  let heroVisible = true;
  const obs = new IntersectionObserver((entries) => {
    heroVisible = entries.some((e) => e.isIntersecting);
  }, { threshold: 0.05 });
  obs.observe(hero);

  hero.addEventListener('pointermove', (e) => {
    if (!heroVisible || window.innerWidth < 1024) return;
    const rect = hero.getBoundingClientRect();
    const nx = ((e.clientX - rect.left) / rect.width) - 0.5;
    const ny = ((e.clientY - rect.top) / rect.height) - 0.5;

    qRotY(nx * 5.5);
    qRotX(-ny * 4.5);

    layers.forEach(({ depth, qx, qy }) => {
      qx(nx * depth * 0.35);
      qy(ny * depth * 0.35);
    });
  }, { passive: true });

  hero.addEventListener('pointerleave', () => {
    qRotY(0);
    qRotX(0);
    layers.forEach(({ qx, qy }) => {
      qx(0);
      qy(0);
    });
  }, { passive: true });
}
