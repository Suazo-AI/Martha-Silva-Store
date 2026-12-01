# SAVIA en tablet táctil: reglas de mobile-native y review-animations (2026-12-01)

## Resultado

La app del personal (`savia/web`) cumple ahora las reglas medibles de las skills `mobile-native` y `review-animations` de emilkowalski/skills.
En Venta, la auditoría del navegador pasó de 11 reglas incumplidas a 0; solo queda el selector del banner de demo (13px), que no se publica.
Una prueba nueva (`savia/web/tests/mobile-native.test.mjs`) falla con el CSS anterior y pasa con el nuevo; corre en el CI `savia-v2.yml`.

## Antes y después

Medido con [ui-audit.js](ui-audit.js) en la misma pestaña: preset iPad Air horizontal (1180×820), rol Dueña, `#/venta`.
Datos completos: [before.json](before.json), [after.json](after.json).

| Regla (fuente) | Antes | Después |
| --- | --- | --- |
| Hover solo con puntero real (`mobile-native`) | 3 reglas sin condición | 0 |
| Destello gris al tocar | `rgba(0,0,0,0.18)` | transparente |
| Ajuste automático del texto | `auto` | `100%` |
| Tirar para recargar en medio de una venta | `auto/auto` | `none/none` |
| `touch-action: manipulation` en controles | 0 de 54 | 54 de 54 |
| Controles seleccionables como texto | 54 | 0 |
| Respuesta al presionar (`review-animations`: 100–160ms, ease-out, scale 0.95–0.98) | ninguna | `scale(0.97)`, 120ms ease-out; desactivada con movimiento reducido |
| Alturas con `100vh` sin `dvh` | 4 | 0 (se conserva `100vh` como respaldo) |
| Campos con letra menor de 16px (iOS hace zoom) | 5 | 1 (`demo-role`, solo demo) |
| Controles menores de 44px (regla propia de `app.css`) | 5 | 0 |
| `theme-color` | ausente | `#f6f5f1` en `index.html` y `etiqueta/index.html` |
| Animaciones de más de 300ms o con `ease-in` | 0 | 0 (no se agregó movimiento) |

Con dos prendas en el ticket, ningún control visible mide menos de 44px y el ticket no se desborda.
Caja, Inventario e Historial: 0 controles menores de 44px y sin desborde horizontal.
Etiqueta se revisó con una captura; se ve igual salvo los selects a 16px.

## Comandos

```sh
node --test savia/web/tests/mobile-native.test.mjs      # antes: 8 de 9 fallan; después: 9/9
node --test "savia/web/tests/*.test.mjs" "savia/web/scanner/*.test.mjs"   # 204/204
cd savia && npx biome check web/tests/mobile-native.test.mjs
python savia/tools/build_demo.py   # recompilar antes de medir en :8876
```

Ejecutar `node --test` desde la raíz del repositorio; desde `savia/web` fallan rutas de otros tests.
`npx biome check web` muestra errores solo en `photo-decode*` y `etiqueta.mjs`, trabajo sin commit de otro agente.

## Límites

- Chromium de escritorio solo prueba las declaraciones y los valores calculados.
  Hover pegajoso, zoom al enfocar, demora del doble toque y tirar para recargar se verifican solo en un teléfono o tablet real. No hay emulador iOS ni Android en esta PC.
- `:active` no se puede forzar desde JavaScript; la respuesta al presionar está verificada como regla, no como sensación.
- La tienda (`styles.css`) no se modificó: su SHA-256 está fijado en `evidence/releases/20261030/current-runtime-sha256.json` (lo comprueban `tests/luxury-editorial.cjs` y `tests/original-catalog.cjs`), y ese archivo tiene cambios sin commit de otro agente.
  Hallazgos pendientes en la tienda: 13 hover sin condición, `100vh` en `.campaign` y `.checkout-summary`, campo de correo del pie a 14px, sin `theme-color`.

## Siguiente acción

Abrir `http://<IP de la PC>:8876/` en la tablet de la tienda y probar: tocar una tarjeta, tirar hacia abajo en el ticket, enfocar el descuento.
Para la tienda: aplicar los mismos cambios cuando el archivo de evidencia esté libre, regenerando su hash en el mismo commit.
