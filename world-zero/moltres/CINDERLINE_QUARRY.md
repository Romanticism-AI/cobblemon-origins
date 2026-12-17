# Cinderline Quarry (Moltres ◆ Level 3)

Distrito local 140×338. Se construye desde el generador publicado de
Ashford Descent y no altera el santuario ni ninguna fila del terreno hasta
z247. Entrada (57,53,288), mirando al sur. La última senda sube desde
Ashford Trail, cruza el hombro protegido y entra por un corte oblicuo en
la cantera antigua. El tajo presenta frente agrietado, vigas de extracción,
lucerna funcional al cielo y veta fría con costra mineral. No hay lava,
fuego, interruptor de puertas, ni retorno de teletransporte obligatorio.

Desde el escritorio, los tres puntos se pueden inspeccionar en cualquier
orden. Se vuelve por espacio practicable hasta el escritorio para
confirmar. Las señales no cambian el mundo global, no dan XP, ítems, títulos
ni repartos de facción. No hay Pokémon activos ni lore presentado como canon.

- Geometría: `python -B world-zero/moltres/cinderline_quarry.py output.json`.
- Prueba: `python -B world-zero/moltres/test_cinderline_quarry.py`.
- Datapack fixture inerte: `python -B world-zero/moltres/build_cinderline_pack.py folder --entry 57 53 288`.
- Sólo en una composición revisada, usar ancla mundial traducida y
  `--active-for-reviewed-lab`. No se inicia ni modifica ningún servidor.

Medición exacta de bloques desde Emberwell: 273 movimientos cardinales a
la entrada, 277 al escritorio, 296 a la fractura, 307 a la ventilación y
308 a la veta. Se verificó recorrido de vuelta, dos alturas libres en
cada control y ventilación abierta hasta el cielo. No mide tiempo ni
simula eventos de jugador conectado.
