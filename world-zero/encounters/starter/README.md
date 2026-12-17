# Starter chamber authority (private, dormant)

El datapack implementa un flujo de Minecraft, sin abrir puertas ni
invocar guardianes: entrar, preparar, probar y combinar. Los clientes
envían sólo intenciones: `/trigger ocs_request set 1` inicia,
`set 2` confirma el siguiente punto, `set 3` abandona y
`set 4` consulta. El servidor decide usando posición actual y el
estado emitido por una autoridad, no argumentos del cliente. El paso 4
indica **listo para un eventual enlace nativo**; no concede victoria,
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

## Frontera de autoridad

Una futura integración del servidor debe autenticar roster, nivel y
reino, fijar una modalidad y emitir `ocs_nonce` (entero; monotónico,
mundial, nunca reutilizado), `ocs_group`, `ocs_site` (1 Moraine, 2
Reedglass, 3 Cinderline), `ocs_role`, `ocs_size` (1 o 2),
`ocs_level` (nivel real) y `ocs_exp` en la misma época de gametime.
El adaptador debe autenticar el UUID real del jugador y su rol, conservar
su mapa nonce→UUID de proceso y revocar activamente cuando cambia el
roster. Después llama `origins_starter:authority/admit` como jugador.
El datapack compara y congela el sobre de entrada. Nunca construir el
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
guardian/return en coordenadas de pies. Moraine usa dos trabajos (job y jobSha256, ambos arreglos en el orden
publicado). Los materiales de apoyo de cada control se prueban también
en el comando del servidor; un bloque cambiado no acredita el control.
El documento de prueba debe
contener esas mismas posiciones en `anchors`; por defecto start se
corresponde con entry, y las etiquetas distintas de Moraine quedan fijadas en el código
junto con los mismos hashes revisados. Un subconjunto de recintos aprobado puede compilarse sin
rellenar los demás. Si sólo se quiere inspeccionar la sintaxis general,
omitir manifest genera un fixture sin hooks. Los tests de juego son
modelo offline; el parser Mojang valida sintaxis, no clientes.

