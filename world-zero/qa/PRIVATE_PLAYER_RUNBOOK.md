# ORIGINS | Prueba privada con clientes autenticados

**No es una instrucción para arrancar ahora.** Sólo después de autorización
explícita de una prueba distinta del arranque de consola. No usar la copia
de inspección Creative, una partida existente ni el Lab anterior. No cambiar
EULA, autenticación, puertos, red, allowlist o despliegue para simular éxito.

## Preflight y custodia de evidencia

1. Fijar revisión exacta, SHA-256 del Anvil de origen y lista ordenada con
   hashes de los packs de esa instancia. Respaldar la configuración antes
   de probar; todos los gates parten apagados. Usar el perfil aprobado:
   Java/Fabric/Cobblemon de la rama, loopback, online-mode=true,
   enforce-secure-profile=true, whitelist, RCON/query/command blocks OFF.
   Si DNS, JWK, Microsoft/Mojang o lista blanca bloquean los joins, anotar
   bloqueo y **detener el playtest**. Nunca usar offline-mode o bots falsos.
2. Coordinador de prueba: tres cuentas de prueba auténticas y no-op, una por
   reino (la elección es persistente); mantener dos simultáneas para aislar
   casos. Una cuarta del mismo reino queda opcional para futura party
   verificada. Habilitar Adventure para las cuentas de prueba sólo en la
   instancia autorizada; es gestión del ensayo, no evidencia. No tepear
   para certificar rutas, cambiar de reino, class/XP/level, cronómetro de
   lente, fases, vida ni intentos desde consola. No usar `/kill` como
   evidencia de muerte de juego.
3. Consola sigue siendo diagnóstico: `datapack list enabled`, `list`,
   `data get entity <tester> Pos`, `scoreboard players get <tester> <objetivo>`.
   `Done`, UUID visto, confianza de parser o un `say PASS` no prueban
   presencia, movimiento, acción ni resultado. Guardar logs y capturas
   privadamente, sin publicar nombres, UUID, IP, tickets de cuentas ni
   claves. Si no hay colector auténtico, el estado es **sin prueba de cliente**.
4. Para obtener recibos, provisionar un colector servidor explícitamente
   confiable que observe el handshake autenticado, la conexión del
   jugador, sus comandos de red, su posición, los eventos reales de
   muerte/respawn y scores de sólo lectura. El colector **no se incluye
   ni se monta aquí**. No convertir texto de consola, vídeo o suposiciones
   en eventos del colector. La clave HMAC del colector queda separada
   del operador de consola. La verificación autentica al colector
   configurado, no a un emisor arbitrario con acceso a esa clave.
   Existe un [adaptador nativo de ciclo de conexión](native/private_lifecycle/README.md)
   que no se registra ni firma recibos: JOIN/LEAVE por sí solos no prueban
   etapas, persistencia ni una sesión de ensayo completa.

## 1. Arrival ⇒ clase

Si vas a usar el paquete ensamblado de ensayo, antes de que entre nadie
puedes preparar y verificar los cuatro módulos de entrada con:

```text
function origins_canonical_discovery:entry/prepare
function origins_canonical_discovery:entry/verify
function origins_canonical_discovery:entry/arm
function origins_canonical_discovery:entry/ready
```

No repitas el armado si `entry/ready` ya tiene éxito. Tras salir todos,
`function origins_canonical_discovery:entry/stop` desarma los cuatro
módulos y libera únicamente los tickets de Arrival que se solicitaron.
Este perfil requiere Overworld vacío para preparar, armar y detenerse.
No abre whitelist, no concede niveles, no habilita profesiones o
recompensas y no activa guardianes. Los siguientes comandos manuales son
la alternativa cuando no está incluido el perfil.


Operador autorizado, sin jugadores conectados: solicitar únicamente
los chunks de las cuatro plataformas con
`execute in minecraft:overworld run function origins_canonical_arrival:operator/preload`.
No arma Arrival. Repetir los cuatro diagnósticos hasta que respondan.
`operator/disarm` o una recarga libera solo los tickets que agregó el paquete. Los centros
son Archive `(-90,76,-101)`, Articuno `(-1176,116,-502)`, Zapdos
`(672,79,290)` y Moltres `(-896,104,673)`.
Validaciones **sólo de diagnóstico**:

