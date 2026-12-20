# Contratos de mazmorra de ORIGINS

Catálogo de nueve rutas en tres reinos. Los niveles 3/6/10 salen del
diseño del mundo, no de los archivos de puntajes del fixture. Los niveles
reales y cualquier prerrequisito de hito deben venir del servicio de
progresión una vez validado. Las profesiones son ayuda/recuperación si se
aprueban; nunca requisito obligatorio sin alternativa estándar ni sustituto
del nivel de personaje. No se bloquea una salida, un mirador de lectura o la
posibilidad de combate por una clase, vínculo, herramienta o profesión.

## Qué es jugable y qué es un contrato futuro

Las nueve aproximaciones y los anclajes de autoría corresponden al commit
`727bd3389c8c96ef6b5d04a974db3c0bf8b33967`. No incluye la escala macro
regional ni la geografía global de expedición. Las rutas son fuentes voxel. Las pruebas
actuales de válvulas, lectura, contrapeso o roles son fixtures de
interacción. El plan de guardianes de milestones.json registra propuestas,
no cambios al roster. Los nombres no aprobados nunca se muestran como
combate real. El compilador lee los anclajes de autoría sin importar
módulos, valida los nueve y produce tres planes (Moraine, Reedglass y
Cinderline) para una futura API de encuentros. Las coordenadas de guardián
son espacios propuestos, no entidades. Siempre se imprime
placementVerified=false, aun con desplazamiento de composición.

- Preparar en la zona cómoda, probar una lectura, combinar bajo presión,
  vencer con el adaptador nativo y volver por un camino comprobado.
  Error implica relectura o repliegue, nunca encierro o daño permanente
  durante la preparación. La salida voluntaria no requiere usar el
  verificador de victoria.
- Zonas activas futuras: la instancia y el UUID del guardián mandan,
  nunca el nombre visible, el eco, un advancement por clic, la distancia
  al cadáver, el scoreboard de pack ni un spawn salvaje.
- Dos personas como mínimo sólo para confirmar el hito 10. Las de 3/6
  permiten marcha solitaria. Lista de participantes fijada al iniciar;
  sólo aporte verificado convierte a un participante en elegible. Al caer
  por debajo del mínimo, libera el intento. La cadencia de repetición,
  montos de XP, tasas y contenidos de recompensa están sin definir.
- El hito 10 requiere primero batalla Alfa nativa y luego confirma el
  huevo inerte ante al menos dos elegibles del mismo intento. El huevo
  no se captura, evoluciona, transfiere ni paga. Luxray/Camerupt son
  propuestas Wild Only; no se vuelven vinculables. Se integra ownership
  de facción aparte: verificar autoridad/delegación, idempotencia por
  reino/evento, commit persistente y lectura tras reinicio antes de
  habilitar bono. Nunca infiere propiedad de snapshots de scores, ni
  entrega el bono al jugador que clickeó. Aún no hay tasas ni bonos activos.

## Referencia durable, no servidor

El scheduler Python/SQLite es un modelo ejecutable; no da acceso a
un endpoint, no se carga en un datapack y bloquea toda mutación salvo
cuando el harness lo abre como fixture explícito. No contiene autorización
criptográfica. Un adaptador futuro debe autenticar jugadores, grupo,
mundo, ámbito/posición, entidad, callback nativo y ventana del intento.
La prueba de retiro no llama teletransporte: salir a pie permanece disponible.
El reloj monotónico se valida en el adaptador con base estable tras reinicio. El
ensayo persiste el momento de vinculación del guardián: la victoria no puede
ser anterior a la vinculación ni ésta al último control. Un identificador de
guardián solo se vincula una vez; una repetición en otro mundo no se acepta.
Una vinculación antigua sin fecha conserva el asiento, pero no admite una
victoria nueva: se debe salir y crear un intento con otro guardián.


El retorno deja un evento espacial distinto por jugador que aportó en la
batalla (y, en nivel 10, que también presenció el huevo). El momento en que se
abrió la fase de retorno se conserva tras reiniciar. Dos observaciones
personales pueden llegar en orden inverso: se exige que cada una sea
posterior o igual a esa apertura, sin adelantar el desbloqueo respecto
del último retorno observado. Una salida voluntaria con hora anterior
al progreso ya observado no puede quitar el asiento inscrito. El primer
retorno no da crédito a los otros ni cierra el intento. Se liquida una vez que
todos los elegibles aún presentes registran su propio regreso. Una salida
voluntaria sin regreso verificado no cobra; la liquidación del huevo aún
exige dos regresos acreditados. Un registro antiguo que heredó el evento
de otro jugador no desbloquea el hito: debe verificarse en una nueva visita.
Esto sólo está probado en el scheduler de ensayo, no en Cobblemon autenticado. Cada intento de
entrega en el fixture rota la solicitud al final de una cola persistente,
en la misma transacción que toma su lease. Una entrega aplazada no bloquea
las ya en espera, ni los nuevos regresos adelantan indefinidamente un
reintento. Se conservan el identificador del recibo y las entregas ya
confirmadas. No hay un proveedor de recompensas activo.

