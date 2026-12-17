# Prueba cooperativa local de nivel 3

Moraine Intake, Reedglass Sluice y Cinderline Quarry. Usa las geometrías
y el plano no canónico exactos del Lab; el compilador rechaza cualquier
hash distinto. Cada control tiene suelo seco, dos bloques de altura y
camino de regreso verificado sobre voxeles, no sobre una visualización.
Los controles activables junto a fixtures anteriores se inhiben si ya
existe el hitbox de la versión anterior; no armar ambas versiones en el
mismo flujo experimental.

`python -B world-zero/encounters/build_duo_lab.py world-zero LAB_ASSETS OUTPUT`
genera la versión **inactiva**. El flag `--enable-private-proof-hooks` sólo
se usa en un entorno ya autorizado, no en una instalación común. En
versión opt-in, cada recarga pone `#armed ogp_control` a 0. Este módulo no
otorga ese modo. Tampoco admite jugadores via trigger ni registra una
victoria Pokémon.

**Contrato del adaptador no integrado:** un servidor verificado comprueba
nivel, reino, grupo de exactamente dos y caso de Lab; asigna por jugador
`ogp_group` (entero positivo), `ogp_run` (nonce monotónico por jugador),
`ogp_role` (1/2), `ogp_site` (1 Articuno, 2 Zapdos, 3 Moltres) y
`ogp_expires` (tick de gametime, posterior al actual). Concede autoridad
antes de llamar `origins_duo:authority/admit`; el estado congela
grupo/rol/sitio y sólo acepta un ticket posterior. Revocar al salir o
invalidar roster con `origins_duo:authority/revoke`, que conserva el último
nonce. Si reinicias o restauras el mundo, vuelve a autenticar los tickets
contra la sesión nueva antes de armar. Nunca dar acceso a este trámite con
un clic del jugador o usando sólo su score de reino.

Los dos deben estar junto al mismo control y acreditar mismo grupo,
ticket, reino, rol opuesto y etapa. Inicia rol 1, prueba rol 2 y combina
rol 1; se rechaza un tercero, un rival, una credencial vencida o más de
un compañero elegible. El paso 3 es **lectura cooperativa completa**:
ninguna prueba posterior de guardián, XP, propiedad, puerta o teletransporte.
El adaptador puede leer la evidencia y mapear cada nonce a un run UUID
de SQLite; todavía no existe ese puente desplegado. Prueba con dos clientes
antes de habilitar o certificar multijugador.

`python -B world-zero/encounters/test_duo_lab.py world-zero LAB_ASSETS`
comprueba las nueve estaciones, regresos, manifest, roles/orden con
modelo de dos personas y la salida inactiva. El parser oficial analiza
comandos y avances, no ejecuta una partida ni simula clientes.
