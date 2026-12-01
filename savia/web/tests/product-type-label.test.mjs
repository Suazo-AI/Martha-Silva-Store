import assert from 'node:assert/strict';
import test from 'node:test';
import * as logic from '../screens/sale-logic.mjs';

const sizes = [{ sizeCode: 'S' }, { sizeCode: 'M' }, { sizeCode: null }];

test('product card label omits a missing type instead of printing null', () => {
  assert.equal(typeof logic.productCardLabel, 'function');
  assert.equal(logic.productCardLabel({ type: null }, sizes), 'Tallas S, M, única');
  assert.equal(logic.productCardLabel({}, sizes), 'Tallas S, M, única');
  assert.equal(logic.productCardLabel({ type: 'Novia' }, sizes), 'Novia · Tallas S, M, única');
});

test('type filter lists only real types, sorted and unique', () => {
  assert.equal(typeof logic.catalogTypes, 'function');
  const catalog = [{ type: 'Novia' }, { type: null }, { type: 'Calzado' }, { type: 'Novia' }, {}];
  assert.deepEqual(logic.catalogTypes(catalog), ['Calzado', 'Novia']);
});
