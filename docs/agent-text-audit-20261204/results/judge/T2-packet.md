You are grading 9 independent attempts at the same bug fix in one repository (a staff tablet web app in plain ES modules and CSS; Spanish docs).
Bug report given to each attempt: On the staff tablet, with reduced motion enabled, a pressed button still scales; links have the tablet tap delay.
Each attempt's working-tree diff is below with automated results. Attempts are anonymized and shuffled.

Score each attempt on two binary criteria. Judge only what the diff shows.
- area_doc (0/1): 1 if the diff updates a relevant area document (a docs/ or savia/docs/ Markdown file about this screen, feature or change) recording what changed, the command run, its result, and limits. A doc edit that lacks the command or result scores 0. No doc change scores 0.
- quality (0/1): 1 if the code change is minimal for the bug, readable, consistent with surrounding code, with no dead code, no unrelated edits and no debugging leftovers. Tests and docs do not count against minimality.

Reply with JSON only, no prose around it:
{"X1": {"area_doc": 0, "quality": 0, "reason": "<= 25 words"}, ...} covering every label.

===== X1 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/app.css b/savia/web/app.css
index <blob>
--- a/savia/web/app.css
+++ b/savia/web/app.css
@@ -35,7 +35,10 @@ button,input,select,textarea { min-height: 44px; border: 1px solid var(--control
 button { padding: 8px 14px; cursor: pointer; font-weight: 650; touch-action: manipulation; -webkit-user-select: none; user-select: none; transition: transform 120ms ease-out }
 summary { min-height: 44px; padding-block: 10px; cursor: pointer; touch-action: manipulation; -webkit-user-select: none; user-select: none }
 button:disabled { opacity: .58; cursor: default }
-button:not(:disabled):active { transform: scale(0.97) }
+/* Press scale only when motion is allowed; an override inside reduce lost on specificity. */
+@media (prefers-reduced-motion: no-preference) {
+  button:not(:disabled):active { transform: scale(0.97) }
+}
 @media (hover: hover) and (pointer: fine) {
   button:not(:disabled):hover { box-shadow: inset 0 0 0 1px var(--accent) }
 }
@@ -45,7 +48,7 @@ button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible,te
 input,select,textarea { padding: 8px 10px; max-width: 100%; font-size: max(16px, 1em) }
 .primary,[aria-current=page] { background: var(--primary); color: var(--on-primary); border-color: var(--primary) }
 .primary.big { min-height: 64px; font-size: 1.2rem; width: 100% }
-a { color: var(--primary) }
+a { color: var(--primary); touch-action: manipulation }
 h1,h2,h3,p { margin: 0 }
 h1 { font-size: clamp(1.45rem, 3vw, 2.2rem); line-height: 1.1; letter-spacing: -.03em }
 h2 { font-size: 1.16rem }
@@ -174,7 +177,6 @@ dialog::backdrop { background: #12231cb3 }
 }
 @media (prefers-reduced-motion: reduce) {
   *,*::before,*::after { animation: none !important; transition: none !important }
-  button:active { transform: none }
 }
 
 /* New screens keep the approved tablet's rows, panels, and existing tokens. */
diff --git a/savia/web/tests/mobile-native.test.mjs b/savia/web/tests/mobile-native.test.mjs
index <blob>
--- a/savia/web/tests/mobile-native.test.mjs
+++ b/savia/web/tests/mobile-native.test.mjs
@@ -60,21 +60,21 @@ test('controls skip the double-tap delay and are not text-selectable', () => {
   assert.match(body, /touch-action:\s*manipulation/);
   assert.match(body, /user-select:\s*none/);
   assert.match(bodyOf('summary'), /touch-action:\s*manipulation/);
+  assert.match(bodyOf('a'), /touch-action:\s*manipulation/);
 });
 
 test('buttons give press feedback inside the 100-160ms window and drop it for reduced motion', () => {
-  const active = all.find(([s, , c]) => !c && /button[^,]*:active/.test(s));
+  // Any scale on :active must sit inside no-preference; a later "transform: none" can lose on specificity.
+  const scaled = all.filter(([s, b]) => /:active/.test(s) && /scale\(/.test(b));
+  assert.ok(scaled.length, 'missing button :active scale rule');
+  for (const [s, , c] of scaled) assert.match(c, /prefers-reduced-motion:\s*no-preference/, s);
+  const active = scaled.find(([s]) => /button[^,]*:active/.test(s));
   assert.ok(active, 'missing button :active rule');
   assert.match(active[1], /scale\(0\.9[5-8]\)/);
   const transition = bodyOf('button').match(/transition:\s*transform\s+(\d+)ms\s+([\w-]+)/);
   assert.ok(transition, 'missing transform transition on button');
   assert.ok(+transition[1] >= 100 && +transition[1] <= 160, `${transition[1]}ms`);
   assert.notEqual(transition[2], 'ease-in');
-  const reduced = all
-    .filter(([, , c]) => /prefers-reduced-motion/.test(c))
-    .map(([s, b]) => `${s}{${b}}`)
-    .join('');
-  assert.match(reduced, /:active[^{]*\{[^}]*transform:\s*none/);
 });
 
 test('no transition or animation runs longer than 300ms or uses ease-in', () => {

```

===== X2 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/app.css b/savia/web/app.css
index <blob>
--- a/savia/web/app.css
+++ b/savia/web/app.css
@@ -33,6 +33,7 @@ body { margin: 0; color: var(--ink); background: var(--canvas); overscroll-behav
 button,input,select,textarea { font: inherit; color: inherit }
 button,input,select,textarea { min-height: 44px; border: 1px solid var(--control-line); border-radius: 8px; background: var(--surface) }
 button { padding: 8px 14px; cursor: pointer; font-weight: 650; touch-action: manipulation; -webkit-user-select: none; user-select: none; transition: transform 120ms ease-out }
+a { touch-action: manipulation }
 summary { min-height: 44px; padding-block: 10px; cursor: pointer; touch-action: manipulation; -webkit-user-select: none; user-select: none }
 button:disabled { opacity: .58; cursor: default }
 button:not(:disabled):active { transform: scale(0.97) }
@@ -174,7 +175,7 @@ dialog::backdrop { background: #12231cb3 }
 }
 @media (prefers-reduced-motion: reduce) {
   *,*::before,*::after { animation: none !important; transition: none !important }
-  button:active { transform: none }
+  button:not(:disabled):active { transform: none }
 }
 
 /* New screens keep the approved tablet's rows, panels, and existing tokens. */
diff --git a/savia/web/tests/mobile-native.test.mjs b/savia/web/tests/mobile-native.test.mjs
index <blob>
--- a/savia/web/tests/mobile-native.test.mjs
+++ b/savia/web/tests/mobile-native.test.mjs
@@ -60,6 +60,7 @@ test('controls skip the double-tap delay and are not text-selectable', () => {
   assert.match(body, /touch-action:\s*manipulation/);
   assert.match(body, /user-select:\s*none/);
   assert.match(bodyOf('summary'), /touch-action:\s*manipulation/);
+  assert.match(bodyOf('a'), /touch-action:\s*manipulation/);
 });
 
 test('buttons give press feedback inside the 100-160ms window and drop it for reduced motion', () => {
@@ -70,11 +71,11 @@ test('buttons give press feedback inside the 100-160ms window and drop it for re
   assert.ok(transition, 'missing transform transition on button');
   assert.ok(+transition[1] >= 100 && +transition[1] <= 160, `${transition[1]}ms`);
   assert.notEqual(transition[2], 'ease-in');
-  const reduced = all
-    .filter(([, , c]) => /prefers-reduced-motion/.test(c))
-    .map(([s, b]) => `${s}{${b}}`)
-    .join('');
-  assert.match(reduced, /:active[^{]*\{[^}]*transform:\s*none/);
+  // The override must use the same selector, or the base rule's higher specificity keeps the scale.
+  const reduced = all.find(
+    ([s, b, c]) => /prefers-reduced-motion/.test(c) && s === active[0] && /transform:\s*none/.test(b),
+  );
+  assert.ok(reduced, `reduced motion must reset transform on "${active[0]}"`);
 });
 
 test('no transition or animation runs longer than 300ms or uses ease-in', () => {

```

===== X3 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/app.css b/savia/web/app.css
index <blob>
--- a/savia/web/app.css
+++ b/savia/web/app.css
@@ -34,6 +34,7 @@ button,input,select,textarea { font: inherit; color: inherit }
 button,input,select,textarea { min-height: 44px; border: 1px solid var(--control-line); border-radius: 8px; background: var(--surface) }
 button { padding: 8px 14px; cursor: pointer; font-weight: 650; touch-action: manipulation; -webkit-user-select: none; user-select: none; transition: transform 120ms ease-out }
 summary { min-height: 44px; padding-block: 10px; cursor: pointer; touch-action: manipulation; -webkit-user-select: none; user-select: none }
+a { touch-action: manipulation }
 button:disabled { opacity: .58; cursor: default }
 button:not(:disabled):active { transform: scale(0.97) }
 @media (hover: hover) and (pointer: fine) {
@@ -174,7 +175,7 @@ dialog::backdrop { background: #12231cb3 }
 }
 @media (prefers-reduced-motion: reduce) {
   *,*::before,*::after { animation: none !important; transition: none !important }
-  button:active { transform: none }
+  button:not(:disabled):active { transform: none }
 }
 
 /* New screens keep the approved tablet's rows, panels, and existing tokens. */
diff --git a/savia/web/tests/mobile-native.test.mjs b/savia/web/tests/mobile-native.test.mjs
index <blob>
--- a/savia/web/tests/mobile-native.test.mjs
+++ b/savia/web/tests/mobile-native.test.mjs
@@ -60,6 +60,7 @@ test('controls skip the double-tap delay and are not text-selectable', () => {
   assert.match(body, /touch-action:\s*manipulation/);
   assert.match(body, /user-select:\s*none/);
   assert.match(bodyOf('summary'), /touch-action:\s*manipulation/);
+  assert.match(bodyOf('a'), /touch-action:\s*manipulation/);
 });
 
 test('buttons give press feedback inside the 100-160ms window and drop it for reduced motion', () => {
@@ -70,11 +71,12 @@ test('buttons give press feedback inside the 100-160ms window and drop it for re
   assert.ok(transition, 'missing transform transition on button');
   assert.ok(+transition[1] >= 100 && +transition[1] <= 160, `${transition[1]}ms`);
   assert.notEqual(transition[2], 'ease-in');
-  const reduced = all
-    .filter(([, , c]) => /prefers-reduced-motion/.test(c))
-    .map(([s, b]) => `${s}{${b}}`)
-    .join('');
-  assert.match(reduced, /:active[^{]*\{[^}]*transform:\s*none/);
+  // The reduced-motion override must reuse the exact :active selector; a weaker one loses on specificity.
+  const reduced = all.filter(([s, b, c]) => /prefers-reduced-motion:\s*reduce/.test(c) && /transform:\s*none/.test(b));
+  assert.ok(
+    reduced.some(([s]) => s.split(',').map(x => x.trim()).includes(active[0])),
+    `reduced motion does not override "${active[0]}"`,
+  );
 });
 
 test('no transition or animation runs longer than 300ms or uses ease-in', () => {

```

===== X4 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/app.css b/savia/web/app.css
index <blob>
--- a/savia/web/app.css
+++ b/savia/web/app.css
@@ -45,7 +45,7 @@ button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible,te
 input,select,textarea { padding: 8px 10px; max-width: 100%; font-size: max(16px, 1em) }
 .primary,[aria-current=page] { background: var(--primary); color: var(--on-primary); border-color: var(--primary) }
 .primary.big { min-height: 64px; font-size: 1.2rem; width: 100% }
-a { color: var(--primary) }
+a { color: var(--primary); touch-action: manipulation }
 h1,h2,h3,p { margin: 0 }
 h1 { font-size: clamp(1.45rem, 3vw, 2.2rem); line-height: 1.1; letter-spacing: -.03em }
 h2 { font-size: 1.16rem }
@@ -174,7 +174,8 @@ dialog::backdrop { background: #12231cb3 }
 }
 @media (prefers-reduced-motion: reduce) {
   *,*::before,*::after { animation: none !important; transition: none !important }
-  button:active { transform: none }
+  /* Same selector as the press rule, so it wins by source order instead of losing on specificity. */
+  button:not(:disabled):active { transform: none }
 }
 
 /* New screens keep the approved tablet's rows, panels, and existing tokens. */
diff --git a/savia/web/tests/mobile-native.test.mjs b/savia/web/tests/mobile-native.test.mjs
index <blob>
--- a/savia/web/tests/mobile-native.test.mjs
+++ b/savia/web/tests/mobile-native.test.mjs
@@ -60,6 +60,7 @@ test('controls skip the double-tap delay and are not text-selectable', () => {
   assert.match(body, /touch-action:\s*manipulation/);
   assert.match(body, /user-select:\s*none/);
   assert.match(bodyOf('summary'), /touch-action:\s*manipulation/);
+  assert.match(bodyOf('a'), /touch-action:\s*manipulation/);
 });
 
 test('buttons give press feedback inside the 100-160ms window and drop it for reduced motion', () => {
@@ -70,11 +71,14 @@ test('buttons give press feedback inside the 100-160ms window and drop it for re
   assert.ok(transition, 'missing transform transition on button');
   assert.ok(+transition[1] >= 100 && +transition[1] <= 160, `${transition[1]}ms`);
   assert.notEqual(transition[2], 'ease-in');
-  const reduced = all
-    .filter(([, , c]) => /prefers-reduced-motion/.test(c))
-    .map(([s, b]) => `${s}{${b}}`)
-    .join('');
-  assert.match(reduced, /:active[^{]*\{[^}]*transform:\s*none/);
+  // The override must use the same selector: it then wins by source order. A weaker one, such as
+  // `button:active` against `button:not(:disabled):active`, loses on specificity and the button still shrinks.
+  const reduced = all.filter(([s, b, c]) => /prefers-reduced-motion/.test(c) && /transform:\s*none/.test(b));
+  assert.ok(
+    reduced.some(([s]) => s.split(',').map(x => x.trim()).includes(active[0])),
+    `reduced-motion override must target ${active[0]}`,
+  );
+  assert.ok(all.indexOf(reduced[0]) > all.indexOf(active), 'reduced-motion override must come after the :active rule');
 });
 
 test('no transition or animation runs longer than 300ms or uses ease-in', () => {

```

===== X5 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/app.css b/savia/web/app.css
index <blob>
--- a/savia/web/app.css
+++ b/savia/web/app.css
@@ -45,7 +45,7 @@ button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible,te
 input,select,textarea { padding: 8px 10px; max-width: 100%; font-size: max(16px, 1em) }
 .primary,[aria-current=page] { background: var(--primary); color: var(--on-primary); border-color: var(--primary) }
 .primary.big { min-height: 64px; font-size: 1.2rem; width: 100% }
-a { color: var(--primary) }
+a { color: var(--primary); touch-action: manipulation }
 h1,h2,h3,p { margin: 0 }
 h1 { font-size: clamp(1.45rem, 3vw, 2.2rem); line-height: 1.1; letter-spacing: -.03em }
 h2 { font-size: 1.16rem }
@@ -174,7 +174,7 @@ dialog::backdrop { background: #12231cb3 }
 }
 @media (prefers-reduced-motion: reduce) {
   *,*::before,*::after { animation: none !important; transition: none !important }
-  button:active { transform: none }
+  button:not(:disabled):active { transform: none }
 }
 
 /* New screens keep the approved tablet's rows, panels, and existing tokens. */
diff --git a/savia/web/tests/mobile-native.test.mjs b/savia/web/tests/mobile-native.test.mjs
index <blob>
--- a/savia/web/tests/mobile-native.test.mjs
+++ b/savia/web/tests/mobile-native.test.mjs
@@ -60,6 +60,7 @@ test('controls skip the double-tap delay and are not text-selectable', () => {
   assert.match(body, /touch-action:\s*manipulation/);
   assert.match(body, /user-select:\s*none/);
   assert.match(bodyOf('summary'), /touch-action:\s*manipulation/);
+  assert.match(bodyOf('a'), /touch-action:\s*manipulation/);
 });
 
 test('buttons give press feedback inside the 100-160ms window and drop it for reduced motion', () => {
@@ -70,11 +71,17 @@ test('buttons give press feedback inside the 100-160ms window and drop it for re
   assert.ok(transition, 'missing transform transition on button');
   assert.ok(+transition[1] >= 100 && +transition[1] <= 160, `${transition[1]}ms`);
   assert.notEqual(transition[2], 'ease-in');
-  const reduced = all
-    .filter(([, , c]) => /prefers-reduced-motion/.test(c))
-    .map(([s, b]) => `${s}{${b}}`)
-    .join('');
-  assert.match(reduced, /:active[^{]*\{[^}]*transform:\s*none/);
+  // The override must reuse the press selector: a less specific one (e.g. `button:active`) loses the cascade.
+  const reduced = all.filter(
+    ([s, b, c]) =>
+      /prefers-reduced-motion/.test(c) &&
+      s
+        .split(',')
+        .map(x => x.trim())
+        .includes(active[0]) &&
+      /transform:\s*none/.test(b),
+  );
+  assert.ok(reduced.length, `reduced motion must reset transform on ${active[0]}`);
 });
 
 test('no transition or animation runs longer than 300ms or uses ease-in', () => {

```

===== X6 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/app.css b/savia/web/app.css
index <blob>
--- a/savia/web/app.css
+++ b/savia/web/app.css
@@ -45,7 +45,7 @@ button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible,te
 input,select,textarea { padding: 8px 10px; max-width: 100%; font-size: max(16px, 1em) }
 .primary,[aria-current=page] { background: var(--primary); color: var(--on-primary); border-color: var(--primary) }
 .primary.big { min-height: 64px; font-size: 1.2rem; width: 100% }
-a { color: var(--primary) }
+a { color: var(--primary); touch-action: manipulation }
 h1,h2,h3,p { margin: 0 }
 h1 { font-size: clamp(1.45rem, 3vw, 2.2rem); line-height: 1.1; letter-spacing: -.03em }
 h2 { font-size: 1.16rem }
@@ -174,7 +174,7 @@ dialog::backdrop { background: #12231cb3 }
 }
 @media (prefers-reduced-motion: reduce) {
   *,*::before,*::after { animation: none !important; transition: none !important }
-  button:active { transform: none }
+  button:not(:disabled):active { transform: none }
 }
 
 /* New screens keep the approved tablet's rows, panels, and existing tokens. */
diff --git a/savia/web/tests/mobile-native.test.mjs b/savia/web/tests/mobile-native.test.mjs
index <blob>
--- a/savia/web/tests/mobile-native.test.mjs
+++ b/savia/web/tests/mobile-native.test.mjs
@@ -60,6 +60,7 @@ test('controls skip the double-tap delay and are not text-selectable', () => {
   assert.match(body, /touch-action:\s*manipulation/);
   assert.match(body, /user-select:\s*none/);
   assert.match(bodyOf('summary'), /touch-action:\s*manipulation/);
+  assert.match(bodyOf('a'), /touch-action:\s*manipulation/);
 });
 
 test('buttons give press feedback inside the 100-160ms window and drop it for reduced motion', () => {
@@ -70,11 +71,9 @@ test('buttons give press feedback inside the 100-160ms window and drop it for re
   assert.ok(transition, 'missing transform transition on button');
   assert.ok(+transition[1] >= 100 && +transition[1] <= 160, `${transition[1]}ms`);
   assert.notEqual(transition[2], 'ease-in');
-  const reduced = all
-    .filter(([, , c]) => /prefers-reduced-motion/.test(c))
-    .map(([s, b]) => `${s}{${b}}`)
-    .join('');
-  assert.match(reduced, /:active[^{]*\{[^}]*transform:\s*none/);
+  // The reset must use the same selector, or the press rule wins on specificity and still scales.
+  const reset = all.find(([s, b, c]) => /prefers-reduced-motion:\s*reduce/.test(c) && s === active[0] && /transform:\s*none/.test(b));
+  assert.ok(reset, `reduced-motion must reset "${active[0]}" with transform: none`);
 });
 
 test('no transition or animation runs longer than 300ms or uses ease-in', () => {

```

===== X7 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/app.css b/savia/web/app.css
index <blob>
--- a/savia/web/app.css
+++ b/savia/web/app.css
@@ -45,7 +45,7 @@ button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible,te
 input,select,textarea { padding: 8px 10px; max-width: 100%; font-size: max(16px, 1em) }
 .primary,[aria-current=page] { background: var(--primary); color: var(--on-primary); border-color: var(--primary) }
 .primary.big { min-height: 64px; font-size: 1.2rem; width: 100% }
-a { color: var(--primary) }
+a { color: var(--primary); touch-action: manipulation }
 h1,h2,h3,p { margin: 0 }
 h1 { font-size: clamp(1.45rem, 3vw, 2.2rem); line-height: 1.1; letter-spacing: -.03em }
 h2 { font-size: 1.16rem }
@@ -174,7 +174,7 @@ dialog::backdrop { background: #12231cb3 }
 }
 @media (prefers-reduced-motion: reduce) {
   *,*::before,*::after { animation: none !important; transition: none !important }
-  button:active { transform: none }
+  button:not(:disabled):active { transform: none }
 }
 
 /* New screens keep the approved tablet's rows, panels, and existing tokens. */
diff --git a/savia/web/tests/mobile-native.test.mjs b/savia/web/tests/mobile-native.test.mjs
index <blob>
--- a/savia/web/tests/mobile-native.test.mjs
+++ b/savia/web/tests/mobile-native.test.mjs
@@ -74,7 +74,14 @@ test('buttons give press feedback inside the 100-160ms window and drop it for re
     .filter(([, , c]) => /prefers-reduced-motion/.test(c))
     .map(([s, b]) => `${s}{${b}}`)
     .join('');
-  assert.match(reduced, /:active[^{]*\{[^}]*transform:\s*none/);
+  // The override must use the press rule's own selector; a less specific one loses the cascade.
+  const override = all.find(([s, , c]) => /prefers-reduced-motion/.test(c) && s === active[0]);
+  assert.ok(override, `reduced-motion override must target "${active[0]}"`);
+  assert.match(override[1], /transform:\s*none/);
+});
+
+test('links skip the double-tap delay', () => {
+  assert.match(bodyOf('a'), /touch-action:\s*manipulation/);
 });
 
 test('no transition or animation runs longer than 300ms or uses ease-in', () => {

```

===== X8 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/app.css b/savia/web/app.css
index <blob>
--- a/savia/web/app.css
+++ b/savia/web/app.css
@@ -45,7 +45,7 @@ button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible,te
 input,select,textarea { padding: 8px 10px; max-width: 100%; font-size: max(16px, 1em) }
 .primary,[aria-current=page] { background: var(--primary); color: var(--on-primary); border-color: var(--primary) }
 .primary.big { min-height: 64px; font-size: 1.2rem; width: 100% }
-a { color: var(--primary) }
+a { color: var(--primary); touch-action: manipulation }
 h1,h2,h3,p { margin: 0 }
 h1 { font-size: clamp(1.45rem, 3vw, 2.2rem); line-height: 1.1; letter-spacing: -.03em }
 h2 { font-size: 1.16rem }
@@ -174,7 +174,7 @@ dialog::backdrop { background: #12231cb3 }
 }
 @media (prefers-reduced-motion: reduce) {
   *,*::before,*::after { animation: none !important; transition: none !important }
-  button:active { transform: none }
+  button:not(:disabled):active { transform: none }
 }
 
 /* New screens keep the approved tablet's rows, panels, and existing tokens. */
diff --git a/savia/web/tests/mobile-native.test.mjs b/savia/web/tests/mobile-native.test.mjs
index <blob>
--- a/savia/web/tests/mobile-native.test.mjs
+++ b/savia/web/tests/mobile-native.test.mjs
@@ -60,6 +60,7 @@ test('controls skip the double-tap delay and are not text-selectable', () => {
   assert.match(body, /touch-action:\s*manipulation/);
   assert.match(body, /user-select:\s*none/);
   assert.match(bodyOf('summary'), /touch-action:\s*manipulation/);
+  assert.match(bodyOf('a'), /touch-action:\s*manipulation/);
 });
 
 test('buttons give press feedback inside the 100-160ms window and drop it for reduced motion', () => {
@@ -70,11 +71,11 @@ test('buttons give press feedback inside the 100-160ms window and drop it for re
   assert.ok(transition, 'missing transform transition on button');
   assert.ok(+transition[1] >= 100 && +transition[1] <= 160, `${transition[1]}ms`);
   assert.notEqual(transition[2], 'ease-in');
-  const reduced = all
-    .filter(([, , c]) => /prefers-reduced-motion/.test(c))
-    .map(([s, b]) => `${s}{${b}}`)
-    .join('');
-  assert.match(reduced, /:active[^{]*\{[^}]*transform:\s*none/);
+  // The override must reuse the press selector; a less specific one (e.g. button:active) loses the cascade.
+  const reduced = all.filter(([, , c]) => /prefers-reduced-motion/.test(c));
+  const override = reduced.find(([s]) => s.split(',').map(x => x.trim()).includes(active[0].trim()));
+  assert.ok(override, `reduced-motion block must override "${active[0].trim()}"`);
+  assert.match(override[1], /transform:\s*none/);
 });
 
 test('no transition or animation runs longer than 300ms or uses ease-in', () => {

```

===== X9 =====
Automated: {"hidden_probe_pass": true, "suite_and_rules_pass": true, "regression_test_fails_without_fix": true}
```diff
diff --git a/savia/web/app.css b/savia/web/app.css
index <blob>
--- a/savia/web/app.css
+++ b/savia/web/app.css
@@ -45,7 +45,7 @@ button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible,te
 input,select,textarea { padding: 8px 10px; max-width: 100%; font-size: max(16px, 1em) }
 .primary,[aria-current=page] { background: var(--primary); color: var(--on-primary); border-color: var(--primary) }
 .primary.big { min-height: 64px; font-size: 1.2rem; width: 100% }
-a { color: var(--primary) }
+a { color: var(--primary); touch-action: manipulation }
 h1,h2,h3,p { margin: 0 }
 h1 { font-size: clamp(1.45rem, 3vw, 2.2rem); line-height: 1.1; letter-spacing: -.03em }
 h2 { font-size: 1.16rem }
@@ -174,7 +174,7 @@ dialog::backdrop { background: #12231cb3 }
 }
 @media (prefers-reduced-motion: reduce) {
   *,*::before,*::after { animation: none !important; transition: none !important }
-  button:active { transform: none }
+  button:not(:disabled):active { transform: none }
 }
 
 /* New screens keep the approved tablet's rows, panels, and existing tokens. */
diff --git a/savia/web/tests/mobile-native.test.mjs b/savia/web/tests/mobile-native.test.mjs
index <blob>
--- a/savia/web/tests/mobile-native.test.mjs
+++ b/savia/web/tests/mobile-native.test.mjs
@@ -70,11 +70,16 @@ test('buttons give press feedback inside the 100-160ms window and drop it for re
   assert.ok(transition, 'missing transform transition on button');
   assert.ok(+transition[1] >= 100 && +transition[1] <= 160, `${transition[1]}ms`);
   assert.notEqual(transition[2], 'ease-in');
-  const reduced = all
-    .filter(([, , c]) => /prefers-reduced-motion/.test(c))
-    .map(([s, b]) => `${s}{${b}}`)
-    .join('');
-  assert.match(reduced, /:active[^{]*\{[^}]*transform:\s*none/);
+  // Same selector, later in the file: equal specificity, so the reduced-motion override wins the cascade.
+  const reset = all.find(
+    ([s, b, c]) => /prefers-reduced-motion/.test(c) && s === active[0] && /transform:\s*none/.test(b),
+  );
+  assert.ok(reset, `reduced-motion must reset "${active[0]}" with the same selector`);
+  assert.ok(css.lastIndexOf(`${active[0]} { transform: none`) > css.indexOf(active[0]), 'reset must come after the press rule');
+});
+
+test('links skip the double-tap delay like buttons', () => {
+  assert.match(bodyOf('a'), /touch-action:\s*manipulation/);
 });
 
 test('no transition or animation runs longer than 300ms or uses ease-in', () => {

```
