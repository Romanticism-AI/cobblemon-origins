# Iceglass Relay (Articuno ◆ Level 6)

En el interior de una galería de reparto de aguas, cuatro válvulas equilibran
tres circuitos. El primero abre una sola rueda; los restantes recuerdan la
distribución entre dos ramales. La consola da pistas en español, sin
cronómetro, daño ambiental ni puertas compartidas. Es un hito mecánico, no
una repetición de los pulsos de Moraine Intake.

- Entrada de Terrain: (214,79,553), mirando al sur desde el exterior. El
  módulo talla sólo profundidades 1–39 y capas hasta Y85.
- Exportar el addon después de componer el terreno, no antes:
  `python -B world-zero/articuno/build_iceglass_pack.py /path/datapacks/iceglass 214 79 553`
- Requiere Overworld y guardias normales de ORIGINS: #build=2, owz_realm=1.
- Cada jugador conserva patrón, circuito, pago y posición de válvulas en
  scoreboards propios. Se puede salir caminando siempre. Retorno rápido al
  umbral tras completar los tres circuitos. El pago de 45 XP es provisional.
- Los controles son proxies de cobre nativo. No se cambia el roster ni se
  añade un jefe Pokémon para fingir un combate que no existe.

Prueba exacta de bloques desde un umbral simulado, ida y vuelta a los seis
controles, aislamiento de dos estados, reconstrucción de estado y generación
del addon: `python -B world-zero/articuno/test_iceglass_dungeon.py`.
La prueba de modelo no simula red, persistencia de un servidor real ni eventos
de advancement. Validar ambos jugadores en cliente antes de activarlo.
