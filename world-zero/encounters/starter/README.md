# Physical room authority L3/L6/L10 (private, dormant)

El datapack implementa un flujo de Minecraft, sin abrir puertas ni
invocar guardianes: entrar, preparar, probar y combinar. Los clientes
envían sólo intenciones: `/trigger ocs_request set 1` inicia,
`set 2` confirma el siguiente punto, `set 3` abandona y
`set 4` consulta. El servidor decide usando posición actual y el
estado emitido por una autoridad, no argumentos del cliente. El paso 4
registra **sólo preparación física**. Las acciones de chat indican qué rol
confirma el próximo control; tras registrar el regreso ofrecen consultar
el diario o liberar el asiento propio. Los botones envían exactamente los
mismos triggers que escribirlos a mano: no adelantan etapas, no aceptan
coordenadas externas y no mueven a nadie. Una integración nativa independiente
puede usarla como requisito, nunca como resultado. No concede victoria,
ítems, XP, logro, facción, botín ni teletransporte.

Las ramas de lectura/interior tienen camino permanente de ida y vuelta.
La modalidad solo y la dupla se fijan en el alta, no se degradan si falta
un compañero. En dupla se exigen mismo reino, grupo, ticket, roles
opuestos y mismo estado en posiciones comprobadas. Se alterna quién
confirma el control; una entrada duplicada no avanza dos pasos. Salir,
morir, expirar o cambiar de reino cierra el nonce en un marcador durable
`#r<nonce> ocs_live` y libera el circuito. El compañero offline observa
el cierre al reconectar antes de volver a actuar; los scoreboards no
remueven ningún bloque ni cambian la geometría. Un nuevo intento
autorizado usa un nonce más alto, no reactiva el anterior. No se pueden
descubrir o invocar credenciales ajenas desde un trigger.

Cada alta y cada control exige un jugador vivo, en modo aventura y con
los pies en el suelo, igual que la salida verificada. En dupla se exige
presencia física de forma independiente para los dos roles: tener al otro
miembro flotando o en creativo dentro del radio no avanza el recorrido.
Saltar o perder el modo requerido no gasta el ticket, y se puede corregir
la posición o abandonar sin necesidad de validar otro control. Si la
vida llega a cero antes de actualizarse el marcador de muertes, la
lectura no consume ni avanza ningún paso. La reconciliación cierra el
ticket ya admitido, también durante esa ventana, sin tocar la salida
ni impedir que un grupo vuelva a intentarlo con un ticket nuevo.
La cancelación sigue disponible con cualquier estado de vida.


## Frontera de autoridad

Una futura integración del servidor debe autenticar roster, nivel y
reino, fijar una modalidad y emitir `ocs_nonce` (entero; monotónico,
mundial, nunca reutilizado), `ocs_group`, `ocs_site` (1 Moraine, 2
Reedglass, 3 Cinderline, 4 Iceglass, 5 Fulgar, 6 Blackglass, 7 Whiteout, 8 Thunderhead,
9 Ashen Crown), `ocs_role`, `ocs_size` (1 o 2),
`ocs_level` (nivel real) y `ocs_exp` en la misma época de gametime.
El adaptador debe autenticar el UUID real del jugador y su rol, conservar
su mapa nonce→UUID de proceso y revocar activamente cuando cambia el
roster. Después llama `origins_starter:authority/admit` como jugador.
El datapack compara y congela el sobre de entrada. El código de sitio y el de
reino son dimensiones distintas: el progreso no se deduce de una etiqueta.
Los códigos de reino son 1/2/3 y se inmovilizan en `ocs_bw`; `ocs_min` fija el
piso verificado 3, 6 o 10, y se vuelve a consultar en cada control y reconciliación. Nunca construir el
roster desde puntajes del cliente. No hay puente de identidades,
persistencia UUID ni permiso de producción en este paquete.

El compilador sólo permite hooks privados para los recintos incluidos
en un manifest con job/proof de terreno, SHA-256 exacto, prueba con
anclas autoradas, camino seco y retorno. Un fixture con coordenadas
ficticias **nunca** emite hooks privados. Además load reinicia
`#armed`, `#geometry` y las flags de cada recinto a 0. El operador
autorizado debe revisar esa composición y conciliar el reloj y los
tickets tras recarga o restauración. Los roles/scoreboards no son
prueba nativa Cobblemon. La fase 4 debe permanecer no elegible para
premios sin evidencia auténtica de batalla. No se inicia ningún servidor.

## Verificar

