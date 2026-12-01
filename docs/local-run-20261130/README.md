# Ejecutar todo localmente con un comando (2026-11-30)

## Resultado

`python run.py` compila y sirve todo lo que funciona sin base de datos.
Motivo: una persona que siguió el README solo vio la tienda y no encontró la app del personal.
La app real de SAVIA y su API necesitan .NET 10 y SQL Server en Docker; `run.py` no los inicia.

| URL | Contenido |
| --- | --- |
| `http://127.0.0.1:8080/` | Página de inicio con enlaces |
| `http://127.0.0.1:8000/` | Tienda (`dist/`, de `prepare.py`) |
| `http://127.0.0.1:8876/` | App del personal SAVIA con API falsa (`savia/.out/demo-site`, de `savia/tools/build_demo.py`) |
| `http://127.0.0.1:8876/etiqueta/` | Etiquetas |

`run.py` envía `Cache-Control: no-store`.
Sin ese encabezado, el navegador reutilizó módulos viejos después de recompilar.

## Corrección incluida

En Venta, los productos sin tipo mostraban `null · Tallas S, M, L`.
El filtro de tipo también tenía una opción vacía.
`productCardLabel` y `catalogTypes` en `savia/web/screens/sale-logic.mjs` omiten el tipo ausente.

## Evidencia

- `node --test savia/web/tests/product-type-label.test.mjs`: falló antes de la corrección (función ausente) y pasa después.
- `node --test savia/web/tests/*.test.mjs` desde la raíz: 179/179 PASS.
- `npx biome check` sobre los tres archivos web: sin cambios pendientes.
- `python run.py --no-open`: los puertos 8080, 8000 y 8876 respondieron 200.
- Navegador (preview T3, perfil incógnito): "Probar como dueña" muestra 40 tarjetas, ninguna con `null`; el filtro lista cinco tipos.
- Tienda en navegador: título "Gala, novias y moda femenina · Martha Silva Store", 136 imágenes, sin imágenes rotas con `src`.

## Límites

- Probado solo en Windows 11 con Python 3.11.9.
- `python tests/check.py` pasó todas las etapas hasta "Asset audit regression"; ahí 3 pruebas fallaron con `WinError 1314` porque esta cuenta de Windows no puede crear enlaces simbólicos. La falla es del entorno, no de este cambio; las etapas posteriores no corrieron localmente.
- No hubo QA visual completo, móvil ni de accesibilidad.
- Un `prepare.py` falló una vez con `OSError: [Errno 22]` al escribir un PNG en `dist/`; el reintento pasó. Causa no demostrada (probable bloqueo temporal de archivo).

## Siguiente acción

Quien clone el repositorio: `git pull` y `python run.py`.
