# Ashen Crown (Moltres ◆ Level 10)

Continuación auténtica desde Blackglass. Territorio local 140×654;
el pasillo nuevo empieza por la ladera oriental, pasa por **Lapsed Terrace**
(refugio) y **Scoria Shelf**, y llega al mirador (76,68,566). Dos cornisas
procesionales abiertas bajan por los costados del cráter y se juntan donde
la huella de Calderhorn precede al huevo en **Crown Eyrie**. No hay
fuego, lava, magma ni agua en las rutas comprobadas. El cráter tiene un
borde occidental erosionado y pared oriental más gruesa; se conserva el
antiguo paso de Blackglass y su arquitectura.

En solitario se pueden leer los dos lados visualmente, llegar al huevo
y volver a pie. La confirmación cooperativa exige dos jugadores de Moltres
con registros opuestos. Cada persona elige su registro, lee al eco y acepta
junto al huevo dentro de 100 ticks de la otra. No hay un rol inmóvil ni se
manipulan puertas, conductores o pesos. Ningún tercero, jugador del mismo
lado o aprobación vencida registra por sí solo el rito. La confirmación
personal permanece en `oac_clear`; no se modifica facción ni bonus.

**Calderhorn**: Camerupt es candidato Alfa silvestre de F078 (Numel), no
vinculable en alfa. Inspiración elemental oficial, no historia canónica
del sitio: https://www.pokemon.com/us/news/turn-up-the-heat-with-the-highest-temperature-pokemon.
El eco no es una entidad Cobblemon ni derrota del Alfa real. El huevo es
una figura provisional y dormida: no se recoge ni se abre. No se concede
pago, captura, propiedad ni bono. Una derrota de un Alfa nativo y la
confirmación transaccional de propiedad deben validarse aparte antes de
activar cualquier bono de reino.

`python -B world-zero/moltres/ashen_crown.py Ashen-Crown.json`.
La prueba de geometría conserva filas z<408 y bloques del Hoist, comprueba
ida y vuelta a las cinco estaciones, cielo real sobre la ruta y vista
desde el eco hacia el huevo y el remate de piedra. Desde Emberwell,
mirador/registro oeste/este/eco/huevo: 570/583/592/620/634 pasos cardinales.
Las pruebas de estado incluyen puertas siempre abiertas, dos personas,
mismo lado rechazado, registro no reemplazable y solicitud vencida.

El addon es opt-in y dormido por defecto:
`python -B world-zero/moltres/build_ashen_crown_pack.py folder --lookout 76 68 566`.
Sólo indicar coordenadas mundiales tras componer el reino; no habilitar hasta
tener autoridad explícita sobre dicho entorno. El modelo no simula un
cliente conectado ni comprueba persistencia después de reiniciar un servidor.
