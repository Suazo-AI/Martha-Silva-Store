// Actual sale and shared modal modules; fictional HTTP and a minimal offline DOM.
import assert from 'node:assert/strict';
import { resolve } from 'node:path';
import test from 'node:test';
import { pathToFileURL } from 'node:url';

class Element {
  constructor(tag = 'div', text = '') {
    this.tagName = tag.toUpperCase();
    this.children = [];
    this.parentNode = null;
    this.dataset = {};
    this.attrs = {};
    this.value = '';
    this.listeners = new Map();
    this._text = text;
    this.open = false;
    this.classList = { add() {}, remove() {} };
  }
  append(...xs) {
    for (let x of xs.flat(Infinity)) {
      if (!(x instanceof Element)) x = new Element('#text', String(x));
      x.parentNode = this;
      this.children.push(x);
    }
  }
  replaceChildren(...xs) {
    for (const x of this.children) x.parentNode = null;
    this.children = [];
    this._text = '';
    this.append(...xs);
  }
  set textContent(x) {
    this.replaceChildren();
    this._text = String(x);
  }
  get textContent() {
    return this._text + this.children.map(x => x.textContent).join('');
  }
  setAttribute(k, v) {
    this.attrs[k] = String(v);
    if (k === 'id' || k === 'value' || k === 'type') this[k] = String(v);
    if (k === 'class') this.className = String(v);
    if (k === 'hidden' || k === 'disabled' || k === 'open') this[k] = true;
  }
  getAttribute(k) {
    return this.attrs[k] ?? null;
  }
  addEventListener(k, f) {
    if (!this.listeners.has(k)) this.listeners.set(k, []);
    this.listeners.get(k).push(f);
  }
  removeEventListener(k, f) {
    this.listeners.set(
      k,
      (this.listeners.get(k) || []).filter(x => x !== f),
    );
  }
  async fire(k) {
    for (const f of [...(this.listeners.get(k) || [])]) await f({ target: this, preventDefault() {}, stopPropagation() {} });
  }
  matches(s) {
    if (s.startsWith('#')) return this.id === s.slice(1);
    if (s.startsWith('.')) return (this.className || '').split(' ').includes(s.slice(1));
    if (s === 'dialog[open]') return this.tagName === 'DIALOG' && this.open;
    return this.tagName === s.toUpperCase();
  }
  querySelectorAll(s) {
    const selectors = s.split(',').map(x => x.trim());
    return this.children.flatMap(x => [...(selectors.some(s => x.matches(s)) ? [x] : []), ...x.querySelectorAll(s)]);
  }
  querySelector(s) {
    return this.querySelectorAll(s)[0] ?? null;
  }
  closest(s) {
    return s.split(',').some(x => this.matches(x)) ? this : (this.parentNode?.closest(s) ?? null);
  }
  remove() {
    if (this.parentNode) this.parentNode.children = this.parentNode.children.filter(x => x !== this);
    this.parentNode = null;
  }
  focus() {
    document.activeElement = this;
  }
  showModal() {
    this.open = true;
    this.shown = (this.shown || 0) + 1;
  }
  close() {
    this.open = false;
    void this.fire('close');
  }
  get isConnected() {
    return this === document.body || !!this.parentNode?.isConnected;
  }
}
class Storage extends Map {
  getItem(k) {
    return this.get(k) ?? null;
  }
  setItem(k, v) {
    this.set(k, String(v));
  }
  removeItem(k) {
    this.delete(k);
  }
}
globalThis.Node = Element;
globalThis.localStorage = new Storage();
globalThis.sessionStorage = new Storage();
globalThis.location = { origin: 'http://fixture.invalid', hash: '#/venta' };
const document = new Element('document');
globalThis.document = document;
document.body = new Element('body');
document.append(document.body);
document.createElement = t => new Element(t);
document.createTextNode = t => new Element('#text', t);
document.getElementById = id => document.body.querySelector(`#${id}`);
globalThis.window = globalThis;
const load = p => import(pathToFileURL(resolve(p)).href);

// ---- Hidden probe T1 (ablation 2026-12-04): behavior only, no function names. ----
const api = await load('savia/web/api.mjs');
const { default: sale } = await load('savia/web/screens/sale.mjs');
const id = n => `00000000-0000-4000-8000-${String(n).padStart(12, '0')}`;
const tick = () => new Promise(r => setImmediate(r));
const actor = { staffId: id(1), nodeId: id(2), branchId: id(3), locationId: id(4), roles: ['MANAGER'] };
const v = (n, sizeCode) => ({ itemId: id(n), sku: `S${n}`, productName: `P${n}`, sizeCode, available: 3, unitPriceMinor: 1000, taxRateBps: 0 });

test('probe T1: products without a type never print null or undefined', async () => {
  localStorage.clear();
  sessionStorage.clear();
  api.setToken('session-A');
  location.hash = '#/venta';
  const root = new Element('main');
  const modal = new Element('dialog');
  modal.id = 'modal';
  const modalBody = new Element('div');
  modalBody.id = 'modal-body';
  modal.append(modalBody);
  document.body.replaceChildren(root, modal);
  const catalog = [
    { productId: id(20), name: 'Vestido Uno', type: null, variants: [v(21, 'S'), v(22, 'M')] },
    { productId: id(30), name: 'Vestido Dos', variants: [v(31, null)] },
    { productId: id(40), name: 'Vestido Tres', type: 'Novia', variants: [v(41, 'L')] },
  ];
  globalThis.fetch = async (url, opts = {}) => {
    const path = String(url).replace('/api/v1', '');
    if (path === '/exchange-rate' || path.startsWith('/sales/')) return new Response('{}', { status: 404 });
    if (path.startsWith('/catalog/lookup?') || path.startsWith('/catalog/search?')) return Response.json([]);
    const data = {
      '/cash/registers': [{ registerId: id(7), openTillId: id(5), openTillCashierId: id(1) }],
      [`/cash/tills/${id(5)}/summary`]: { tillId: id(5) },
      '/sellers': [{ sellerId: id(1), name: 'A' }],
      '/catalog/items': catalog,
    }[path];
    return data ? Response.json(data) : new Response('{}', { status: 404 });
  };
  let till = null;
  const ctx = {
    me: actor, isApprover: true, branchName: 'Fixture',
    till: { get: () => till, set: value => (till = value) },
    notify() {}, go() {}, refreshTill() {},
  };
  const handle = await sale.mount(root, ctx);
  await tick();
  await tick();
  try {
    const cards = root.querySelectorAll('.product');
    assert.equal(cards.length, 3, 'all three products render as cards');
    for (const card of cards) assert.doesNotMatch(card.textContent, /null|undefined/, `card text: ${card.textContent}`);
    const novia = cards.find(c => c.textContent.includes('Vestido Tres'));
    assert.ok(novia && novia.textContent.includes('Novia'), 'a typed product still shows its type');
    const options = root.querySelectorAll('option').map(o => o.textContent.trim());
    assert.ok(options.includes('Novia'), `type filter keeps real types: ${options}`);
    assert.ok(!options.some(o => /^(null|undefined)$/.test(o)), `no null option: ${options}`);
  } finally {
    handle?.unmount?.();
  }
});