```text
execute in minecraft:overworld if function origins_canonical_arrival:archive/valid run say ARCHIVE_BLOCKS_OK
execute in minecraft:overworld if function origins_canonical_arrival:pad/articuno run say ARTICUNO_PAD_OK
execute in minecraft:overworld if function origins_canonical_arrival:pad/zapdos run say ZAPDOS_PAD_OK
execute in minecraft:overworld if function origins_canonical_arrival:pad/moltres run say MOLTRES_PAD_OK
execute in minecraft:overworld run function origins_canonical_arrival:operator/arm
scoreboard players get #armed owca_gate
function origins_canonical_class:operator/arm
scoreboard players get #armed owpa_gate
```

`origins_canonical_arrival:operator/set_entry_spawn` cambia spawn/gamerule:
sólo en copia privada donde se autorizó ese cambio; no es obligatorio
para inspección, no se llama desde un fixture ni teletransporta testers
para fingir un arribo. Si la posición de inicio de invitado no es Archive,
registrar la discrepancia antes de ensayar.

**Cliente real** en Archive: `/trigger owca_input set 1`, luego 10 Articuno,
20 Zapdos o 30 Moltres. Consultar región antes=0, después=1/2/3,
teletransporte *propio del flujo* y protección con `owz_entry_safe` de
1–80 ticks. Alejarse o dejar que se extinga; no escribir el score. Una
segunda elección no cambia su hogar.

**Cliente real** en su corte tras protección: `/trigger owpa_pick set 10`
y clase 1 Warrior, 2 Rogue, 3 Hunter, 4 Mage, 5 Priest. El registro 6 Guardian
queda reservado; el menú no lo ofrece y el comando directo debe rechazarse
sin crear progreso ni modificar perfiles existentes. Confirmar
`owzp_class`, home alineado `owpa_home`, `owzp_lv=1`,
`owpa_slot1=1`, y reintento a otra clase rechazado. El antiguo
`owzp_pick` es otro ejercicio. Slot 1 no expone por sí solo habilidad,
combate, efecto de talento ni Bond. Retener snapshots con posiciones.

## 2. Nueve recintos secos: readiness, no victoria

**Progresión y frontera del ensayo:** una clase crea nivel 1. En la
copia privada, antes de aceptar el primer contrato, activar sus fuentes
reales de herramienta, recolección y taller, el gate local
`#<realm> owxw_gate` y después
`function origins_canonical_contract:operator/arm_onboarding`.
La aproximación, el margen y la reparación pagada pueden aportar tres
hitos al personaje de prueba. Verificar el resultado desde el cliente
sin editar scores. Esto no concede crédito retroactivo. La expedición opcional posterior
se activa de forma independiente: revisar `CANONICAL-EXPEDITION-XP.md`
antes de probar los hitos y comprobar desde el cliente los niveles 4–10.
Un hito de reconocimiento no certifica victoria, botín o huevo.

La versión canónica corregida requiere `#armed owca_gate=1`, no
`#build owz_state` del Lab. Verificar revisión exacta del patch antes
de intentar cualquier otro gate; un arranque anterior no se convierte
en comprobación retrospectiva. Con sólo un recinto comprobado por
manifiesto SHA y examen del mundo, y con permiso para ese entorno:

```text
function origins_starter:geometry/verified
scoreboard players get #geometry ocs_ctl
scoreboard players set #room_<site-id> ocs_ctl 1
scoreboard players set #armed ocs_ctl 1
```

Las dos flags son **opt-in**, jamás prueba del mundo ni de una acción.
No armar todas para simular pruebas. Para la emisión solo, sólo un pack
compilado con HMAC externo y policy de la instancia aprobada:
`function origins_solo:operator/bootstrap` (primera vez, rango reservado),
`function origins_solo:operator/arm`, luego
`execute as <tester> at @s run function origins_solo:operator/admit`.
Esto provisiona una credencial solo si los requisitos reales se cumplen;
no registrar el comando administrativo como resultado. El pack OFF no
es un emisor. Una dupla no se crea con esos comandos; necesita autoridad
de roster aparte y la prueba no afirma que ésta exista desplegada.

