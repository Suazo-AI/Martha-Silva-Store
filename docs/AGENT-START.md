# Continuar Martha Silva / SAVIA

Actualizado: 2026-12-04. Entrada común para cualquier agente; no requiere Graphify.
Checkout: `C:/Users/Jason/MARTHA-SILVA/github`. Rama: `Tony`.
Remoto: `Suazo-AI/Martha-Silva-Store`. No trabajar sobre las copias históricas del folder padre.

## Leer lo necesario

1. Leer [AGENTS](../AGENTS.md) y las reglas aplicables del equipo anfitrión.
2. Leer [estado](PROJECT-STATUS.md), [decisiones vigentes](DECISIONS.md) y `git status --short`.
3. Localizar el área en [CODE-MAP](CODE-MAP.md); leer su fuente y contrato antes de editar.
4. Para SAVIA v2, leer [PLAN](../savia/docs/PLAN.md) y [avance actual](savia-completion-20261116/README.md).
5. Para SQL, leer [DATABASE](DATABASE.md) y el contrato del área. La [validación local de noviembre 7](completion-20261107/local-validation/README.md) corresponde al backend anterior.

Prioridad de fuentes: instrucción vigente de Jason → contrato aprobado → código del candidato
→ evidencia con fecha/hash → propuesta histórica. Un conflicto se registra; no se resuelve inventando capacidades.
El índice y cualquier grafo son ayudas de navegación, nunca autoridad de permisos, esquema o aceptación.

## Tareas que Jason pospone

Registrarlas en el [backlog de aprendizaje](learning/backlog.html) según [su contrato](learning/README.md).
No marcar una habilidad como demostrada por una explicación o una entrega del agente.

## Cuando un paso requiere las manos de Jason

Presentar decisiones y pasos como Artifact publicado; las rondas de decisión siguen el skill global `align`.
Antes de pedirle un paso, dejar el preflight en verde: si el agente puede comprobar por código que el
paso va a funcionar, primero lo comprueba, y solo entonces lo pide.

## Estado compartido entre agentes

- **Candidato:** fijar rama, `git rev-parse HEAD` y cambios locales. Un worker usa el worktree administrado por T3
  con sus rutas asignadas; la integración y publicación en el checkout canónico pertenecen al primary.
- **Evidencia:** reutilizar resultados aceptados cuando sus fuentes y alcance sigan vigentes.
  Separar pruebas históricas, simuladas, SQL y navegador → API → SQL. Una CI anterior no cubre un SHA nuevo.
- **Registro:** actualizar el documento del área, el plan o ledger del producto, y DECISIONS si hay una decisión nueva.
  El [ledger](pipeline/ledger.json) y `python tools/delivery_status.py` conservan el alcance del backend anterior.
- **Hallazgos:** registrar causa demostrada o hipótesis, evidencia, dueño, siguiente acción y comprobación de cierre.
- **Permisos:** comprobar el alcance vigente antes de SQL, recuperación, cambios de seguridad, cuentas, merge o despliegue.

No ejecutar scripts históricos de arranque, bootstrap Owner, reinicio, migración o vigilancia por encontrar sus archivos.
No repetir autorizaciones de un solo uso. Delegar según `C:/Users/Jason/AI-OS/rules/orchestration.md`.

## Historial

[Continuación de noviembre 7](completion-20261107/README.md), [CSRF](session-csrf-20261107/README.md),
[Owner](owner-recovery-20261107/IMPLEMENTATION.md), [validación del 3 de noviembre](testing-20261103/README.md),
[venta multiartículo](multiarticle-20261104/README.md), [sprint anterior](sprint-20261104/README.md),
[N5](n5-browser-20261105/README.md), [reconciliación](reconciliation-20261103/README.md), [MAINTENANCE](MAINTENANCE.md).
