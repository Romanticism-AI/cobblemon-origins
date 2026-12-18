# Pruebas jugables automáticas de ORIGINS

**GitHub Actions**, no una extensión instalada en la cuenta del jugador. El
job `World Zero CI` construye el mundo y ejecuta [Mineflayer](https://github.com/PrismarineJS/mineflayer)
contra el servidor oficial Java 1.21.1, validado por SHA-256. Los bots mueven el
perfil con comandos permitidos a jugadores, seleccionan menús, equipan objetos
y atacan entidades de interacción; no son operadores. El proceso falla si
cambia un resultado esperado. Actions conserva `ORIGINS-Vanilla-Bot-Gameplay-Evidence`
y no sube mundos que ya hayan sido jugados, el JAR, claves ni logs de sesión.
El resumen de Actions distingue los casos aprobados de los que faltan.

La prueba cubre los tres hogares desde Threshold Archive, el alta de tres
clases y el rechazo de cambios. En cada reino verifica caída y muerte
nativas a partir de una posición controlada fuera del hogar, reaparición
en el santuario elegido, conservación de reino, clase e inicio de habilidades,
y fin natural de la protección. En Zapdos también obstruye temporalmente las dos
celdas centrales de aire de Stormlee: el jugador reaparece a salvo en
Threshold Archive sin perder su reino ni borrar la muerte pendiente, y
retorna automáticamente a Stormlee al restaurar el paso. La copia
desechable revierte ambos bloques incluso si falla una aserción. En Articuno comprueba la emisión de una
herramienta, nueve golpes de extracción contra tres nodos, el rechazo de
una segunda extracción de un nodo agotado, una receta y su consumo al
pagar una reparación, XP de nivel 1 a 3 sin inyectar scores ni ítems, y
el rechazo de un talento futuro y de cambiar una rama ya elegida. Con
todos los espacios ocupados por la herramienta y bloques inertes de la
prueba, Minecraft rechaza el último golpe: no entrega madera, no desgasta
el hacha y no agota el árbol. Al liberar un espacio, el reintento entrega
una madera y descuenta un solo uso. En
Zapdos recoge tres fibras de Stormfern y obtiene un vendaje y un cataplasma
reales a través de Artisan y Alchemist, verificando que las recetas rechazan
rango insuficiente y falta de insumos sin otorgar XP de clase. Comprueba
que los perfiles sobreviven a una reconexión. En Moltres el bot mina cobre
de dos calidades y fabrica Blackglass Rivet y
Cistern Fitting: primero gasta la calidad menor y luego combina dos
calidades, sin conceder XP de clase ni saltarse requisitos de taller. También
camina cinco bloques de ida y cinco de vuelta sobre Cinder
Survey Gantry, con confirmación del servidor y sin teletransporte durante
la caminata. Las posiciones del circuito de
profesión se colocan con consola sobre puntos revisados: no es una prueba de
recorrido completo ni de la calidad visual del mapa.

En Cinderline Quarry comprueba otro tramo: camina desde el contacto con la
ruta exterior hasta Survey Cut y vuelve por esa misma entrada. Son treinta
bloques de ida y treinta de regreso, cruzando la garganta estrecha, con
confirmaciones del suelo, el espacio libre y las posiciones por Minecraft.
Se prepara el punto de partida una sola vez. No comprueba acceso por nivel,
ascenso, batalla, salida alternativa ni la ruta completa desde el santuario.

En Reedglass Sluice, el bot comprueba que la lámpara de Flood Datum es
el primer bloque en su línea de visión desde dos puntos reales del camino.
Mirar en dirección contraria no la detecta. Son colocaciones de prueba,
no un recorrido real ni un juicio de iluminación o calidad artística.

La misma visita de Cinderline toma además la salida alta, sin repetir
el teletransporte de preparación. Desde Survey Cut se comprueban con el
cursor la lámpara de agrimensura, el primer tramo de techo cian y una
lámpara de retorno. El cliente asciende tres peldaños naturales hasta
la terraza y pisa el basalto de la conexión exterior independiente.
Son 62 bloques de ida y 62 de vuelta. El retorno baja por gravedad
hasta Survey Cut. Las consultas de consola sólo verifican ubicación;
no se carga ni se simula un guardián, premio o despeje.

Un segundo escenario de Articuno obtiene niveles 4, 5 y 6 a través de
tres puntos de reconocimiento de Moraine. En Iceglass Relay apunta a
bloques reales, lee ambas lentes, comprueba que mirar al lugar equivocado
y seleccionar la respuesta incorrecta no resuelven el puzle, y luego
completa la alineación correcta. Los cuatro puntos de reconocimiento
restantes otorgan niveles 7–10 (45 XP acumulada): visitar antes el último
no permite saltar el orden, y repetir el primero no paga dos veces. El
perfil conserva XP, puntos y el registro al reconectar. La óptica no paga
XP y el reconocimiento no es una victoria de mazmorra. Se usa
teletransporte de preparación entre puntos: no certifica el recorrido.

La prueba física de Moraine Intake es independiente del reconocimiento.
Después de volver a conectar en Stillwing, el cliente Adventure se coloca
una vez en el contacto exterior y camina treinta bloques hasta Settling
House. Cruza Screen Gallery y baja dos bloques por gravedad, sin saltar
ni teletransportarse durante el tramo. Minecraft confirma ambos extremos.
No se prueba el ascenso de vuelta, el acceso por misión o la claridad visual.

En Zapdos, **First Hunt Trail** prueba las ocho paradas del diario desde
Stormlee Sanctuary hasta Rushwater Entrance. Adventure sigue el camino
seco y sube los desniveles mediante controles normales del cliente. Cada
parada debe avanzar exactamente una etapa y anunciar la siguiente; la
última confirma Rushwater Flats. El cliente vuelve caminando al santuario
sin correcciones del servidor, XP ni progreso adicional. La suite no
incluye una cacería de Cobblemon ni una inspección gráfica.

Para repetir solo este itinerario en una copia Vanilla nueva y privada:

```sh
bash world-zero/qa/gameplay/test_stormlee_trail.sh REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture
```

Desde Settling House se comprueba un segundo tramo de **Moraine Intake**:
el bot baja el umbral de drenaje hacia Runner Vault, gira en el extremo
este, sigue la galería de inspección y sale por el contacto exterior
original del retorno. Recorre 124 bloques de ida y 124 de vuelta; la
subida exige un salto normal. No se recoloca al cliente entre las dos
pruebas, no se invoca ningún guardián, y la consola sólo comprueba la
presencia en los puntos declarados. El suelo seco, la banda cerámica y
el contacto exterior pertenecen al mapa real. No se prueba acceso por
nivel, victoria, iluminación ni la lectura visual durante un combate.

**Reedglass Sluice** prueba la retirada desde la parte posterior de
Relief Chamber por el corredor de inspección sur. La galería no usa el
paso de Diversion Gallery ni la puerta de combate. Dos lámparas físicas
y Flood Datum se comprueban con el primer bloque alcanzado por el rayo
de la mirada. El cliente cruza la junta de ladrillo y toba hasta Freight
Road, baja cuatro desniveles y vuelve con cuatro saltos normales. Son
unos ochenta bloques de ida y otros tantos de regreso. La autoridad de
la sala permanece desactivada; la única colocación previa es al inicio.
No se verifica acceso por nivel, victoria, recompensa ni aspecto en un
cliente gráfico.

Dos clientes conectados al mismo tiempo compiten por el mismo árbol en
Frostpine Hollow. Se comprueban reserva por primer golpe, aviso de rechazo
al otro jugador, ausencia de desgaste o madera para el jugador bloqueado y
entrega exclusiva. Tras la regeneración natural del nodo se invierten los
papeles y se repiten las comprobaciones. No se adelanta el reloj del mundo.

La copia de CI se destruye al terminar. Escucha sólo en `127.0.0.1` con un
puerto temporal, no autentica cuentas y no incluye el pack de señales que
necesita el registro de Cobblemon. **No** sustituye el protocolo autenticado,
no representa un pase de Cobblemon y no altera la configuración del ZIP original.
No certifica capturas, Bond, efectos de habilidades o talentos, batallas,
recompensas, ni la pantalla de recetas vanilla. Para esa frontera, consulta
[el ensayo privado](../PRIVATE_PLAYER_RUNBOOK.md) y
[el control separado de Fabric/Reedglass](../REEDGLASS_HEADLESS.md).

Reproducir con Java 21, Node 22+, Python 3 y el ZIP de ensayo del mismo commit,
sólo para la instancia de prueba autorizada:

```bash
npm ci --prefix world-zero/qa/gameplay --ignore-scripts
bash world-zero/qa/gameplay/test.sh /ruta/ORIGINS-Private-Rehearsal.zip /tmp/origins-proof.json
```

Opcional: tercer argumento con copia local del JAR oficial fijado. No se
acepta una partida existente. El test escribe EULA sólo dentro de su carpeta
temporal y esa carpeta no se distribuye.

**Blackglass Hoist (Moltres)** comprueba el hito canónico L6, no el antiguo
laboratorio local ni la mina de profesión. El cliente Adventure de nivel
1 se coloca una vez en el camino oeste previo a ambas entradas. Baja a
Anchor Gallery, atraviesa el ramal oriental y vuelve al camino anterior
por una boca distinta, con un salto de un bloque en la galería. Se
confirman ambos contactos por separado, con sus bloques reales de
soporte, y se comprueban la cubierta de basalto, los dos pozos de luz y
una veta de calcita desde los ojos del jugador. No hay atribución de
nivel, XP, acceso, jefe ni victoria. El recorrido termina en el camino
exterior oriental, no vuelve al punto inicial.

```sh
bash world-zero/qa/gameplay/test_blackglass_hoist.sh REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture
```

**Whiteout Roost (Articuno)** recorre las tres salas canónicas: Glacier
Register, Lens Gallery y Crown Perch. Comienza con una sola colocación
en el dintel inferior del camino previo, camina hasta la entrada y
vuelve al mismo dintel por la galería sur techada y una boca separada.
Las comprobaciones de posición y visión distinguen el dintel, la bóveda
de Crown Perch y la cubierta de retorno. No prueba el sendero superior
del circo, una tormenta, la admisión ni al guardián. Usa el ensayo
enfocado para mantener separadas estas mediciones del cierre de la alfa.

```sh
bash world-zero/qa/gameplay/test_whiteout_roost.sh REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture
```

### Reviewed local and GitHub rehearsals

There are only two permitted exact archives for the approved cooperative
checks. The GitHub build includes the 42 authored Clinker Lee benchmark
and settling-weir blocks not present in the earlier local review. Compare
the originals with `audit_reviewed_clinker_delta.py LOCAL.zip HOSTED.zip`;
it checks all archive members and the exact authored delta. The loaded
canonical datapacks and native starting metadata are byte-identical.
An unknown archive is reported as untested. For the Blackglass and
Meltwater cases, the serializer additionally pins the matching overlay's
full SHA-256 for each base; copying the other variant or any unknown
replacement rejects before server startup. This is not a generic permission
to run changed saves, and the default test world does not install overlays.

**Persistencia con reinicio real.** El ensayo aislado de Stillwing parte
de una copia nueva. El bot elige Articuno y Hunter, recoge tres maderas,
paga el servicio, gana nivel 3 y activa la rama A de nivel 2 con
acciones normales. Se detiene Java sin desarmar de antemano y se
arranca un segundo proceso en la misma copia, sin tocar los datos.
Se confirma que las puertas vuelven apagadas, que el mismo jugador
aparece en Stillwing y que el menú sigue cerrado. Después de rearmar
sólo las puertas de entrada y talento desde consola, el menú muestra la
rama guardada y rechaza sustituirla. No prueba una partida existente,
autenticación Microsoft ni efectos de combate.

```sh
bash world-zero/qa/gameplay/test_profile_restart.sh REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture
```

**Folded Slate Road** focuses on the small native seam, not the whole
Archive–Stormlee hike. A real Java 1.21.1 Adventure protocol client
crossed all 31 consecutive dry road columns in both directions,
including the neutral/Zapdos boundary, using only ordinary walking.
The server confirmed both sides. One initial QA placement was recorded;
during the 30-block out-and-back legs there were no jumps, position
corrections, realm/class changes, or XP. Run only against an exactly
reviewed fresh rehearsal:

```sh
bash world-zero/qa/gameplay/test_folded_slate_border.sh REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture
```

The companion `test_archive_border_parity.sh` repeats the Folded Slate
check with the same sandbox and independently selected profiles in all
three realms. On exact hosted world `865e134a…`, the local spans were
4 blocks for Threshold–Stillwing, 30 for Folded Slate Road and 9 for
Redwater Join, in each direction. The player retained the same realm,
class, level and XP. The server confirmed each side with no jump
or position correction; setup placed each client once near its border.
Unlike the realm-scale geometric route proof, these spans measure actual
ordinary native movement, not the full journeys or realm sizing.

For a future full route rehearsal, the read-only `archive_hike_plan.py`
derives long routes from the actual Anvil blocks of an exact reviewed
archive. It keeps both sides of each authored border, excludes water and
non-full supports, and reserves extra overhead on both sides of a jump.
It weighs turns and rises, so its lengths are not the minimum grid
distances from the world generator. The exact hosted copy yields 1,539
Articuno transitions, 1,337 Zapdos and 1,616 Moltres, all reversible
geometrically. These are **route plans**, not long walks taken by clients.

```sh
python3 world-zero/qa/gameplay/archive_hike_plan.py REHEARSAL_ZIP NEW_PLAN_JSON
```

The first long client rehearsal covered the actual **first 394 blocks**
of Folded Slate Road, from Threshold Archive to the Zapdos boundary and
back. On the exact hosted archive, the same Adventure client crossed 395
grounded route cells each way, used six rises outward and seven on the
return, and reached 14 server-confirmed foot markers without a server
position correction. Its initial placement is recorded; realm, class,
level and XP stayed unchanged. There was no teleport during the hike.
This did **not** reach Stormlee Sanctuary. The single reviewed archive is
required; both walk launchers are opt-in and use a fresh loopback copy.

```sh
bash world-zero/qa/gameplay/test_archive_walk_to_border.sh REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture
```

GitHub detected a timing problem at the first Gantry movement after the
test's one setup teleport. The isolated version now records the setup
acknowledgements before timing walking. In the exact hosted retest, one
setup move generated two acknowledgements; both completed while still at
the start. During the actual test there were zero corrections, and all
six calcite columns were crossed grounded, in order, each way. The
server independently confirmed each endpoint. This is not a map edit.

```sh
bash world-zero/qa/gameplay/test_gantry_native.sh REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture
```

**Threshold Archive ↔ Stormlee Sanctuary: verified full trip.** The
hosted source `865e134a…` passed the 1,337-transition fixed dry route
outward and the same 1,337 transitions back. The Adventure client crossed
1,338 supported route cells in each direction, using 26 normal jumps
outward and 23 on return. The game server confirmed 45 route stances.
The single preparation teleport to the original Archive anchor preceded
the walk; there were no forced corrections after the start. No switch of
realm, home, class, level or XP, and no claimed encounter or plot clear.
The actual walk does not establish aesthetic quality or a gameplay test
for authenticated Cobblemon.

```sh
bash world-zero/qa/gameplay/test_archive_walk_to_realm_home.sh zapdos EXACT_HOSTED_REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture
```

The same launcher independently passed the exact **Stillwing Sanctuary**
route (1,539 transitions each way) and **Emberwell Sanctuary** route
(1,616 each way). All three actual clients returned to the same planted
starting anchor; no commands moved them after preparation. Across the
six legs, the exact receipts record 8,984 route transitions and 150
server-confirmed stances, with class/realm/XP unchanged. This travel
evidence doesn't determine visual polish, quest content or the
proportion of the whole reserve already authored.

To validate the three complete receipts together without opening a game:

```sh
python3 world-zero/qa/gameplay/full_hike_summary.py --articuno ARTICUNO.json --zapdos ZAPDOS.json --moltres MOLTRES.json
```

### Qualified mixed-grade workshop rehearsal

Run `./test_mixed_workshop.sh EXACT_865E_ZIP REPORT_JSON PINNED_SERVER_JAR --accept-eula-for-this-fixture`.
It does not replace any gameplay pack. Earn each rank and ingredient through normal
client actions; the existing fixture only arms reviewed packs and places profiles
at surveyed work faces. For each kingdom, a qualified Q2 order first rejects
Q1 + Q2, then spends Q2 + one Q3 rather than two Q3, leaves Q1 and spare Q3,
and advances only the intended profession and aggregate workshop rank.
The two profiles are isolated Vanilla clients, not Microsoft-authenticated players.

### First Frostpine harvest with a real round trip

Run the exact 865e hosted archive in the focused Vanilla rehearsal:

```sh
bash world-zero/qa/gameplay/test_frostpine_foraging_walk.sh \
  EXACT_HOSTED_REHEARSAL NEW_REPORT_JSON PINNED_MOJANG_1_21_1_JAR --accept-eula-for-this-fixture
```

The ordinary realm choice delivers the player to Stillwing Sanctuary. There is
no operator placement after that realm choice. The player claims and equips the
genuine issued axe, walks 169 edges to Upper Tree Bank, hits the real rooted node
three times, and walks the same 169 edges back with exactly one Frostpine Timber
and nine uses left. No XP, inventory or movement was supplied by the operator.
The fieldcraft CI lane checks both on-foot legs and real material/grade evidence;
missing cases or incomplete receipts fail it. This verifies a single stock
starter loop, not all professions or Cobblemon gameplay.

The **ORIGINS fast exact gameplay checks** GitHub workflow runs Hunter level
10, the Frostpine round trip, and the mixed workshops in parallel without
rebuilding the continental map. It fetches one immutable historical Actions
artifact and verifies its exact rehearsal digest before opening any client.
If that historical artifact expires or stops matching, this workflow fails
rather than substituting the latest artifact or passing skipped tests.
The complete World Zero CI still compiles and checks the current revision.
