// Hidden probe T2 (ablation 2026-12-04): resolves the CSS cascade for an enabled, pressed <button> and a plain <a>.
// Behavior only: any selector shape that wins the cascade passes; the exact fix is not prescribed.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import test from 'node:test';

const css = readFileSync(resolve('savia/web/app.css'), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');

const rules = () => {
  const out = [];
  let order = 0;
  const walk = (text, context) => {
    let i = 0;
    while (i < text.length) {
      const open = text.indexOf('{', i);
      if (open < 0) break;
      const head = text.slice(i, open).replace(/^[\s;]+/, '').trim();
      let depth = 1;
      let j = open + 1;
      for (; j < text.length && depth; j++) depth += text[j] === '{' ? 1 : text[j] === '}' ? -1 : 0;
      const body = text.slice(open + 1, j - 1);
      if (head.startsWith('@')) walk(body, context ? `${context} and ${head}` : head);
      else out.push({ selectors: head.split(',').map(s => s.trim()), body, context, order: order++ });
      i = j;
    }
  };
  walk(css, '');
  return out;
};

// Pseudo-classes true for an enabled button being pressed.
const TRUE_PSEUDO = new Set([':active', ':enabled', ':not(:disabled)', ':not([disabled])', ':is(:active)', ':where(:active)']);
const specificity = sel => {
  let b = 0;
  let c = 0;
  const rest = sel.replace(/:where\([^)]*\)/g, () => '').replace(/:not\(([^)]*)\)|:is\(([^)]*)\)/g, (_, x, y) => {
    const inner = specificity(x ?? y);
    b += inner[1];
    c += inner[2];
    return '';
  });
  b += (rest.match(/\.[\w-]+|\[[^\]]*\]|:(?!:)[\w-]+/g) || []).length;
  c += (rest.match(/(^|[\s>+~])[a-z][\w-]*/gi) || []).length;
  return [0, b, c];
};
// True when a compound selector matches <button> in the given state, with no classes, ids or combinators.
const matchesButton = (sel, pressed) => {
  if (/[\s>+~.#[]/.test(sel.replace(/\[disabled\]/g, ''))) return false;
  const m = sel.match(/^(button|\*)?((?::[\w-]+(?:\([^)]*\))?)*)$/);
  if (!m) return false;
  const pseudos = m[2].match(/:[\w-]+(?:\([^)]*\))?/g) || [];
  if (!m[1] && pseudos.length === 0) return false;
  return pseudos.every(p => TRUE_PSEUDO.has(p) && (pressed || p !== ':active' && p !== ':is(:active)' && p !== ':where(:active)'));
};
// Unrelated media queries are assumed to match the tablet; only the motion preference is decided here.
const applies = (context, reduced) => {
  if (/prefers-reduced-motion:\s*reduce/.test(context)) return reduced;
  if (/prefers-reduced-motion:\s*no-preference/.test(context)) return !reduced;
  return true;
};
const decl = (body, prop) => {
  const m = [...body.matchAll(new RegExp(`(?:^|[;{\\s])${prop}\\s*:\\s*([^;]+)`, 'g'))].pop();
  return m ? { value: m[1].replace(/!important/, '').trim(), important: /!important/.test(m[1]) } : null;
};
const later = (a, b) => {
  for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return a[i] > b[i];
  return false;
};
const winning = (prop, match, reduced) => {
  let best = null;
  for (const r of rules()) {
    if (!applies(r.context, reduced)) continue;
    const d = decl(r.body, prop);
    if (!d) continue;
    for (const s of r.selectors) {
      if (!match(s)) continue;
      const key = [d.important ? 1 : 0, ...specificity(s), r.order];
      if (!best || later(key, best.key)) best = { key, value: d.value, sel: s };
    }
  }
  return best;
};

test('probe T2: reduced motion removes the press scale on an enabled button', () => {
  const won = winning('transform', s => matchesButton(s, true), true);
  assert.ok(!won || !/scale|translate|rotate|matrix/.test(won.value), `winner under reduced motion: ${won?.sel} { transform: ${won?.value} }`);
});

test('probe T2: without reduced motion a pressed button still gives press feedback', () => {
  const won = winning('transform', s => matchesButton(s, true), false);
  assert.ok(won && /scale/.test(won.value), `winner without reduced motion: ${won?.sel} { transform: ${won?.value} }`);
});

test('probe T2: links get touch-action manipulation', () => {
  const won = winning('touch-action', s => /^(a|\*|a\[href\]|:any-link|a:any-link|a:link)$/.test(s), false);
  assert.ok(won && /manipulation/.test(won.value), `links: ${won?.sel} { touch-action: ${won?.value} }`);
});
