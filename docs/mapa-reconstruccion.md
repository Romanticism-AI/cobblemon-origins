# Revisión de paisaje · 0.13, iteración de autoría

El mapa debe leerse desde el suelo: una ruta llega a una formación que contiene un hábitat o una ruina con función. Se elimina la decoración circular repetida y la doble capa de vegetación. Se conserva la cuadrícula de 4096 y las coordenadas de la campaña, los alfas y los niveles 3, 6 y 10.

- Articuno: paisaje glaciar, coníferas, capilla procesional y contrafuertes.
- Zapdos: bosque húmedo y llanura, claros, basílica eléctrica con naves derruidas.
- Moltres: barrancas, dunas despejadas, patio solar con muros de contención y podio.
- Minas: boca apuntalada en el eje de la galería. Cuevas: masa rocosa con cámara, dos bocas amplias y dos grietas transitables.
- Edificios: cimientos, muros, cubierta parcial y escala humana.

## Verificación
Ejecutar python3 tools/test_landcraft.py, después tools/world.py y tools/sections.py según CI. Las pruebas existentes comprueban coordenadas, aproximaciones caminables, altares, alfas y resonadores; se añade comprobación de nueve accesos. La prueba geométrica no sustituye el recorrido humano.

## Referencias y límites
- WorldPainter: https://www.worldpainter.net/trac/wiki/Manual/Concepts
- Wynncraft: https://forums.wynncraft.com/threads/delving-into-the-details-of-the-map-rework.244232/
- Bethesda: https://www.gdcvault.com/play/1020171/Level-Design-in-a-Day

Esta revisión modifica el generador; no certifica la estética. Las 21 provincias ecológicas aún usan campos de distancia; simulación hidrológica, macrogeografía, todas las bóvedas y revisión visual en cliente quedan pendientes. No se modifican modelos de equipamiento.

La segunda iteración amplía las cámaras hasta cubrir los puntos de aparición, añade apoyos a las lámparas, sustituye crestas de ruido por ejes orográficos y define una huella de sendero continua con material regional. La cota vertical del guardado se mantiene; no se afirma que el relieve tenga todavía escala de montaña real.
