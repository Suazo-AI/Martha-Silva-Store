// Touch-tablet rules from the mobile-native and review-animations skills, checked on the shipped CSS and HTML text.
// A desktop browser cannot prove the effect on a phone; these checks keep the declarations from regressing.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const read = path => readFileSync(new URL(path, import.meta.url), 'utf8');
const css = read('../app.css').replace(/\/\*[\s\S]*?\*\//g, '');
const pages = { 'index.html': read('../index.html'), 'etiqueta/index.html': read('../etiqueta/index.html') };

// Returns [selector, body, enclosing at-rule or ''] for every style rule, one level of nesting deep.
const rules = () => {
  const out = [];
  const walk = (text, context) => {
    let i = 0;
    while (i < text.length) {
      const open = text.indexOf('{', i);
      if (open < 0) break;
      const head = text.slice(i, open).trim();
      let depth = 1;
      let j = open + 1;
      for (; j < text.length && depth; j++) depth += text[j] === '{' ? 1 : text[j] === '}' ? -1 : 0;
      const body = text.slice(open + 1, j - 1);
      if (head.startsWith('@')) walk(body, head);
      else out.push([head, body, context]);
      i = j;
    }
  };
  walk(css, '');
  return out;
};
const all = rules();
const bodyOf = selector =>
  all
    .filter(
      ([s, , c]) =>
        !c &&
        s
          .split(',')
          .map(x => x.trim())
          .includes(selector),
    )
    .map(([, b]) => b)
    .join(';');

test('hover styles only apply to a real hover pointer', () => {
  const ungated = all.filter(([s, , c]) => /:hover/.test(s) && !/hover\s*:\s*hover/.test(c)).map(([s]) => s);
  assert.deepEqual(ungated, []);
});

test('root disables the grey tap flash, text inflation and pull-to-refresh', () => {
  assert.match(bodyOf('html'), /-webkit-tap-highlight-color:\s*transparent/);
  assert.match(bodyOf('html'), /-webkit-text-size-adjust:\s*100%/);
  assert.match(bodyOf('html'), /overscroll-behavior:\s*none/);
  assert.match(bodyOf('body'), /overscroll-behavior:\s*none/);
});

test('controls skip the double-tap delay and are not text-selectable', () => {
  const body = bodyOf('button');
  assert.match(body, /touch-action:\s*manipulation/);
  assert.match(body, /user-select:\s*none/);
  assert.match(bodyOf('summary'), /touch-action:\s*manipulation/);
  assert.match(bodyOf('a'), /touch-action:\s*manipulation/);
});

test('buttons give press feedback inside the 100-160ms window and drop it for reduced motion', () => {
  const active = all.find(([s, , c]) => !c && /button[^,]*:active/.test(s));
  assert.ok(active, 'missing button :active rule');
  assert.match(active[1], /scale\(0\.9[5-8]\)/);
  const transition = bodyOf('button').match(/transition:\s*transform\s+(\d+)ms\s+([\w-]+)/);
  assert.ok(transition, 'missing transform transition on button');
  assert.ok(+transition[1] >= 100 && +transition[1] <= 160, `${transition[1]}ms`);
  assert.notEqual(transition[2], 'ease-in');
  // The override must use the same selector; a less specific one loses to the base rule.
  const reduced = all.find(([s, , c]) => /prefers-reduced-motion/.test(c) && s === active[0]);
  assert.ok(reduced, `reduced-motion block must override "${active[0]}" with the same selector`);
  assert.match(reduced[1], /transform:\s*none/);
});

test('no transition or animation runs longer than 300ms or uses ease-in', () => {
  for (const [s, b, c] of all) {
    if (/reduced-motion/.test(c) || !/transition|animation/.test(b)) continue;
    for (const [, n, u] of b.matchAll(/(\d*\.?\d+)(ms|s)\b/g)) assert.ok((u === 's' ? n * 1000 : +n) <= 300, s);
    assert.doesNotMatch(b, /(^|[\s,:])ease-in([\s,;]|$)/, s);
  }
});

test('every 100vh height is followed by a dynamic-viewport value', () => {
  for (const [s, b] of all) {
    for (const prop of b.matchAll(/([\w-]+)\s*:\s*[^;]*100vh/g)) {
      assert.match(b, new RegExp(`${prop[1]}\\s*:[^;]*100dvh`), `${s} ${prop[1]}`);
    }
  }
});

test('form fields render at 16px or more so iOS does not zoom on focus', () => {
  assert.match(bodyOf('input'), /font-size:\s*max\(16px,\s*1em\)/);
  assert.match(bodyOf('select'), /font-size:\s*max\(16px,\s*1em\)/);
});

test('app.css keeps its own 44px touch target for ticket actions and summaries', () => {
  const ticket = all
    .filter(([s]) => s.includes('.ticket-actions button') || s.includes('.ticket-discount input'))
    .map(([, b]) => b)
    .join(';');
  assert.doesNotMatch(ticket, /min-height:\s*(?:[0-3]\d|4[0-3])px/);
  assert.match(bodyOf('summary'), /min-height:\s*44px/);
});

test('both pages set a light theme-color for the browser bar', () => {
  for (const [name, html] of Object.entries(pages)) {
    assert.match(html, /<meta name="theme-color" content="#f6f5f1">/, name);
  }
});