IDs de control: 1 Moraine, 2 Reedglass, 3 Cinderline, 4 Iceglass,
5 Fulgar, 6 Blackglass, 7 Whiteout, 8 Thunderhead, 9 Ashen Crown.
Posiciones, SHA y anclas de retorno exactas en
`world-zero/encounters/starter/placements{,-level6,-level10}.json`.
Para cada caso, caminar inicio→preparación→prueba→combinación→retorno.
Cliente: iniciar con `/trigger ocs_request set 1`; confirmar cada
control caminando y usando `set 2` una vez por control; al terminar el
regreso `set 3` revoca. `set 4` sólo consulta. Registrar avance 1/2/3/4
y nonce cerrado, no un teletransporte ni un resultado de Pokémon.

Diagnóstico de intento real, sin setters de evidencia:

```text
scoreboard players get <tester> owz_realm
scoreboard players get <tester> owzp_lv
scoreboard players get <tester> owzp_xp
scoreboard players get <tester> ocs_nonce
scoreboard players get <tester> ocs_seen
scoreboard players get <tester> ocs_group
scoreboard players get <tester> ocs_site
scoreboard players get <tester> ocs_role
scoreboard players get <tester> ocs_size
scoreboard players get <tester> ocs_min
scoreboard players get <tester> ocs_bw
scoreboard players get <tester> ocs_stage
scoreboard players get #r<nonce> ocs_live
```

A debe probar `set 2` en el recinto ajeno mientras B en consulta `set 4`
desde su propio recinto. Observar dos sesiones simultáneas, reinos y
nonces distintos, etapa de A sin mover y B independiente. Es **aislamiento
multicliente**, no combate dúo. Una futura dupla autenticada tendría que
ejercitar presencia, expulsión, reingreso y revocación de las dos sesiones
sin transferir ni confundir el ID de intento.

## 3. Iceglass independiente

No utilizar la lente antigua que lee `owzc_level` del Lab. Probar sólo
la variante canónica con `owzp_lv=6..10`, Articuno y `owz_entry_safe=..0`.
Se verifica `origins_iceglass_optics:geometry/ready` en Overworld
(consúltese el namespace exacto del ZIP; debe coincidir con el script
canónico), no se escribe ningún score de construcción. Sólo tras autorizar
ese pack y esas cuatro celdas, `scoreboard players set #private owio_gate 1`.
La recarga debe devolver `#private owio_gate=0` y limpiar `owio_use`.
No habilitar de nuevo automáticamente.

Desde Grounding Shelf, West Lens y East Lens, apuntar a sus respectivos
bloques reales indicados en ICEGLASS_OBSERVATION.md y pulsar
`/trigger owio_use set 1` una vez en cada estación. Esperar 25 ticks
entre pulsaciones; no esperar más de 1.800 ticks con la observación
abierta. En Transfer Rail, apuntar al cobre: `set 2` si lecturas iguales
(Parallel), `set 3` si distintas (Crossed). Confirmar `owio_stage=2`,
registrar los cuatro primeros impactos de ojos del colector y comprobar
que `ocs_stage` no cambia. No escribir `owio_west/owio_east` ni
dar XP para completar. Volver caminando.

## 4. Muerte, reconexión y continuación

En un caso separado, anotar intento activo e identificador. Provocar
muerte **por comportamiento normal del juego** en la copia acordada.
Requiere evento muerte del servidor y solicitud respawn de cliente; tras
respawn posición cerca de su misma corte, contador de muerte +1,
`ocs_nonce` ausente y marcador previo ya cerrado. No administrar
daño o muerte desde consola. Hacer otra prueba de desconexión y
reconexión real: mismo UUID pseudonimizado y distinta sesión verificada;
mismo reino y clase, sin reasignar automáticamente el ticket. Anotar
casos en que uno de los dos eventos no fue recogido.

