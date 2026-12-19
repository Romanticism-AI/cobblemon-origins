# Admisión solo para recintos canónicos

Adaptador privado opcional. La exportación normal es **inerte**: load/tick
vacíos y todos los métodos retornan antes de hacer cambios. No se publica
un pack armado. El ámbito privado anterior sigue sin trigger de jugador. La función de operador es Vanilla
`origins_solo:operator/admit`, ejecutada como el jugador presente por un
operador autorizado (o su puente autenticado futuro), no como una entidad
sintética. No arrancamos servidores ni montamos el pack.

## Procedencia y autorización

La opción de hooks privados exige **tres archivos separados**: política
local del operador, HMAC-SHA256 hexadecimal de su JSON canónico y clave
confiable externa de al menos 32 bytes. La clave y el sello no se copian
al pack. Un HMAC no prueba por sí solo aprobación de R o identidad Minecraft:
el operador debe controlar el aprovisionamiento de la clave y decidir el
ámbito. Una flag en scoreboard, un click o un dato del jugador no sustituye
ese paso. El ámbito público no existe en este compilador.

La política lleva schema `origins/private-solo-admission-policy/1`,
scope `isolated_private_solo_only`, policy_id limitado, sites ordenados,
bindingSha256, nonce_low, nonce_high y lease_ticks. El binding se calcula
con `bind_rooms(load_reviewed_rooms(placements), sites)`: anclas, hashes
verificados de job/proof, códigos de nivel/reino y tres columnas de piso
y altura libre exactas por recinto. Sólo se pueden seleccionar los
recintos de ese manifiesto exacto. Firmar los bytes de `stable(policy)`
(UTF-8 natural/ASCII cuando corresponda, claves ordenadas, JSON compacto)
con la clave de la autoridad, no con claves del repositorio. No hay
política ni sello de aprobación reales incluidos.

`python -B .../build_solo_admission.py placements.json OUTPUT` produce lo
inerte. Para un laboratorio separado autorizado se añadirían las rutas
`--policy POLICY --seal SEAL --key-file KEY --operator-hooks`. Aun
con ellas, load reinicia el armado a cero; no se arma por arranque.
El operador inicializa su contador privado una sola vez y necesita
que el controlador canónico y el recinto seleccionado hayan sido
autorizados y efectivamente montados y revisados. `operator/arm`
comprueba los dos registros de asignación y las flags del controlador;
se requiere explícitamente, no se invoca desde load. El operador
puede desarmar. Nunca adjuntar como pack activo al mundo común.

## Emisión y recuperación

La entrada comprueba Overworld real, vivo, de pie en Adventure, protección
de llegada terminada, coordenada de pies a 0.8 bloques y tres huellas
físicas (suelo/aire/aire), realm score actual y nivel real `owzp_lv`
del servicio de progresión (mínimo del hito, máximo 10). El cliente no
provee ningún dato de reino, nivel, rol o ticket. La verificación se repite
en el método específico del recinto. Si ese sitio no estaba en el sello
o falta alguna prueba, no se asigna nada.

El operador debe reservar un rango de nonces global y exclusivo para
solo. El contador registra el último valor tanto en storage como en el
score persistente. Si cualquiera falta o discrepa, falla cerrado;
no se reinicia automáticamente. Cada asignación es ascendente y no
reutiliza una colisión (el número se consume y ese intento falla).
También rechaza desbordamiento de tick/lease, repetición de un nonce
visto por el jugador o entrada mientras conserva un intento activo.
Una restauración que revierta conjuntamente ambos almacenes no es
detectable aquí: mantener un registro externo de reservas y reconciliar
el rango/época antes de rearmar. No compartir el rango con duplas u
otro emisor. Agotado el rango, se bloquea el módulo, no se reinicia.

La emisión sólo fija rol 1 y tamaño 1; grupo técnico representa el ID
del intento solo, no afiliación ni miembro de ninguna party. El nivel
es una lectura del sistema actual copiada a la credencial, no se concede
nivel. Se llama a la guardia exacta `origins_starter:authority/admit`:
sin anclas verificadas activas, no se acepta. La muerte/abandono/expiración
y vuelta se rigen por la conciliación del controlador canónico. Una nueva
visita no se inscribe automáticamente: exige otra llamada y un nonce
nuevo después de que se retiró la credencial anterior. No acredita
guardianes, combate, huevo, facción, loot, XP o misión.

`python -B .../test_solo_admission.py placements.json` verifica modelo
offline, fraude de firma, niveles/reinos, vigencia y muerte/retorno,
agotamiento y colisión. Las pruebas de sintaxis Mojang no ejecutan una
partida, autentican un operador ni validan un cliente conectado.

La admisión en Anvil exige #armed owca_gate=1, además de las propias flags y
las tres columnas comprobadas. No escribe ni lee el antiguo #build owz_state
ni falsea una prueba de instalación.

## Solicitud personal opcional (laboratorio privado)

Firmar explícitamente el ámbito `isolated_private_solo_player_request`
en lugar de `isolated_private_solo_only`. No se acepta un sello previo
para el ámbito nuevo. Compilar con los mismos hooks privados y usar los
mismos pasos de revisión, bootstrap y armado del operador. Después, el
jugador con clase y reino canónicos que está físicamente en la entrada
puede usar **`/trigger osa_enter set 1`** sin OP. No se permite enviar
un sitio, jugador, nivel, party o nonce como argumento. La solicitud
se consume incluso si falla; carga o desarmado borran solicitudes
pendientes. Reutiliza el emisor verificado, el lease y el contador
existentes y armar sigue siendo una obligación separada del operador.
El mensaje de éxito es admisión al recorrido físico, nunca victoria.

The player-request variant now offers a one-time `[Request entry]` hint at
the exact reviewed entrance. It is visible only to an ordinary, grounded,
eligible player with the matching home realm, class slot, minimum level and
no active ticket. It describes a solo survey, never boss credit. The hint
does not issue, pay or reserve anything; clicking submits the existing
request, which rechecks the live conditions. The operator-only and unsealed
variants do not get the hint.

Archived Anvil and compiled witness checks passed at all nine entrances in
two exact archives. The private optional hint/issuer build was parsed by the
official Java 1.21.1 commands (226 functions, 1,832 lines, zero rejections).
That validates the compiler and geometry, not a connected player, victory,
or visual presentation.
