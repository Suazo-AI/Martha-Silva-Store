# Reglas del repositorio

Entrada: [AGENT-START](docs/AGENT-START.md). Estado: [PROJECT-STATUS](docs/PROJECT-STATUS.md), [DECISIONS](docs/DECISIONS.md).
Código: [CODE-MAP](docs/CODE-MAP.md). SQL: [DATABASE](docs/DATABASE.md).
CI y los hooks ya comprueban registro de avance, deriva `src`/`dist`, migraciones congeladas y secretos.
`tests/test_agent_docs.py` falla si esta página los repite o si un check desaparece.

## Publicar

- Destino `Tony`; Jason autorizó publicar avances. No cubre runtime, despliegue, SQL de producción ni cuentas.
- Trabajar en el checkout Git canónico con rutas explícitas. No sobrescribir cambios ajenos.
- Antes de cada commit, actualizar el documento del área: resultado, comando, evidencia, límites y siguiente acción.
- Declarar entrega remota solo con `SYNCED`, SHA remoto y CI del mismo SHA. Si falla, ver [AUTO-SYNC](docs/AUTO-SYNC.md).
- No saltarse hooks ni usar force-push. Un entorno nuevo instala los hooks conscientemente.

## Juicio que ningún check cubre

- El sitio original de Cloudflare queda intacto. Sus archivos quedan separados e inertes: sin Worker, rutas, bindings ni credenciales históricas.
- No incorporar `.env`, cookies, perfiles, bases de pedidos o clientes, tarjetas, notas personales ni volcados del equipo.
- Medios solo por lista permitida, de fuente autorizada, con hashes y revisión visual. Una foto sustituida no es recuperación.
- Distinguir demo, original recuperado e investigación. Datos de muestra no son inventario; `localStorage` y el admin de demo no son seguridad.
- jsdom no es un navegador: no afirmar QA visual, móvil, accesibilidad o rendimiento sin esa prueba.
- Un SDK detectado no es una integración de pagos. Tarjetas son requisito de producción; proveedor y backend siguen pendientes.

## Comprobar

`python tests/check.py` (la primera vez con `--install`). En SAVIA: `python savia/tools/check.py`.
