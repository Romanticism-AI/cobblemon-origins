# Quebrada Ciega · prueba vertical que parte de cero

Esta prueba de 144 × 128 bloques es una cuenca de autoría para revisar una secuencia jugable. **No es un reino, un continente, una escala final ni una mejora del mapa anterior.** Sus coordenadas, alturas, geología, objetos y recorrido se originan únicamente en `world-zero/`. Puede abrirse offline en el navegador sin instalar Minecraft.

## Recorrido

Desde el refugio, la guardia pide revisar el medidor de crecida al otro lado del cauce. La senda de ribera pasa por un juncal y favorece terreno más bajo y llano; la senda alta asciende doce bloques hasta el Diente Rojo y vuelve a bajar por una loma seca. Ambas llegan al puente de madera del norte. El medidor confirma que puede abrirse la pasarela de servicio. La entrada de la pequeña galería está en la roca del este, con apoyos donde se estrecha el corte. Activa el contrapeso, sigue las balizas río abajo y vuelve por la pasarela que ha bajado físicamente. No se teletransporta al jugador ni se requiere un recurso del camino opcional.

La ruta principal y alternativa son vías de viaje por la misma cuenca, no dos pasillos con idénticos propósitos. El refugio tiene dos salidas y el aspecto de un puesto reaprovechado; el Diente Rojo es una formación mineral, no una torre equivalente al refugio. El mapa opcional dibuja un plano con el punto del jugador, no flechas ni marcadores de destino en primera persona.

## Construcción y pruebas

```sh
python3 world-zero/test_world.py
python3 world-zero/world.py
CHROMIUM=chromium node world-zero/test_viewer.mjs world-zero/build/ORIGINS-Quebrada-Ciega.html world-zero/build
```

El generador usa solo la biblioteca estándar de Python y exporta una tabla de terreno por columna más superposiciones de bloques. La pasarela de servicio es un lote separado que no se superpone hasta activar el contrapeso. El visor aplica el mismo conjunto de bloques, con paso máximo de un bloque y colisión propia del prototipo. El esquema incluye spawn y sitios para un exportador externo del mundo.

Las pruebas de Python comprueban descenso de las aguas, altitud entre caminos, conectividad, permeabilidad del río, rendimiento real del retorno y rayos de jugador. La prueba Chromium abre un archivo local, usa teclado y ejecuta locomoción con colisión para verificar el flujo de las cuatro interacciones. Ninguna sustituye un pase artístico a nivel de jugador ni una prueba de Cobblemon con varios usuarios.

**Pendiente:** calidad artística final, vegetación de escala MMO, importación y prueba en un cliente Minecraft/Fabric, control de cruce personal vs. global, extracción y combate real. La ribera atrae a primera vista en el cruce, pero la senda alta aún necesita una abertura/silueta mejor desde esa posición; falta reforzar la lectura de roca y de función de la galería, el juncal y el exterior del refugio. El documento de dirección separa el criterio de aceptación del alcance de esta muestra. No convertir una geometría navegable en aprobación visual.

## Capas de vida y oficio (emplazamiento, no servidor)
El [manifiesto de contenido](content/Quebrada-Ciega.json) separa tres hábitats del terreno, dos cotos propuestos, tres parches de recolección y nueve puntos de interés. Los candidatos de coto son Poliwag en agua baja y Geodude en andesita seca, fuera de la ruta obligatoria. El ramal bajo ofrece futuros juncos; el alto pinos; la costilla oriental piedra, no una mina o veta inventada. Hay accesos secos ya comprobados antes de bajar la pasarela. Ninguna recogida abre la galería.

`world.py` copia el catálogo a `content` y proyecta sus referencias en `atlasPins` para el visor. Todas las coordenadas usan **x, z, y del bloque de apoyo**, no altura de los pies. Las etiquetas `planned_only` marcan los cotos/nodos no ejecutables, `built_geometry` el lugar construido y `browser_prototype` una interacción que existe en el prototipo web. La asignación a un reino, las apariciones Cobblemon, los nodos funcionales compartidos y sus cantidades, tiempos y botín siguen pendientes. Los pines no crean entidades.

Verificación: `python3 world-zero/test_authored_content.py`. Recomprueba sustrato y altura de cada punto, accesos secos, exclusión de los ejes de tránsito, diferencia entre ida y regreso y concordancia entre la fuente y sus pines. No sustituye pruebas en cliente.