El scheduler de referencia comprueba el prerrequisito de nivel 6/10 para
cada jugador inscrito, en el mismo mundo y antes de abrir el intento. La
victoria de fixture no basta: el crédito se escribe al completar el
retorno y sólo para participantes elegibles que siguen presentes. Este
crédito de progresión no crea por sí solo una recompensa, y no se
reconstruye a partir de resultados históricos sin registro. Las tres
cadenas se comprueban al reabrir SQLite; no hay adaptador autenticado ni
combate Cobblemon verificado por estas pruebas.

El commit de crédito y la recepción en outbox comparten transacción.
Reentrega tras expirar el lease usa **la misma clave**. El sistema de entrega
debe persistir una deduplicación por esa clave junto con la entrega y
devolver la misma evidencia si se repite: SQLite no hace mágicamente
exactamente-una-vez a comandos de inventario, XP o integraciones externas.
Sin política aprobada no se crea recibo. No registrar una recompensa
como entregada por el solo hecho de crear un registro. El experimento
persistente queda fuera del mundo; no reemplaza evidencia de Fabric,
Pokémon nativos, progresión o grupos reales.

```sh
python -B world-zero/encounters/test_encounters.py world-zero
python -B world-zero/encounters/compile_encounters.py world-zero /tmp/dungeon-plans.json
```

## Cierre del huevo y bono de reino

El resultado nativo, la ceremonia y el retorno son tres comprobaciones
separadas. El intento conserva un sello del huevo con los IDs del callback
nativo y de la ceremonia, y los testigos. No queda sellado hasta que al
menos dos testigos de ese mismo grupo sigan presentes y uno valide el
retorno. Si se pierde esa evidencia, la salida física sigue abierta;
no se completa el hito ni se emite recompensa del encuentro.

La autoridad de reino puede aceptar un sello cerrado en una transacción
que persiste juntos titular, política aprobada y derecho al bono. En esta
versión no existe transferencia implícita. No se concede propiedad por
pulsar un display, pertenecer al mismo reino o repetir un evento. Un
derecho persistido se puede leer por mundo, reino y facción autenticada,
pero no dice que el bono se entregó. No se conectó un efecto de juego ni
se definió su magnitud, duración o alcance. Toda mutación sigue desactivada
fuera del fixture de prueba. Los intentos históricos sin sello no se
retrovalidan.

`python -B world-zero/encounters/test_ownership_gate.py` verifica rechazo de
un eco, un tercero, una política desconocida, pérdida de testigo, cambio
de dueño por replay, retraso antes del retorno y persistencia tras reinicio.

## Guardian/egg cohort departure

A running Alpha attempt previously survived a qualified departure when
present players met the numerical admission minimum but some never earned
the guardian victory or egg witness. Those remaining seats could be
locked until attempt expiry with no possible settlement. The scheduler
now abandons an impossible post-victory cohort and releases its seats;
viable remaining qualified/egg witnesses can still complete. No lost
witness receives credit, no incomplete egg is sealed, and no reward is
dispatched on abandonment. Three persistent SQLite fixture cases cover
pre-egg and post-egg abandonment after restart, plus a viable three-to-two
party return. Related scheduler/mailbox, ownership and faction tests
passed. Native Cobblemon/qualified authority remains untested.

### Durable entrance credit

An L3/L6 milestone index cannot open the next room without both the exact
prior room's original native guardian proof and each named entrant's
own settled physical return after that room's return gate. Reopening the
fixture database or reusing a prior proof in another attempt does not
restore entry. A fresh valid re-clear can repair the index of a broken
old attempt; an intact first clear keeps its original pointers.

The normal L3/L6 solo alternative uses a singleton guardian binding.
A player may still open a fresh solo attempt, and a genuinely earned
post-victory personal return retains its existing credit. Once a
guardian is bound with a group, however, dropping to a single remaining
seat before victory closes that attempt instead of changing its
difficulty retroactively. The surviving player can immediately bind
another guardian in a fresh solo challenge. Old in-flight bindings
without the original headcount cannot be inferred to be solo. The
signed fixture inbox does not stage a lone outcome for a group
specimen. This does not alter signed receipt bytes or enable a host.

### World-local expiry

A fresh entrance sweeps expirations only in the authorized world's
clock domain. Delayed movement, battle binding, return or disconnect
callbacks can expire only their exact run. An unknown/nonmember
departure cannot advance any lifetime. Global per-player seat locking
still prevents an unrelated world from taking the place of a pending
original return. Actual same-world expiry releases the seat and
requires a fresh attempt; it never grants outstanding rewards.