Para una pausa/recarga, guardar y cerrar sólo por la autoridad del
ensayo; disarm de arrival/class por sus funciones y de lens/rooms por
sus gates; solo dispone de `origins_solo:operator/disarm`. No borrar
scoreboards, resetear personajes, ni simular registro anterior. En
reanudación corroborar el mismo origen de mundo/packset/época y puertas
desarmadas. Si hubo rollback, cambio de binarios o reinicio de reloj,
abrir un nuevo run. Los casos sin final se vuelven a intentar con nuevo
challenge, nunca se completan a mano. El archivo se amplía en orden.
El informe de casos pendientes indica dónde retomar.

## Comprobar el diario (offline)

```sh
python -B world-zero/qa/check_private_player_journal.py EVENTS.jsonl \
  --trusted-run PRIVATE-TRUST.json --key-file PRIVATE-COLLECTOR-KEY
```

Se requiere un trust file externo `origins/private-client-trust/1` con
mode (fixture o authenticated), run y collector aleatorios de 32 hex,
source_revision Git de 40 hex, hashes world_sha256/packset_sha256 de
64 hex. El packset se acordará antes del ensayo y no incluye ningún
secreto. Conciliarlo con la copia exacta de la build autorizada y los
perfiles auténticos. El emisor firmado debe usar objetos
`{"event":{seq,run,prev,tick,type,source,payload},"mac":"…"}`: MAC
HMAC-SHA256 del JSON canónico del evento (UTF-8, sort_keys, separadores
compactos, sin newline), prev es SHA-256 del wrapper completo así
serializado o 64 ceros al inicio. Append-only, ticks crecientes en la
misma época, IDs de jugador/sesión/challenge como 32 hex privados.
No publicar el material íntegro. El código y su test especifican
eventos y payloads exactos: inicio de configuración, sesiones
auténticas, challenge, intención de comando de red, observación
del servidor y checkpoint. Death/respawn/leave/join requieren la
relación causal por secuencia. Conserve el último digest firmado
para impedir volver a una evidencia antigua.

Hay 19 casos, incluyendo ingreso/elección para cada reino, nueve
recintos, lente y ciclo de vida. Para un resultado completo debe
cerrarse el checkpoint firmado del mismo run. Una cadena parcial
válida informa pendientes; un diario recortado, adulterado o sin
colector confiable no certifica nada. En modo fixture nunca sale
`authenticated_client_verified=true`. El checker no configura
multijugador, no arranca juego, no recoge credenciales, no audita
guardianes nativos ni confirma recompensas. No usarlo para autorizar
una subida, instalación o apertura del realm.

### Single-action preflight pilot (candidate, no runtime hook)

`check_private_arrival_pilot.py` independently checks one Articuno selection:
a qualifying join, an ordinary `trigger owca_input set 10` at the Archive,
the matching canonical transfer dispatch, and a later read-only Stillwing
state with protection and no class change. It requires the exact reviewed
source revision, world, ordered pack-set and preflight digests independently
of the journal, and the final seal retained separately. Logout and seal
are part of the same bounded record.

```sh
python3 -B world-zero/qa/check_private_arrival_pilot.py JOURNAL.jsonl \
  --reviewed-launch REVIEWED-LAUNCH.json --key-file TRUSTED-KEY \
  --expected-seal EXPECTED_FINAL_SHA256
```

The reviewed launch must come from independent runtime custody, not from
values extracted from the journal under review. This verifier does not
collect evidence or change the server, and a successful synthetic test
cannot satisfy authenticated arrival. It never produces the wider
player acceptance, boss, species ownership or reward evidence. The
existing full journal remains a separate gate.

The disabled writer-side pilot now consumes typed observations and emits
the eight-record journal in exactly the format the verifier reads. It
never registers server callbacks itself. The actual packet predecessor,
canonical dispatch, independent next-tick snapshot and source-build
attestation remain required on an authorized running host. The Java to
Python interop test uses synthetic observations; it does not satisfy
any of those live requirements.