```sh
python -B world-zero/encounters/starter/build_starter.py /tmp/dormant --manifest reviewed-rooms.json
python -B world-zero/encounters/starter/test_starter.py reviewed-rooms.json
```

Formato del manifest: `schema=origins/canonical-starter-room-contract/1`;
`rooms` indexa recintos por ID y cada entrada tiene `job`, `proof`,
`jobSha256`, `proofSha256`, `reviewedGeometry:true`,
`publicActivation:false`, y `anchors` con start/prepare/test/combine/
guardian/return en coordenadas de pies. Iceglass y Whiteout no declaran
guardian porque no hay uno proyectado en esos recintos. Moraine usa dos trabajos (job y jobSha256, ambos arreglos en el orden
publicado). Los materiales de apoyo de cada control se prueban también
en el comando del servidor; un bloque cambiado no acredita el control.
El documento de prueba debe
contener esas mismas posiciones en `anchors`; por defecto start se
corresponde con entry, y las etiquetas distintas de Moraine quedan fijadas en el código
junto con los mismos hashes revisados. Un subconjunto de recintos aprobado puede compilarse sin
rellenar los demás. Si sólo se quiere inspeccionar la sintaxis general,
omitir manifest genera un fixture sin hooks. El manifest `placements-level6.json` exige los tres pares exactos de fuentes
comprobados. El manifest `placements-level10.json` fija los tres finales.
No combinar por superposición de ZIP: este namespace compila la unión de las
entradas de los tres manifests sin repetir IDs ni inventar salas.

Los tests de juego son
modelo offline; el parser Mojang valida sintaxis, no clientes.



## Hitos intermedios

| Recinto | Sitio / reino | Nivel | Ancla de entrada | Finalidad |
|---|---:|---:|---|---|
| Iceglass Relay | 4 / 1 | 6 | (-1450,123,-1914) | Tránsito físico por Prism Landing, la reunión de Split Lens Gallery y High Relay. Sin tocar la actividad de lentes ni crear un guardián. |
| Fulgar Runworks | 5 / 2 | 6 | (2374,113,227) | Tránsito hacia Load Bay, Conductor Court y la boca de la cámara final. No hay corriente activa. |
| Blackglass Hoist | 6 / 3 | 6 | (-1204,102,2075) | Tránsito de la jaula y banco seco hacia el frente. No mueve el hoist ni pretende resolver la balanza. |

La cooperación se limita al recorrido y la lectura del espacio. No altera
otros datapacks ni sus objetivos; en particular Iceglass conserva las
lentes separadas. Fulgar y Blackglass tienen anclas candidatas de guardián
de la autoría, sin entidad instalada ni conectada. Cualquier combate/loot,
ya sea real o de ensayo, debe venir de una integración distinta; la etapa
4 no es un ticket de victoria, por diseño.


## Reconocimiento de finales de reino

| Recinto | Sitio / reino | Nivel | Entrada | Evidencia física |
|---|---:|---:|---|---|
| Whiteout Roost | 7 / 1 | 10 | (-662,156,-2324) | Prototipo de Crown Perch tras Glacier Register y Lens Gallery, con retorno en (-675,156,-2326). Los dos trabajos de roca se verifican juntos. Ausente cualquier guardián. |
| Thunderhead Array | 8 / 2 | 10 | (1952,137,-918) | Carta, veleta y sillares abiertos. Retorno desde el refugio de la cresta (1918,138,-905). La ubicación candidata al guardián es geométrica, no una entidad. |
| Ashen Crown | 9 / 3 | 10 | (107,161,2144) | Crown Survey, Feather Vault y observatorio. Retorno independiente (105,165,2160). El pedestal y el candidato no se activan. |

Las tres pruebas L10 verifican ida y vuelta desde cada control interior al
retorno **sin atravesar la columna de entrada**. Eso no simula combate
ni certifica cierres fuera de la columna descrita. El nivel requerido es
10 y lo suministra la autoridad del servidor; se vuelve a comprobar al
acreditar cada control. Se permite reconocimiento solo o en dupla del
mismo perfil, pero **ninguno** acredita un rito de huevo, derrota Alfa,
propiedad de facción ni recompensa. Crosswind, las lentes y los ritos
anteriores no reciben ni consultan los objetivos de estos recorridos.

**Canonical gate.** The dispatcher and geometry verification require the armed
origins_canonical_arrival objective #armed owca_gate=1, in addition to the
independently armed/verified room controller and site flag. The baked Anvil
save does not initialize old Lab #build owz_state. Do not mint it or substitute
the Lab controller.

