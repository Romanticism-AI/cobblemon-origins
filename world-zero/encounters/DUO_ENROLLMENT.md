# Inscripción persistente de duplas (referencia offline)

Este módulo añade una frontera de inscripción entre los tres recintos de
nivel 3 y un eventual servicio de grupo autenticado. No hay autenticación
de Minecraft, sockets ni comandos emitidos. Tanto Scheduler como
DuoEnrollment deben abrirse expresamente en modo fixture; ni una cadena
proveniente del juego ni un scoreboard habilitan producción.

Una petición incluye ID de evento estable, mundo, época de reloj,
ID de grupo de la autoridad, revisión de miembros, reino, recinto, las
dos personas con nivel ya comprobado y vencimiento. La primera aceptación
congela el par, orden de roles, ticket numérico, UUID de la instancia y
vencimiento en **una sola** transacción. Un reintento exacto recupera el
mismo ticket; otro contenido con el mismo evento entra en conflicto. No
expide otro ticket a una persona con asiento activo, ni reexpide uno
vencido, ni modifica integrantes bajo la misma revisión. Una época
distinta para el mismo mundo falla cerrada: una restauración que cambia
el reloj requiere reconciliación separada del hardware/autoridad, no
admisión automática.

- `admit(req,now)`: ensayo devuelve created/repeat y mapeo,
  occupied/conflict/stale sin credencial para defectos esperables.
- `resolve(ticket=...,world=...,realm=...,epoch=...,revision=...,player=...,now=...)`:
  ambos asientos deben continuar presentes y exactos. Solo la autoridad
  futura puede entregar ese resultado al receptor de pruebas de combate.
- `revoke(...)`: confirma alcance y revisión del grupo, termina ambos
  asientos del intento y no toca victorias ni recompensas. El adaptador
  eventual debe revocar también scoreboards de ambos jugadores al salir
  o al reemplazar un grupo, incluyendo desconexiones. No emite comandos
  hoy.
- `Grant.scores()` es convenio de nombres, no autorización.
  No promover un scoreboard o un recibo del fixture a victoria nativa.
  La proyección de controles del datapack al scheduler y el puente
  nativo real siguen pendientes. Un grupo es un caso de ensayo y no
  añade requisitos de dos personas al PvE solitario general.

Verificaciones sin servidor: `python -B world-zero/encounters/test_duo_enrollment.py`
reabre la misma base, repite simultáneamente ocho veces, rechaza mundos y
épocas ajenos, grupos/roles alterados, IDs vencidos, doble asiento y nivel
o reino incorrecto; el modo live sigue rechazado. Estado de combate
permanece en 0, sin eventos de victoria ni outbox.

A fixed duo is also a persisted scheduler rule, not just a ticket-lookup
rule. Both original living roster seats must contribute to qualify a
guardian victory. If either leaves before journal settlement, the run
ends and both reservations are freed atomically. A surviving seat's
early physical return cannot turn the pair into a normal solo clear.
Historical tickets and witnesses are retained; a known half-live old
ticket is retired when reopening the enrollment store. An independently
issued higher-revision pair can then re-enroll, and revoking the old
ticket cannot affect its replacement.
