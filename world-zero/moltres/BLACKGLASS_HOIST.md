# Blackglass Hoist (Moltres ◆ Level 6)

Conecta con la aproximación exterior de **Cinderline Quarry** y rodea el
espaldón hacia **Kilnkeeper Shelter**, **Blackglass Wash** y la galería
**Blackglass Hoist**. Se conserva la excavación anterior; el primer ramal
nuevo empieza en el exterior después de z281. El nuevo volumen local es
140×480; entrada del hito (73,55,421), hacia el sur.

La costra negra sale sobre basalto de la antigua colada, donde el frente frío
cruza el lecho seco. No hay fuego, agua, lava ni magma en los recorridos
comprobados. En el interior se conserva una jaula de carga de madera y cadena,
una cámara baja de escoria, un descanso alto de toba y una veta inferior de
vidrio volcánico. Dos tomas de luz abren al cielo y no obligan a saltar. El
recurso es visible en sus bloques reales, no representa por sí solo mineral
recolectable.

**Prueba de contrapeso:** elige dos piezas de masa 1, 2 o 3 en los frentes de
muestreo y comprueba masa total 4 en la balanza. Funcionan escoria + vidrio o
dos muestras de toba; se pueden descartar regresando a la balanza. Cada
jugador tiene su propio resultado, sin puerta, consumibles ni recompensa.
La geometría permite salir en cualquier momento. No se promete cosecha,
maquinaria móvil, mobs ni XP que el pack no implemente.

`python -B world-zero/moltres/blackglass_hoist.py Blackglass.json` genera el
mundo local. `python -B world-zero/moltres/test_blackglass_hoist.py` valida
procedencia, ruta y retorno, visual a la abertura y la viga desde (76,55,414),
y visual desde el sendero al bloque obsidiana (95,53,386) usando bloques reales.
Medidas desde Emberwell: abrigo 369 pasos cardinales; cantera de vidrio 406;
entrada 426; balanza 436; escoria/toba/vidrio 458/454/460. No son tiempos ni
capturas del cliente.

El generador de datapack es opt-in, con load/tick vacíos por defecto y
posicionamiento sólo tras composición. No habilitar en compilaciones comunes.
