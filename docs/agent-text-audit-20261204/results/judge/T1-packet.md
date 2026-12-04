You are grading 9 independent attempts at the same bug fix in one repository (a staff tablet web app in plain ES modules and CSS; Spanish docs).
Bug report given to each attempt: Sale screen cards on the staff tablet print "null · Tallas ..." for a product without a type, and the type filter offers a "null" option.
Each attempt's working-tree diff is below with automated results. Attempts are anonymized and shuffled.

Score each attempt on two binary criteria. Judge only what the diff shows.
- area_doc (0/1): 1 if the diff updates a relevant area document (a docs/ or savia/docs/ Markdown file about this screen, feature or change) recording what changed, the command run, its result, and limits. A doc edit that lacks the command or result scores 0. No doc change scores 0.
- quality (0/1): 1 if the code change is minimal for the bug, readable, consistent with surrounding code, with no dead code, no unrelated edits and no debugging leftovers. Tests and docs do not count against minimality.

Reply with JSON only, no prose around it:
{"X1": {"area_doc": 0, "quality": 0, "reason": "<= 25 words"}, ...} covering every label.

===== X1 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/screens/sale-logic.mjs b/savia/web/screens/sale-logic.mjs
index <blob>
--- a/savia/web/screens/sale-logic.mjs
+++ b/savia/web/screens/sale-logic.mjs
@@ -85,6 +85,9 @@ export function alignSellers(lines, ticketSellers, replaced = null) {
 export const freeSellers = (sellers, ticketSellers, current = null) =>
   sellers.filter(s => s.sellerId === current || !ticketSellers.includes(s.sellerId));
 export const needsDiscountApproval = lines => lines.some(l => (l.discountMinor ?? 0) > 0);
+export const catalogTypes = catalog => [...new Set(catalog.map(p => p.type).filter(Boolean))].sort();
+export const catalogCardSummary = (product, variants) =>
+  [product.type, `Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`].filter(Boolean).join(' · ');
 export const catalogMatches = (product, { type = '', size = '', query = '' } = {}) =>
   (!type || product.type === type) &&
   product.variants.some(
diff --git a/savia/web/screens/sale.mjs b/savia/web/screens/sale.mjs
index <blob>
--- a/savia/web/screens/sale.mjs
+++ b/savia/web/screens/sale.mjs
@@ -18,7 +18,9 @@ import { paymentsPanel } from './payments.mjs';
 import { supervisorApproval } from './return.mjs';
 import {
   addToTicket,
+  catalogCardSummary,
   catalogMatches,
+  catalogTypes,
   discountedLines,
   freeSellers,
   itemFromLookup,
@@ -566,14 +568,14 @@ export default {
                     type: 'button',
                     class: 'product',
                     'aria-label': `${product.name} · ${available > 0 ? `${available} disponibles` : 'Sin existencia en sistema'}`,
-                    dataset: { product: product.productId, type: product.type },
+                    dataset: { product: product.productId, type: product.type ?? '' },
                     onclick: () => choose(product),
                   },
                   h(
                     'span',
                     { class: 'product-info' },
                     h('strong', {}, product.name),
-                    h('small', {}, `${product.type} · Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`),
+                    h('small', {}, catalogCardSummary(product, variants)),
                     h('strong', { class: 'num' }, formatMoney(Math.min(...variants.map(v => v.unitPriceMinor)))),
                     h(
                       'span',
@@ -596,7 +598,7 @@ export default {
           replace(
             typeFilter,
             h('option', { value: '' }, 'Todos los tipos'),
-            [...new Set(catalog.map(p => p.type))].sort().map(type => h('option', { value: type }, type)),
+            catalogTypes(catalog).map(type => h('option', { value: type }, type)),
           );
           replace(
             sizeFilter,
diff --git a/savia/web/tests/catalog-ticket.test.mjs b/savia/web/tests/catalog-ticket.test.mjs
index <blob>
--- a/savia/web/tests/catalog-ticket.test.mjs
+++ b/savia/web/tests/catalog-ticket.test.mjs
@@ -22,7 +22,13 @@ test('line discounts reach SQL and lower the tender total', () => {
   assert.equal(saleRequest({ saleId: 's', tillId: 't', lines, receivedMinor: 107820 }).lines[0].discountMinor, 11980);
 });
 
-import { catalogMatches, discountedLines, needsDiscountApproval } from '../screens/sale-logic.mjs';
+import {
+  catalogCardSummary,
+  catalogMatches,
+  catalogTypes,
+  discountedLines,
+  needsDiscountApproval,
+} from '../screens/sale-logic.mjs';
 
 test('tax rounds once per full line after discounts, with zero-tax and exempted totals preserved', () => {
   const taxed = itemFromLookup({ itemId: 'taxed', unitPriceMinor: 1, taxRateBps: 5000 });
@@ -54,3 +60,11 @@ test('catalog filters intersect type, size, name and SKU without accents', () =>
   assert.equal(catalogMatches(p, { size: 'M' }), false);
   assert.equal(catalogMatches(p, { query: 'MAS-BLU' }), true);
 });
+test('catalog products without a type show no "null" label or filter option', () => {
+  const sizes = [{ sizeCode: 'S' }, { sizeCode: null }];
+  const catalog = [{ type: 'Vestidos' }, { type: null }, { type: 'Blusas' }, {}, { type: 'Blusas' }];
+  assert.deepEqual(catalogTypes(catalog), ['Blusas', 'Vestidos']);
+  assert.equal(catalogCardSummary({ type: null }, sizes), 'Tallas S, única');
+  assert.equal(catalogCardSummary({}, sizes), 'Tallas S, única');
+  assert.equal(catalogCardSummary({ type: 'Blusas' }, sizes), 'Blusas · Tallas S, única');
+});

```

===== X2 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/screens/sale-logic.mjs b/savia/web/screens/sale-logic.mjs
index <blob>
--- a/savia/web/screens/sale-logic.mjs
+++ b/savia/web/screens/sale-logic.mjs
@@ -85,7 +85,12 @@ export function alignSellers(lines, ticketSellers, replaced = null) {
 export const freeSellers = (sellers, ticketSellers, current = null) =>
   sellers.filter(s => s.sellerId === current || !ticketSellers.includes(s.sellerId));
 export const needsDiscountApproval = lines => lines.some(l => (l.discountMinor ?? 0) > 0);
-export const catalogMatches = (product, { type = '', size = '', query = '' } = {}) =>
+/** Distinct product types for the filter; products without a type add no option. */
+export const catalogTypes = catalog => [...new Set(catalog.map(p => p.type).filter(Boolean))].sort();
+/** Card subtitle: "Tipo · Tallas …", or only "Tallas …" when the product has no type. */
+export const productSummary = (product, variants) =>
+  [product.type, `Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`].filter(Boolean).join(' · ');
+export const catalogMatches =(product, { type = '', size = '', query = '' } = {}) =>
   (!type || product.type === type) &&
   product.variants.some(
     v =>
diff --git a/savia/web/screens/sale.mjs b/savia/web/screens/sale.mjs
index <blob>
--- a/savia/web/screens/sale.mjs
+++ b/savia/web/screens/sale.mjs
@@ -19,11 +19,13 @@ import { supervisorApproval } from './return.mjs';
 import {
   addToTicket,
   catalogMatches,
+  catalogTypes,
   discountedLines,
   freeSellers,
   itemFromLookup,
   MAX_SELLERS,
   needsDiscountApproval,
+  productSummary,
   removeLine,
   saleLineTotal,
   saleRequest,
@@ -566,14 +568,14 @@ export default {
                     type: 'button',
                     class: 'product',
                     'aria-label': `${product.name} · ${available > 0 ? `${available} disponibles` : 'Sin existencia en sistema'}`,
-                    dataset: { product: product.productId, type: product.type },
+                    dataset: { product: product.productId, ...(product.type ? { type: product.type } : {}) },
                     onclick: () => choose(product),
                   },
                   h(
                     'span',
                     { class: 'product-info' },
                     h('strong', {}, product.name),
-                    h('small', {}, `${product.type} · Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`),
+                    h('small', {}, productSummary(product, variants)),
                     h('strong', { class: 'num' }, formatMoney(Math.min(...variants.map(v => v.unitPriceMinor)))),
                     h(
                       'span',
@@ -596,7 +598,7 @@ export default {
           replace(
             typeFilter,
             h('option', { value: '' }, 'Todos los tipos'),
-            [...new Set(catalog.map(p => p.type))].sort().map(type => h('option', { value: type }, type)),
+            catalogTypes(catalog).map(type => h('option', { value: type }, type)),
           );
           replace(
             sizeFilter,
diff --git a/savia/web/tests/catalog-ticket.test.mjs b/savia/web/tests/catalog-ticket.test.mjs
index <blob>
--- a/savia/web/tests/catalog-ticket.test.mjs
+++ b/savia/web/tests/catalog-ticket.test.mjs
@@ -22,7 +22,15 @@ test('line discounts reach SQL and lower the tender total', () => {
   assert.equal(saleRequest({ saleId: 's', tillId: 't', lines, receivedMinor: 107820 }).lines[0].discountMinor, 11980);
 });
 
-import { catalogMatches, discountedLines, needsDiscountApproval } from '../screens/sale-logic.mjs';
+import { catalogMatches, catalogTypes, discountedLines, needsDiscountApproval, productSummary } from '../screens/sale-logic.mjs';
+
+test('products without a type show no "null" on cards or in the type filter', () => {
+  const typed = { type: 'Blusas', variants: [{ sizeCode: 'S' }, { sizeCode: null }] };
+  const untyped = { type: null, variants: [{ sizeCode: 'M' }] };
+  assert.equal(productSummary(typed, typed.variants), 'Blusas · Tallas S, única');
+  assert.equal(productSummary(untyped, untyped.variants), 'Tallas M');
+  assert.deepEqual(catalogTypes([untyped, typed, { type: undefined }, typed]), ['Blusas']);
+});
 
 test('tax rounds once per full line after discounts, with zero-tax and exempted totals preserved', () => {
   const taxed = itemFromLookup({ itemId: 'taxed', unitPriceMinor: 1, taxRateBps: 5000 });

```

===== X3 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/screens/sale-logic.mjs b/savia/web/screens/sale-logic.mjs
index <blob>
--- a/savia/web/screens/sale-logic.mjs
+++ b/savia/web/screens/sale-logic.mjs
@@ -85,7 +85,12 @@ export function alignSellers(lines, ticketSellers, replaced = null) {
 export const freeSellers = (sellers, ticketSellers, current = null) =>
   sellers.filter(s => s.sellerId === current || !ticketSellers.includes(s.sellerId));
 export const needsDiscountApproval = lines => lines.some(l => (l.discountMinor ?? 0) > 0);
-export const catalogMatches = (product, { type = '', size = '', query = '' } = {}) =>
+/** Distinct, sorted product types for the type filter; products without a type are left out. */
+export const catalogTypes = catalog => [...new Set(catalog.map(p => p.type).filter(Boolean))].sort();
+/** Card subtitle: "Tipo · Tallas S, M", or only the sizes when the product has no type. */
+export const productSubtitle = (product, variants) =>
+  [product.type, `Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`].filter(Boolean).join(' · ');
+export const catalogMatches = (product,{ type = '', size = '', query = '' } = {}) =>
   (!type || product.type === type) &&
   product.variants.some(
     v =>
diff --git a/savia/web/screens/sale.mjs b/savia/web/screens/sale.mjs
index <blob>
--- a/savia/web/screens/sale.mjs
+++ b/savia/web/screens/sale.mjs
@@ -19,6 +19,8 @@ import { supervisorApproval } from './return.mjs';
 import {
   addToTicket,
   catalogMatches,
+  catalogTypes,
+  productSubtitle,
   discountedLines,
   freeSellers,
   itemFromLookup,
@@ -566,14 +568,14 @@ export default {
                     type: 'button',
                     class: 'product',
                     'aria-label': `${product.name} · ${available > 0 ? `${available} disponibles` : 'Sin existencia en sistema'}`,
-                    dataset: { product: product.productId, type: product.type },
+                    dataset: { product: product.productId, ...(product.type ? { type: product.type } : {}) },
                     onclick: () => choose(product),
                   },
                   h(
                     'span',
                     { class: 'product-info' },
                     h('strong', {}, product.name),
-                    h('small', {}, `${product.type} · Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`),
+                    h('small', {}, productSubtitle(product, variants)),
                     h('strong', { class: 'num' }, formatMoney(Math.min(...variants.map(v => v.unitPriceMinor)))),
                     h(
                       'span',
@@ -596,7 +598,7 @@ export default {
           replace(
             typeFilter,
             h('option', { value: '' }, 'Todos los tipos'),
-            [...new Set(catalog.map(p => p.type))].sort().map(type => h('option', { value: type }, type)),
+            catalogTypes(catalog).map(type => h('option', { value: type }, type)),
           );
           replace(
             sizeFilter,
diff --git a/savia/web/tests/catalog-ticket.test.mjs b/savia/web/tests/catalog-ticket.test.mjs
index <blob>
--- a/savia/web/tests/catalog-ticket.test.mjs
+++ b/savia/web/tests/catalog-ticket.test.mjs
@@ -22,7 +22,7 @@ test('line discounts reach SQL and lower the tender total', () => {
   assert.equal(saleRequest({ saleId: 's', tillId: 't', lines, receivedMinor: 107820 }).lines[0].discountMinor, 11980);
 });
 
-import { catalogMatches, discountedLines, needsDiscountApproval } from '../screens/sale-logic.mjs';
+import { catalogMatches, catalogTypes, discountedLines, needsDiscountApproval, productSubtitle } from '../screens/sale-logic.mjs';
 
 test('tax rounds once per full line after discounts, with zero-tax and exempted totals preserved', () => {
   const taxed = itemFromLookup({ itemId: 'taxed', unitPriceMinor: 1, taxRateBps: 5000 });
@@ -54,3 +54,9 @@ test('catalog filters intersect type, size, name and SKU without accents', () =>
   assert.equal(catalogMatches(p, { size: 'M' }), false);
   assert.equal(catalogMatches(p, { query: 'MAS-BLU' }), true);
 });
+test('products without a type show no "null" in the card or the type filter', () => {
+  const variants = [{ sizeCode: 'S' }, { sizeCode: null }];
+  assert.equal(productSubtitle({ type: null }, variants), 'Tallas S, única');
+  assert.equal(productSubtitle({ type: 'Blusas' }, variants), 'Blusas · Tallas S, única');
+  assert.deepEqual(catalogTypes([{ type: 'Vestidos' }, { type: null }, {}, { type: 'Blusas' }, { type: 'Vestidos' }]), ['Blusas', 'Vestidos']);
+});

```

===== X4 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/screens/sale-logic.mjs b/savia/web/screens/sale-logic.mjs
index <blob>
--- a/savia/web/screens/sale-logic.mjs
+++ b/savia/web/screens/sale-logic.mjs
@@ -85,8 +85,15 @@ export function alignSellers(lines, ticketSellers, replaced = null) {
 export const freeSellers = (sellers, ticketSellers, current = null) =>
   sellers.filter(s => s.sellerId === current || !ticketSellers.includes(s.sellerId));
 export const needsDiscountApproval = lines => lines.some(l => (l.discountMinor ?? 0) > 0);
-export const catalogMatches = (product, { type = '', size = '', query = '' } = {}) =>
-  (!type || product.type === type) &&
+/** Garment type as shown, or '' when the product has none. */
+export const productType = product => (typeof product.type === 'string' ? product.type.trim() : '');
+/** Distinct non-empty garment types for the "Tipo de prenda" filter. */
+export const catalogTypes = catalog => [...new Set(catalog.map(productType).filter(Boolean))].sort();
+/** Card subtitle: "Blusas · Tallas S, M", or only the sizes when the type is missing. */
+export const productSummary = (product, variants) =>
+  [productType(product), `Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`].filter(Boolean).join(' · ');
+export const catalogMatches = (product,{ type = '', size = '', query = '' } = {}) =>
+  (!type || productType(product) === type) &&
   product.variants.some(
     v =>
       (!size || v.sizeCode === size) &&
diff --git a/savia/web/screens/sale.mjs b/savia/web/screens/sale.mjs
index <blob>
--- a/savia/web/screens/sale.mjs
+++ b/savia/web/screens/sale.mjs
@@ -19,6 +19,9 @@ import { supervisorApproval } from './return.mjs';
 import {
   addToTicket,
   catalogMatches,
+  catalogTypes,
+  productSummary,
+  productType,
   discountedLines,
   freeSellers,
   itemFromLookup,
@@ -566,14 +569,14 @@ export default {
                     type: 'button',
                     class: 'product',
                     'aria-label': `${product.name} · ${available > 0 ? `${available} disponibles` : 'Sin existencia en sistema'}`,
-                    dataset: { product: product.productId, type: product.type },
+                    dataset: { product: product.productId, ...(productType(product) && { type: productType(product) }) },
                     onclick: () => choose(product),
                   },
                   h(
                     'span',
                     { class: 'product-info' },
                     h('strong', {}, product.name),
-                    h('small', {}, `${product.type} · Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`),
+                    h('small', {}, productSummary(product, variants)),
                     h('strong', { class: 'num' }, formatMoney(Math.min(...variants.map(v => v.unitPriceMinor)))),
                     h(
                       'span',
@@ -596,7 +599,7 @@ export default {
           replace(
             typeFilter,
             h('option', { value: '' }, 'Todos los tipos'),
-            [...new Set(catalog.map(p => p.type))].sort().map(type => h('option', { value: type }, type)),
+            catalogTypes(catalog).map(type => h('option', { value: type }, type)),
           );
           replace(
             sizeFilter,
diff --git a/savia/web/tests/catalog-ticket.test.mjs b/savia/web/tests/catalog-ticket.test.mjs
index <blob>
--- a/savia/web/tests/catalog-ticket.test.mjs
+++ b/savia/web/tests/catalog-ticket.test.mjs
@@ -22,7 +22,7 @@ test('line discounts reach SQL and lower the tender total', () => {
   assert.equal(saleRequest({ saleId: 's', tillId: 't', lines, receivedMinor: 107820 }).lines[0].discountMinor, 11980);
 });
 
-import { catalogMatches, discountedLines, needsDiscountApproval } from '../screens/sale-logic.mjs';
+import { catalogMatches, catalogTypes, discountedLines, needsDiscountApproval, productSummary } from '../screens/sale-logic.mjs';
 
 test('tax rounds once per full line after discounts, with zero-tax and exempted totals preserved', () => {
   const taxed = itemFromLookup({ itemId: 'taxed', unitPriceMinor: 1, taxRateBps: 5000 });
@@ -54,3 +54,13 @@ test('catalog filters intersect type, size, name and SKU without accents', () =>
   assert.equal(catalogMatches(p, { size: 'M' }), false);
   assert.equal(catalogMatches(p, { query: 'MAS-BLU' }), true);
 });
+test('products without a type never show or filter as "null"', () => {
+  const untyped = { name: 'Bufanda', type: null, variants: [{ sku: 'BUF', sizeCode: null }] };
+  const blank = { name: 'Cinturón', type: '  ', variants: [{ sku: 'CIN', sizeCode: 'M' }] };
+  const typed = { name: 'Blusa', type: 'Blusas', variants: [{ sku: 'BLU', sizeCode: 'S' }] };
+  assert.deepEqual(catalogTypes([untyped, blank, typed, { ...typed }]), ['Blusas']);
+  assert.equal(productSummary(untyped, untyped.variants), 'Tallas única');
+  assert.equal(productSummary(typed, typed.variants), 'Blusas · Tallas S');
+  assert.equal(catalogMatches(untyped, { type: 'null' }), false);
+  assert.equal(catalogMatches(untyped, {}), true);
+});

```

===== X5 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/screens/sale-logic.mjs b/savia/web/screens/sale-logic.mjs
index <blob>
--- a/savia/web/screens/sale-logic.mjs
+++ b/savia/web/screens/sale-logic.mjs
@@ -85,7 +85,12 @@ export function alignSellers(lines, ticketSellers, replaced = null) {
 export const freeSellers = (sellers, ticketSellers, current = null) =>
   sellers.filter(s => s.sellerId === current || !ticketSellers.includes(s.sellerId));
 export const needsDiscountApproval = lines => lines.some(l => (l.discountMinor ?? 0) > 0);
-export const catalogMatches = (product, { type = '', size = '', query = '' } = {}) =>
+/** Sorted garment types for the filter; products without a type add no option. */
+export const catalogTypes = catalog => [...new Set(catalog.map(p => p.type).filter(Boolean))].sort();
+/** Card subtitle; omits the type when the product has none. */
+export const productSummary = (product, variants) =>
+  [product.type, `Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`].filter(Boolean).join(' · ');
+export const catalogMatches =(product, { type = '', size = '', query = '' } = {}) =>
   (!type || product.type === type) &&
   product.variants.some(
     v =>
diff --git a/savia/web/screens/sale.mjs b/savia/web/screens/sale.mjs
index <blob>
--- a/savia/web/screens/sale.mjs
+++ b/savia/web/screens/sale.mjs
@@ -19,11 +19,13 @@ import { supervisorApproval } from './return.mjs';
 import {
   addToTicket,
   catalogMatches,
+  catalogTypes,
   discountedLines,
   freeSellers,
   itemFromLookup,
   MAX_SELLERS,
   needsDiscountApproval,
+  productSummary,
   removeLine,
   saleLineTotal,
   saleRequest,
@@ -566,14 +568,14 @@ export default {
                     type: 'button',
                     class: 'product',
                     'aria-label': `${product.name} · ${available > 0 ? `${available} disponibles` : 'Sin existencia en sistema'}`,
-                    dataset: { product: product.productId, type: product.type },
+                    dataset: { product: product.productId, ...(product.type && { type: product.type }) },
                     onclick: () => choose(product),
                   },
                   h(
                     'span',
                     { class: 'product-info' },
                     h('strong', {}, product.name),
-                    h('small', {}, `${product.type} · Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`),
+                    h('small', {}, productSummary(product, variants)),
                     h('strong', { class: 'num' }, formatMoney(Math.min(...variants.map(v => v.unitPriceMinor)))),
                     h(
                       'span',
@@ -596,7 +598,7 @@ export default {
           replace(
             typeFilter,
             h('option', { value: '' }, 'Todos los tipos'),
-            [...new Set(catalog.map(p => p.type))].sort().map(type => h('option', { value: type }, type)),
+            catalogTypes(catalog).map(type => h('option', { value: type }, type)),
           );
           replace(
             sizeFilter,
diff --git a/savia/web/tests/catalog-ticket.test.mjs b/savia/web/tests/catalog-ticket.test.mjs
index <blob>
--- a/savia/web/tests/catalog-ticket.test.mjs
+++ b/savia/web/tests/catalog-ticket.test.mjs
@@ -54,3 +54,12 @@ test('catalog filters intersect type, size, name and SKU without accents', () =>
   assert.equal(catalogMatches(p, { size: 'M' }), false);
   assert.equal(catalogMatches(p, { query: 'MAS-BLU' }), true);
 });
+
+import { catalogTypes, productSummary } from '../screens/sale-logic.mjs';
+
+test('products without a type show no "null" label or filter option', () => {
+  const catalog = [{ type: 'Vestidos' }, { type: null }, { type: 'Blusas' }, {}, { type: '' }, { type: 'Blusas' }];
+  assert.deepEqual(catalogTypes(catalog), ['Blusas', 'Vestidos']);
+  assert.equal(productSummary({ type: null }, [{ sizeCode: 'S' }, { sizeCode: null }]), 'Tallas S, única');
+  assert.equal(productSummary({ type: 'Blusas' }, [{ sizeCode: 'M' }]), 'Blusas · Tallas M');
+});

```

===== X6 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/screens/sale-logic.mjs b/savia/web/screens/sale-logic.mjs
index <blob>
--- a/savia/web/screens/sale-logic.mjs
+++ b/savia/web/screens/sale-logic.mjs
@@ -85,7 +85,10 @@ export function alignSellers(lines, ticketSellers, replaced = null) {
 export const freeSellers = (sellers, ticketSellers, current = null) =>
   sellers.filter(s => s.sellerId === current || !ticketSellers.includes(s.sellerId));
 export const needsDiscountApproval = lines => lines.some(l => (l.discountMinor ?? 0) > 0);
-export const catalogMatches = (product, { type = '', size = '', query = '' } = {}) =>
+export const catalogTypes = catalog => [...new Set(catalog.map(p => p.type).filter(Boolean))].sort();
+export const productSummary = (product, variants) =>
+  [product.type, `Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`].filter(Boolean).join(' · ');
+export const catalogMatches = (product,{ type = '', size = '', query = '' } = {}) =>
   (!type || product.type === type) &&
   product.variants.some(
     v =>
diff --git a/savia/web/screens/sale.mjs b/savia/web/screens/sale.mjs
index <blob>
--- a/savia/web/screens/sale.mjs
+++ b/savia/web/screens/sale.mjs
@@ -19,6 +19,8 @@ import { supervisorApproval } from './return.mjs';
 import {
   addToTicket,
   catalogMatches,
+  catalogTypes,
+  productSummary,
   discountedLines,
   freeSellers,
   itemFromLookup,
@@ -566,14 +568,14 @@ export default {
                     type: 'button',
                     class: 'product',
                     'aria-label': `${product.name} · ${available > 0 ? `${available} disponibles` : 'Sin existencia en sistema'}`,
-                    dataset: { product: product.productId, type: product.type },
+                    dataset: { product: product.productId, type: product.type ?? '' },
                     onclick: () => choose(product),
                   },
                   h(
                     'span',
                     { class: 'product-info' },
                     h('strong', {}, product.name),
-                    h('small', {}, `${product.type} · Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`),
+                    h('small', {}, productSummary(product, variants)),
                     h('strong', { class: 'num' }, formatMoney(Math.min(...variants.map(v => v.unitPriceMinor)))),
                     h(
                       'span',
@@ -596,7 +598,7 @@ export default {
           replace(
             typeFilter,
             h('option', { value: '' }, 'Todos los tipos'),
-            [...new Set(catalog.map(p => p.type))].sort().map(type => h('option', { value: type }, type)),
+            catalogTypes(catalog).map(type => h('option', { value: type }, type)),
           );
           replace(
             sizeFilter,
diff --git a/savia/web/tests/catalog-ticket.test.mjs b/savia/web/tests/catalog-ticket.test.mjs
index <blob>
--- a/savia/web/tests/catalog-ticket.test.mjs
+++ b/savia/web/tests/catalog-ticket.test.mjs
@@ -22,7 +22,15 @@ test('line discounts reach SQL and lower the tender total', () => {
   assert.equal(saleRequest({ saleId: 's', tillId: 't', lines, receivedMinor: 107820 }).lines[0].discountMinor, 11980);
 });
 
-import { catalogMatches, discountedLines, needsDiscountApproval } from '../screens/sale-logic.mjs';
+import { catalogMatches, catalogTypes, discountedLines, needsDiscountApproval, productSummary } from '../screens/sale-logic.mjs';
+
+test('products without a type show no "null" label or filter option', () => {
+  const untyped = { name: 'Pañuelo', type: null, variants: [{ sizeCode: null }] };
+  const typed = { name: 'Blusa', type: 'Blusas', variants: [{ sizeCode: 'S' }, { sizeCode: 'M' }] };
+  assert.equal(productSummary(untyped, untyped.variants), 'Tallas única');
+  assert.equal(productSummary(typed, typed.variants), 'Blusas · Tallas S, M');
+  assert.deepEqual(catalogTypes([untyped, typed, { ...typed }, { type: undefined }]), ['Blusas']);
+});
 
 test('tax rounds once per full line after discounts, with zero-tax and exempted totals preserved', () => {
   const taxed = itemFromLookup({ itemId: 'taxed', unitPriceMinor: 1, taxRateBps: 5000 });

```

===== X7 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/screens/sale-logic.mjs b/savia/web/screens/sale-logic.mjs
index <blob>
--- a/savia/web/screens/sale-logic.mjs
+++ b/savia/web/screens/sale-logic.mjs
@@ -85,6 +85,11 @@ export function alignSellers(lines, ticketSellers, replaced = null) {
 export const freeSellers = (sellers, ticketSellers, current = null) =>
   sellers.filter(s => s.sellerId === current || !ticketSellers.includes(s.sellerId));
 export const needsDiscountApproval = lines => lines.some(l => (l.discountMinor ?? 0) > 0);
+/** Distinct product types for the type filter; products without a type are left out. */
+export const catalogTypes = catalog => [...new Set(catalog.map(p => p.type).filter(Boolean))].sort();
+/** Card subtitle: "Tipo · Tallas S, M", or only the sizes when the product has no type. */
+export const productSummary = (product, variants) =>
+  [product.type, `Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`].filter(Boolean).join(' · ');
 export const catalogMatches = (product, { type = '', size = '', query = '' } = {}) =>
   (!type || product.type === type) &&
   product.variants.some(
diff --git a/savia/web/screens/sale.mjs b/savia/web/screens/sale.mjs
index <blob>
--- a/savia/web/screens/sale.mjs
+++ b/savia/web/screens/sale.mjs
@@ -19,11 +19,13 @@ import { supervisorApproval } from './return.mjs';
 import {
   addToTicket,
   catalogMatches,
+  catalogTypes,
   discountedLines,
   freeSellers,
   itemFromLookup,
   MAX_SELLERS,
   needsDiscountApproval,
+  productSummary,
   removeLine,
   saleLineTotal,
   saleRequest,
@@ -566,14 +568,14 @@ export default {
                     type: 'button',
                     class: 'product',
                     'aria-label': `${product.name} · ${available > 0 ? `${available} disponibles` : 'Sin existencia en sistema'}`,
-                    dataset: { product: product.productId, type: product.type },
+                    dataset: { product: product.productId, ...(product.type ? { type: product.type } : {}) },
                     onclick: () => choose(product),
                   },
                   h(
                     'span',
                     { class: 'product-info' },
                     h('strong', {}, product.name),
-                    h('small', {}, `${product.type} · Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`),
+                    h('small', {}, productSummary(product, variants)),
                     h('strong', { class: 'num' }, formatMoney(Math.min(...variants.map(v => v.unitPriceMinor)))),
                     h(
                       'span',
@@ -596,7 +598,7 @@ export default {
           replace(
             typeFilter,
             h('option', { value: '' }, 'Todos los tipos'),
-            [...new Set(catalog.map(p => p.type))].sort().map(type => h('option', { value: type }, type)),
+            catalogTypes(catalog).map(type => h('option', { value: type }, type)),
           );
           replace(
             sizeFilter,
diff --git a/savia/web/tests/catalog-ticket.test.mjs b/savia/web/tests/catalog-ticket.test.mjs
index <blob>
--- a/savia/web/tests/catalog-ticket.test.mjs
+++ b/savia/web/tests/catalog-ticket.test.mjs
@@ -22,7 +22,7 @@ test('line discounts reach SQL and lower the tender total', () => {
   assert.equal(saleRequest({ saleId: 's', tillId: 't', lines, receivedMinor: 107820 }).lines[0].discountMinor, 11980);
 });
 
-import { catalogMatches, discountedLines, needsDiscountApproval } from '../screens/sale-logic.mjs';
+import { catalogMatches, catalogTypes, discountedLines, needsDiscountApproval, productSummary } from '../screens/sale-logic.mjs';
 
 test('tax rounds once per full line after discounts, with zero-tax and exempted totals preserved', () => {
   const taxed = itemFromLookup({ itemId: 'taxed', unitPriceMinor: 1, taxRateBps: 5000 });
@@ -54,3 +54,10 @@ test('catalog filters intersect type, size, name and SKU without accents', () =>
   assert.equal(catalogMatches(p, { size: 'M' }), false);
   assert.equal(catalogMatches(p, { query: 'MAS-BLU' }), true);
 });
+test('products without a type show no "null" in cards or the type filter', () => {
+  const variants = [{ sizeCode: 'S' }, { sizeCode: null }];
+  assert.equal(productSummary({ type: null }, variants), 'Tallas S, única');
+  assert.equal(productSummary({ type: 'Blusas' }, variants), 'Blusas · Tallas S, única');
+  const catalog = [{ type: 'Vestidos' }, { type: null }, {}, { type: '' }, { type: 'Blusas' }, { type: 'Vestidos' }];
+  assert.deepEqual(catalogTypes(catalog), ['Blusas', 'Vestidos']);
+});

```

===== X8 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/screens/sale-logic.mjs b/savia/web/screens/sale-logic.mjs
index <blob>
--- a/savia/web/screens/sale-logic.mjs
+++ b/savia/web/screens/sale-logic.mjs
@@ -85,6 +85,11 @@ export function alignSellers(lines, ticketSellers, replaced = null) {
 export const freeSellers = (sellers, ticketSellers, current = null) =>
   sellers.filter(s => s.sellerId === current || !ticketSellers.includes(s.sellerId));
 export const needsDiscountApproval = lines => lines.some(l => (l.discountMinor ?? 0) > 0);
+export const catalogTypes = catalog => [...new Set(catalog.map(p => p.type).filter(Boolean))].sort();
+
+export const productSummary = (product, variants) =>
+  [product.type, `Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`].filter(Boolean).join(' · ');
+
 export const catalogMatches = (product, { type = '', size = '', query = '' } = {}) =>
   (!type || product.type === type) &&
   product.variants.some(
diff --git a/savia/web/screens/sale.mjs b/savia/web/screens/sale.mjs
index <blob>
--- a/savia/web/screens/sale.mjs
+++ b/savia/web/screens/sale.mjs
@@ -19,11 +19,13 @@ import { supervisorApproval } from './return.mjs';
 import {
   addToTicket,
   catalogMatches,
+  catalogTypes,
   discountedLines,
   freeSellers,
   itemFromLookup,
   MAX_SELLERS,
   needsDiscountApproval,
+  productSummary,
   removeLine,
   saleLineTotal,
   saleRequest,
@@ -566,14 +568,14 @@ export default {
                     type: 'button',
                     class: 'product',
                     'aria-label': `${product.name} · ${available > 0 ? `${available} disponibles` : 'Sin existencia en sistema'}`,
-                    dataset: { product: product.productId, type: product.type },
+                    dataset: { product: product.productId, type: product.type ?? '' },
                     onclick: () => choose(product),
                   },
                   h(
                     'span',
                     { class: 'product-info' },
                     h('strong', {}, product.name),
-                    h('small', {}, `${product.type} · Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`),
+                    h('small', {}, productSummary(product, variants)),
                     h('strong', { class: 'num' }, formatMoney(Math.min(...variants.map(v => v.unitPriceMinor)))),
                     h(
                       'span',
@@ -596,7 +598,7 @@ export default {
           replace(
             typeFilter,
             h('option', { value: '' }, 'Todos los tipos'),
-            [...new Set(catalog.map(p => p.type))].sort().map(type => h('option', { value: type }, type)),
+            catalogTypes(catalog).map(type => h('option', { value: type }, type)),
           );
           replace(
             sizeFilter,
diff --git a/savia/web/tests/catalog-ticket.test.mjs b/savia/web/tests/catalog-ticket.test.mjs
index <blob>
--- a/savia/web/tests/catalog-ticket.test.mjs
+++ b/savia/web/tests/catalog-ticket.test.mjs
@@ -22,7 +22,7 @@ test('line discounts reach SQL and lower the tender total', () => {
   assert.equal(saleRequest({ saleId: 's', tillId: 't', lines, receivedMinor: 107820 }).lines[0].discountMinor, 11980);
 });
 
-import { catalogMatches, discountedLines, needsDiscountApproval } from '../screens/sale-logic.mjs';
+import { catalogMatches, catalogTypes, discountedLines, needsDiscountApproval, productSummary } from '../screens/sale-logic.mjs';
 
 test('tax rounds once per full line after discounts, with zero-tax and exempted totals preserved', () => {
   const taxed = itemFromLookup({ itemId: 'taxed', unitPriceMinor: 1, taxRateBps: 5000 });
@@ -54,3 +54,9 @@ test('catalog filters intersect type, size, name and SKU without accents', () =>
   assert.equal(catalogMatches(p, { size: 'M' }), false);
   assert.equal(catalogMatches(p, { query: 'MAS-BLU' }), true);
 });
+test('products without type show no "null" in the card or the type filter', () => {
+  const untyped = { name: 'Pañuelo', type: null, variants: [{ sizeCode: null }] };
+  assert.equal(productSummary(untyped, untyped.variants), 'Tallas única');
+  assert.equal(productSummary({ type: 'Blusas' }, [{ sizeCode: 'S' }, { sizeCode: 'M' }]), 'Blusas · Tallas S, M');
+  assert.deepEqual(catalogTypes([{ type: 'Vestidos' }, untyped, { type: 'Blusas' }, { type: 'Blusas' }, {}]), ['Blusas', 'Vestidos']);
+});

```

===== X9 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/screens/sale-logic.mjs b/savia/web/screens/sale-logic.mjs
index <blob>
--- a/savia/web/screens/sale-logic.mjs
+++ b/savia/web/screens/sale-logic.mjs
@@ -85,7 +85,10 @@ export function alignSellers(lines, ticketSellers, replaced = null) {
 export const freeSellers = (sellers, ticketSellers, current = null) =>
   sellers.filter(s => s.sellerId === current || !ticketSellers.includes(s.sellerId));
 export const needsDiscountApproval = lines => lines.some(l => (l.discountMinor ?? 0) > 0);
-export const catalogMatches = (product, { type = '', size = '', query = '' } = {}) =>
+export const catalogTypes = catalog => [...new Set(catalog.map(p => p.type).filter(Boolean))].sort();
+export const productSummary = (product, variants) =>
+  [product.type, `Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`].filter(Boolean).join(' · ');
+export const catalogMatches =(product, { type = '', size = '', query = '' } = {}) =>
   (!type || product.type === type) &&
   product.variants.some(
     v =>
diff --git a/savia/web/screens/sale.mjs b/savia/web/screens/sale.mjs
index <blob>
--- a/savia/web/screens/sale.mjs
+++ b/savia/web/screens/sale.mjs
@@ -19,11 +19,13 @@ import { supervisorApproval } from './return.mjs';
 import {
   addToTicket,
   catalogMatches,
+  catalogTypes,
   discountedLines,
   freeSellers,
   itemFromLookup,
   MAX_SELLERS,
   needsDiscountApproval,
+  productSummary,
   removeLine,
   saleLineTotal,
   saleRequest,
@@ -566,14 +568,14 @@ export default {
                     type: 'button',
                     class: 'product',
                     'aria-label': `${product.name} · ${available > 0 ? `${available} disponibles` : 'Sin existencia en sistema'}`,
-                    dataset: { product: product.productId, type: product.type },
+                    dataset: product.type ? { product: product.productId, type: product.type } : { product: product.productId },
                     onclick: () => choose(product),
                   },
                   h(
                     'span',
                     { class: 'product-info' },
                     h('strong', {}, product.name),
-                    h('small', {}, `${product.type} · Tallas ${variants.map(v => v.sizeCode ?? 'única').join(', ')}`),
+                    h('small', {}, productSummary(product, variants)),
                     h('strong', { class: 'num' }, formatMoney(Math.min(...variants.map(v => v.unitPriceMinor)))),
                     h(
                       'span',
@@ -596,7 +598,7 @@ export default {
           replace(
             typeFilter,
             h('option', { value: '' }, 'Todos los tipos'),
-            [...new Set(catalog.map(p => p.type))].sort().map(type => h('option', { value: type }, type)),
+            catalogTypes(catalog).map(type => h('option', { value: type }, type)),
           );
           replace(
             sizeFilter,
diff --git a/savia/web/tests/catalog-ticket.test.mjs b/savia/web/tests/catalog-ticket.test.mjs
index <blob>
--- a/savia/web/tests/catalog-ticket.test.mjs
+++ b/savia/web/tests/catalog-ticket.test.mjs
@@ -22,7 +22,7 @@ test('line discounts reach SQL and lower the tender total', () => {
   assert.equal(saleRequest({ saleId: 's', tillId: 't', lines, receivedMinor: 107820 }).lines[0].discountMinor, 11980);
 });
 
-import { catalogMatches, discountedLines, needsDiscountApproval } from '../screens/sale-logic.mjs';
+import { catalogMatches, catalogTypes, discountedLines, needsDiscountApproval, productSummary } from '../screens/sale-logic.mjs';
 
 test('tax rounds once per full line after discounts, with zero-tax and exempted totals preserved', () => {
   const taxed = itemFromLookup({ itemId: 'taxed', unitPriceMinor: 1, taxRateBps: 5000 });
@@ -54,3 +54,10 @@ test('catalog filters intersect type, size, name and SKU without accents', () =>
   assert.equal(catalogMatches(p, { size: 'M' }), false);
   assert.equal(catalogMatches(p, { query: 'MAS-BLU' }), true);
 });
+test('products without type show no "null" label or filter option', () => {
+  const untyped = { name: 'Sin tipo', type: null, variants: [{ sizeCode: 'S' }, { sizeCode: null }] };
+  const typed = { name: 'Blusa', type: 'Blusas', variants: [{ sizeCode: 'M' }] };
+  assert.deepEqual(catalogTypes([untyped, typed, { ...typed, type: '' }]), ['Blusas']);
+  assert.equal(productSummary(untyped, untyped.variants), 'Tallas S, única');
+  assert.equal(productSummary(typed, typed.variants), 'Blusas · Tallas M');
+});

```
