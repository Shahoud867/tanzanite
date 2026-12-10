// ============================================================================
// TANZANITE STUDIO v7 — Modular Cinematic Parallax Entrypoint
// Orchestrates Motion Core (GSAP + ScrollTrigger + Lenis), Multi-Layer Parallax,
// Scroll Storytelling Scenes, and Interactive Studio Controls.
// ============================================================================

import { cleanupMotion, initMotionCore } from './js/motion.js';
import { initParallaxLayers } from './js/parallax.js';
import { initScenes } from './js/scenes.js';
import {
  initBeforeAfter,
  initCursor,
  initSavedTheme,
  initVideoGovernor,
  registerGlobalHandlers
} from './js/interactions.js';

function bootstrap() {
  initSavedTheme();
  registerGlobalHandlers();
  initMotionCore();
  initParallaxLayers();
  initScenes();
  initCursor();
  initVideoGovernor();
  initBeforeAfter();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', bootstrap, { once: true });
} else {
  bootstrap();
}

window.addEventListener('beforeunload', () => cleanupMotion(), { once: true });
