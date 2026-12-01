// Read-only page audit against the installed mobile-native and review-animations skills.
// Paste into a browser console or preview_evaluate after the screen has rendered.
(async () => {
  await new Promise(r => setTimeout(r, 1200));
  const meta = n => [...document.querySelectorAll(`meta[name="${n}"]`)].map(m => (m.media ? `${m.media} ` : '') + m.content);
  const html = getComputedStyle(document.documentElement);
  const body = getComputedStyle(document.body);
  const rules = [];
  const walk = (list, media) => {
    for (const r of list) {
      if (r.cssRules && r.media) walk(r.cssRules, media.concat(r.media.mediaText));
      else if (r.cssRules && r.conditionText !== undefined) walk(r.cssRules, media.concat(r.conditionText));
      else if (r.selectorText) rules.push({ sel: r.selectorText, style: r.style, media, sheet: (r.parentStyleSheet?.href || 'inline').split('/').pop() });
    }
  };
  for (const s of document.styleSheets) { try { walk(s.cssRules, []); } catch { /* cross-origin sheet */ } }
  const hoverGated = m => m.some(x => /hover\s*:\s*hover/.test(x));
  const motion = [];
  for (const r of rules) {
    const v = ['transition', 'animation', 'transition-duration', 'transition-timing-function']
      .map(p => r.style.getPropertyValue(p)).filter(Boolean).join(' | ');
    if (!v) continue;
    const ms = [...v.matchAll(/(\d*\.?\d+)(ms|s)\b/g)].map(m => (m[2] === 's' ? +m[1] * 1000 : +m[1]));
    motion.push({ s: `${r.sheet} ${r.sel.slice(0, 50)}: ${v.slice(0, 80)}`, max: Math.max(0, ...ms), easeIn: /(^|[\s,])ease-in([\s,]|$)/.test(v), reduced: r.media.some(x => /reduced-motion/.test(x)) });
  }
  const visible = e => e.getClientRects().length > 0;
  const inputs = [...document.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio]), select, textarea')].filter(visible);
  const tappables = [...document.querySelectorAll('button, [role=button], a[href], summary')].filter(visible);
  const label = e => (e.id || e.textContent.trim() || e.getAttribute('aria-label') || e.tagName).slice(0, 24);
  const under44 = tappables.map(b => { const r = b.getBoundingClientRect(); return [label(b), Math.round(r.width), Math.round(r.height)]; })
    .filter(([, w, h]) => w > 0 && (w < 44 || h < 44));
  return {
    url: location.href, viewport: `${innerWidth}x${innerHeight}`,
    meta: { viewport: meta('viewport'), themeColor: meta('theme-color') },
    root: { tapHighlight: html.webkitTapHighlightColor, textSizeAdjust: html.webkitTextSizeAdjust || html.textSizeAdjust || '', overscroll: `${html.overscrollBehaviorY}/${body.overscrollBehaviorY}` },
    hover: { ungated: rules.filter(r => /:hover/.test(r.sel) && !hoverGated(r.media)).map(r => `${r.sheet}: ${r.sel.slice(0, 60)}`) },
    motion: { rules: motion.length, over300ms: motion.filter(m => m.max > 300 && !m.reduced).map(m => m.s), easeIn: motion.filter(m => m.easeIn).map(m => m.s), reducedMotionRules: motion.filter(m => m.reduced).length },
    press: { activeRules: rules.filter(r => /:active/.test(r.sel)).map(r => r.sel.slice(0, 60)) },
    vh: { bare100vh: rules.filter(r => /100vh/.test(r.style.cssText) && !/dvh|svh/.test(r.style.cssText)).map(r => `${r.sheet}: ${r.sel.slice(0, 40)}`) },
    inputs: { visible: inputs.length, under16px: inputs.map(e => [label(e), parseFloat(getComputedStyle(e).fontSize)]).filter(([, f]) => f < 16) },
    tappables: {
      visible: tappables.length,
      touchActionManipulation: tappables.filter(b => getComputedStyle(b).touchAction === 'manipulation').length,
      controlsSelectable: tappables.filter(b => b.tagName !== 'A' && getComputedStyle(b).userSelect !== 'none').length,
      under44px: under44,
    },
  };
})()
