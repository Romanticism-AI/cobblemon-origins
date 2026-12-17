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
El reloj monotónico se valida en el adaptador con base estable tras reinicio.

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
