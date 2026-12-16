# Tres Coronas 0.14 — reconstrucción, no decoración

El mapa se genera desde seis sistemas orográficos y cinco corredores de valle antes de decidir su bioma. El clima depende de latitud, altura, exposición y proximidad a las cuencas. Las fronteras son la cresta del norte y el río de contacto meridional. Se conserva el área terrestre equilibrada y se amplía el volumen de bloques a Y 175. La altura de los santuarios finales sube a 115.

Articuno tiene una cordillera glaciar longitudinal, dos valles de deshielo y una ruta que se bifurca hacia el faro y hacia los pasos altos. Zapdos tiene un escarpe occidental, una cuenca de bosque húmedo y una ruta por el valle antes de ascender a la cresta. Moltres tiene un arco volcánico, una caldera con brecha y un corredor de caravanas con oasis y barrancas. Los senderos eligen una de cinco curvas según el coste de excavación de la topografía previa. El terreno no se deriva de la proximidad a los puntos de interés.

Referencias de método: https://www.worldpainter.net/trac/wiki/Manual/Concepts ; https://forums.wynncraft.com/threads/delving-into-the-details-of-the-map-rework.244232/ ; https://wynncraft.wiki.gg/wiki/Version_2.2.0

La compatibilidad de los puntos X/Z existentes se conserva deliberadamente en esta rama. El nivel de agua de la red principal sigue siendo el nivel del mar; los lagos de pesca son cuencas separadas. La hidrología es diseñada, no una simulación erosiva física. La rama de reconstrucción se mantiene separada de la compilación estable.

## Arquitectura de la segunda fase

Las nueve dungeons principales tienen geometrías separadas del paisaje y de sus marcadores de servidor. Nivel 3: cavernas glaciares, galería ferroviaria y excavación salina. Nivel 6: faro con ala del vigía, archivo con biblioteca y cripta con nave abovedada. Nivel 10: circo glaciar, observatorio de relés y anfiteatro de caldera. Las nueve bóvedas pequeñas tienen nueve plantas de circulación distintas que conectan dos sellos y los puntos de campo. La ruina central es una encrucijada de piedra con alas derruidas y un solo NPC; los talleres tienen envolventes adaptadas a cada clima. Se eliminan las antiguas capas de círculos, arcos genéricos y santuarios repetidos del flujo de generación.

La prueba geométrica comprueba el grafo regional, distancias entre hitos, espacio de arena, resonadores, conexión de sellos y corredor central. No añade combate nuevo, ni prueba dificultad con grupos. La inspección artística y la prueba integral del cliente siguen siendo condiciones de aceptación.

La primera ejecución de la geografía detectó que la cuota de suelo podía excluir un corredor obligatorio cuando el umbral costero superaba 148. La selección ahora prioriza explícitamente los corredores y funde su costa según el umbral de cada reino; las cuotas exactas siguen comprobándose. El archivo de vistas de secciones permite escoger una muestra interior del bioma real si su centro nominal ha cambiado.

La prueba integral encontró tres áreas aisladas en las alturas occidentales. El nuevo gradiente calcula dos envolventes de altura sobre las columnas transitables, preserva suelos fijos de los lugares y establece un máximo de un bloque entre vecinos. No sustituye la comprobación integral de bloques: la conectividad final sigue siendo obligatoria.

La revisión añade una hoja axonométrica de bloques reales de los tres altares y tres santuarios, además de una tabla con bioma y altura de cada lugar y la vista de relieve. Las imágenes de revisión pueden existir aunque una compilación falle; nunca equivalen a la aprobación de la partida.