After all four room steps, reach the same dungeon's physical return socket
and use `/trigger ocs_request set 5`. The proof is the player's own nonce in
`ocs_exit`; compare it with their current `ocs_nonce` while the attempt is active.
This records the exit once per player and permitted run without closing a shared
ticket. It is not a dungeon completion, a reward, or a boss victory. Request 3
remains the manual abort; no physical exit is required to abandon a run.

### Registro personal de recorridos

Con el controlador privado ya autorizado, los jugadores con clase canónica
pueden usar `/trigger ocs_journal set 1` para consultar sólo su propio reino.
El registro sigue disponible al cerrar o perder el intento. La comprobación
de salida (`ocs_request set 5`) conserva la evidencia por nonce y escribe
una marca personal `ocj_<site-id>=1` sólo al llegar vivo al retorno exacto
tras las cuatro etapas. Cada integrante confirma su propia salida; nadie
recibe la marca por proximidad o por la salida de otra persona. Repetir la
salida no acumula créditos. La ausencia de marca no cierra ninguna ruta.

Esto no es victoria, derrota Alfa, condición de desbloqueo, XP o recompensa.
No se infieren marcas de registros antiguos sin identificador de recinto.

### Cerrar un regreso de pareja

Después de la combinación, cada integrante vuelve a la salida física y
registra su propia posición con `/trigger ocs_request set 5`. A partir de
ese momento `/trigger ocs_request set 3` libera su turno, sin quitarle al
otro integrante su tiempo para volver y confirmar. Cerrar antes de
registrar la propia posición en etapa 4 muestra la instrucción en vez de
anular la pareja. Cuando salen los dos roles del mismo ticket, éste se
cierra. Antes de la etapa 4, cancelar sigue cerrando el intento compartido;
expirar, morir o perder la autoridad siguen invalidándolo como antes.
Nada de esto acredita jefes, paga recompensas o cambia el retorno físico.

### Current paired station envelope

In the current standard and optional room compilers, each of the two
registered players must stand within 2.7 blocks of the same signed station
center. The witness continues to be selected within 3.3 blocks of the acting
player, in the correct realm, role, phase, group, and nonce. Before this
guard a valid partner could be almost 6 blocks from the station, such as in
an adjacent passage, yet still advance without visiting the control.

Only the 36 generated pair-control entrypoints (four stages × nine rooms)
change in either current variant. Solo checks, independent return, late
Blackglass calibration, reward and combat boundaries, geometry and the
historical archived output do not change. This is a shared proximity
witness, not ray-cast line-of-sight; it does not claim to detect every wall
between two correctly positioned witnesses.

The exact manifest regression is
`python -B world-zero/encounters/starter/test_pair_station.py PATH/Starter-Placement-Manifest.json`.
It reads emitted commands, reproduces the remote witness against the old
output and checks both current variants with boundary and valid-seat cases.
It does not boot a server or progress an authenticated player.

The current paired checkpoint measures the enrolled teammate within 3.3
blocks of the acting player, and independently requires both players within
2.7 blocks of the signed station (grounded Adventure Mode). Two players on
opposite edges of a station must regroup before signing. The historical
Nine Dungeon review reproducer explicitly selects the old station-centered
query to reproduce its issued artifact, not for current runtime assembly.

With a reviewed room challenge selected, a valid active seat at that
checkpoint is told what local puzzle step remains if the provider is armed.
If a required provider is inactive, the message instead identifies
unavailable controls and reminds the player that the physical exit is open.
The existing progression checks still run first. These messages do not
change player scores, provider state, terrain, guardian or reward logic.

### Live earned-level floor

The issued `ocs_level` is an admission snapshot, not a permanent level grant.
Current admission also requires the canonical `owzp_lv` counter from the
expedition progression to be within the room's actual level floor and Alpha
cap 10. Every active checkpoint, independent paired witness and physical
return compares the live counter against the ticket's frozen `ocs_min`. If
it is missing, outside 1–10 or below the room floor, reconciliation closes
the attempt without changing prior journal entries, blocking exits, or
awarding XP. A legitimate level increase within the cap remains valid.

The independent historical Nine Dungeon OFF archive explicitly requests
`--archive-earned-level` to reproduce its older ticket-only commands. The
presentation archive stays byte-exact as well. Neither legacy mode is the
current compiler default. Regression `test_earned_level.py` reads the emitted
commands for all nine admissions, 36 active checkpoint and 36 independent
peer routes, nine physical returns and reconciliation; it preserves the
pre-change fixture member fingerprints. The test is offline, not native
client or reward evidence.
