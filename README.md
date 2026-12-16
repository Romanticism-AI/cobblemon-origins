# Cobblemon ORIGINS · Tres Coronas · 0.13.0-alpha.1

Los tres reinos parten de la **Ruina de las Tres Alas** en 0 / 71 / 0. Eira, la única sabia, orienta a todos junto al altar. La comunidad recupera el asentamiento con materiales de los ocho oficios. Cada reino tiene su propia cadena de mazmorras, cotos y recursos.

El mundo ocupa 4.096 × 4.096 bloques pregenerados con un borde de 4.064. Incluye 124 lugares descubribles contando el asentamiento, 30 cotos de familias diferentes, 302 puntos de fauna, 531 nodos, nueve bóvedas menores y nueve Pokémon alfa. La entrega incluye un mundo limpio. Esta edición cambia el relieve, los accesos y las posiciones de los guardianes. Mezclar regiones antiguas con el nuevo datapack desajusta los encuentros. Para las pruebas de esta versión usa la copia incluida y conserva las partidas anteriores por separado.

El océano rodea el continente. Cada reino recibe 3.000.000 de columnas de tierra y siete subbiomas. Se descuentan el agua y las 16.241 columnas del asentamiento compartido antes de levantar las estructuras. En el atlas, pulsa **Subbiomas** y selecciona una de las 21 marcas para ver el relieve, los recursos y los lugares de ese entorno.

## Ruta de los tres altares

Abre **ORIGINS-Tres-Coronas.html**, selecciona un reino y pulsa **Ruta 1–10**. El atlas marca nueve paradas en orden. La tercera señala la boca de la mina y la cuarta está en el subsuelo. Las coordenadas siguientes indican la posición de los pies del jugador.

| Reino | Primer coto | Entrada de nivel 3 | Altar regional |
|---|---|---|---|
| Articuno | Senda de las Garras | −380 / 71 / −484 | 0 / 71 / −969 |
| Zapdos | Claro de los Micelios | −578 / 71 / 300 | −940 / 71 / 560 |
| Moltres | Barranco de las Huellas | 535 / 71 / 318 | 935 / 71 / 555 |

1. **Niveles 1–3.** Sal por el ala de tu reino. Practica con la herramienta inicial, acepta la caza con `/trigger origins set 131` y entra en la mina cuando tengas nivel 3. Busca las dos galerías laterales. Sal del círculo de partículas cuando ataque el alfa.
2. **Niveles 4–6.** Usa `/trigger origins set 187` para localizar el altar. Acércate a nueve bloques para consultar tu próximo destino. Puedes visitar el coto de caverna y fabricar suministros antes de ir al faro, al archivo o a la cripta. El segundo alfa lanza un anillo. Quédate en el centro o cruza el borde exterior.
3. **Niveles 7–10.** Completa 45 acciones de progreso en total. Llega al huevo y evita los dos ejes de la cruz. Vuelve al altar de tu reino y usa `/trigger origins set 187` para recibir 24 fichas una vez por personaje.

En cada recinto activa el resonador 1 y después el 2. El nivel, las victorias previas y ambas activaciones se comprueban por personaje. En el círculo usa `/trigger origins set 84`. Las salas son compartidas en el mundo. Puedes entrar solo o con un grupo del mismo reino.

Se aplicó la distribución territorial de las 90 familias de la Etapa I a las apariciones, la pesca y los contratos. Esta versión conserva las 227 especies y los drops anteriores. El pacto de Alpha I exige una de las 90 bases aprobadas; 76 cuentan con ruta de pacto en este incremento. Evoluciones y fauna siguen disponibles para estudio y botín, según hábitat.

## Instalación

Usa una instancia de prueba de Minecraft Java 1.21.1 con Java 21, Fabric Loader 0.20.1, Fabric API 0.116.19 y Cobblemon Fabric 1.8.4. **Cobblemon es el único mod de juego.** Fabric API es una dependencia técnica obligatoria en esta instalación. ORIGINS funciona con un mundo, un datapack y un paquete de recursos. El ZIP excluye mods, plugins y ejecutables.

1. Descomprime una vez el ZIP de entrega. Conserva los ZIP interiores cerrados. Usa una partida nueva y conserva por separado cualquier mundo anterior.
2. Inicia la instancia una vez para generar la configuración y ciérrala. En `config/cobblemon/main.json` deja `"enableSpawning": false` y `"playerDamagePokemon": true`. El primer ajuste limita las apariciones a los hábitats del mapa y afecta a los demás mundos de esa instancia. En multijugador se configura en el servidor.
3. **Servidor dedicado.** Copia la carpeta completa `Tres-Coronas` junto a `server.properties`. Configura `level-name=Tres-Coronas`, `gamemode=adventure`, `force-gamemode=true` y `pvp=false`. Activa `ORIGINS-Models.zip` en los paquetes de recursos de cada cliente o distribúyelo mediante la URL directa del servidor y el SHA-1 incluido. Arranca con el datapack ya instalado dentro del mundo.
4. **Partida local.** Copia esa misma carpeta en `saves` de la instancia y abre «ORIGINS · Tres Coronas». La carpeta incluye `resources.zip`. Si los objetos aparecen con su aspecto de Minecraft, activa la copia externa del paquete de recursos. La prueba de ejecución se hizo en servidor dedicado.
5. Abre el chat y escribe `/trigger origins`. Elige reino y clase una vez. Si la guía no aparece, comprueba que el archivo esté en `Tres-Coronas/datapacks/ORIGINS-Data.zip` y revisa `/datapack list enabled` desde consola. Reinicia por completo después de instalar los patrones de armadura.

## Primera expedición y catálogo

Abre la armería con `/trigger origins set 97`. Los tres reinos ofrecen cuatro diseños cada uno. Los encargos son independientes. Se desbloquean al estudiar un miembro local de la familia y puedes fabricar una pieza aunque tengas un vínculo distinto. Para conocer el coste de cada una abre su ficha. El botón «Fabricar» comprueba taller, diseño, nivel y materiales.

1. Si buscas Rompeolas, elige Articuno. Habla con Eira en 0 / 71 / −3 mediante `/trigger origins set 80`. Consulta la primera expedición con `/trigger origins set 117`. Equipa las herramientas iniciales y gana experiencia en los nodos del Sendero del Abeto.
2. Busca a Squirtle o Wartortle en la Bahía del Deshielo, cerca de 410 / 71 / −655. Acércate a cuatro bloques y pulsa Estudiar. El patrón de taller se conserva al estudiar otras familias. Para el rastreo sí cuenta la última familia estudiada.
3. Al nivel 6, con esa familia seleccionada, usa `/trigger origins set 95` a menos de 15 bloques del marcador original. Derrota a Blastoise con tu personaje para conseguir Placas del caparazón con un 65 % de probabilidad. El alfa de mazmorra tiene otra recompensa.
4. En el taller central de 0 / 71 / 21, abre `/trigger origins set 323`. Reúne un lote de Placas del caparazón, dos Placas III, un Cuero tratado II y un Listón II. Puedes intercambiar componentes con otros jugadores. Cada Placa III exige un Lingote III y un Ironwood. El oficio Armorer prepara placas de grado III con nueve prácticas y especialización. También hay encargos al nivel 6.
5. Confirma la fabricación. Equipa Rompeolas en la mano secundaria y agáchate para obtener Resistencia I. Puedes bloquear de forma normal. El escudo no altera el pacto.

En Alpha I puedes pactar con Squirtle, pero no con Wartortle o Blastoise. El escudo de Blastoise sigue siendo un diseño de taller asociado a su drop, no un vínculo. `/trigger origins set 73` informa que esta alfa no permite evolución.

## Aspecto del equipo

En `ORIGINS-Galeria.html` selecciona una de las doce piezas. Arrastra para inspeccionar el volumen y compara el material con el icono nativo y su ampliación. El arco permite revisar sus tres fases de tensión. Las botas, el coselete y el manto incluyen una vista plana del patrón de armadura.

- **Sprites**. El mundo usa `Tres-Coronas/resources.zip`, idéntico a `ORIGINS-Models.zip`. El atlas muestra los mismos 295 iconos base del inventario. El paquete añade tres estados del arco. Cada PNG mide 32 × 32 píxeles y usa índices de 4 bits, hasta 15 colores opacos y transparencia.
- **Volumen 3D**. Antes de abrir la partida local, sustituye `Tres-Coronas/resources.zip` por una copia de `ORIGINS-3D.zip` llamada `resources.zip`. En servidor, distribuye el paquete 3D completo con el valor de `SHA1-3D.txt`. Las doce piezas usan geometría en mano, suelo e inventario. Los materiales conservan sus sprites.
- **Capa opcional**. Solo si ya gestionas paquetes por capas, puedes colocar `ORIGINS-Volumen.zip` sobre Models para obtener el mismo resultado. El paquete 3D completo ya la incorpora.
- **Armadura equipada**. Minecraft 1.21.1 conserva su silueta base. Las tres prendas disponen de patrones de textura individuales. El volumen del objeto en mano no se proyecta sobre el cuerpo del jugador.

## Bancos de pesca

Busca los muelles en el filtro **Pesca** del atlas. Las fichas y `Tablas/Pesca.csv` reúnen los 90 remolinos. Abre la guía del juego con `/trigger origins set 185`.

| Burbujas | XP de pesca | Regeneración | Material al vencer |
|---|---:|---:|---|
| Verde I | 0 | 32 s | Alga de ribera |
| Azul II | 6 | 50 s | Nácar de remanso |
| Violeta III | 16 | 70 s | Seda de corriente |

Lanza la caña de oficio del grado adecuado desde la mano principal o usa una Poké Rod. Con la Poké Rod el grado depende de tu experiencia. Cuando la boya alcanza el centro, la línea se recoge y emerge el ejemplar. Cada aparición válida consume un uso del sedal, suma 1 XP de pesca y agota ese remolino. La reserva se decide por el primer flotador válido. Si el encuentro falla, conservas el uso. Repara por dos unidades de cobre en el taller.

El jugador que derrota al ejemplar con su personaje recibe su parte especial y de dos a cuatro unidades del material de corriente. Los ejemplares de remolino no admiten captura con Poké Ball. El 65% de los encuentros de hábitat y rastreo se mantiene. El agua libre con caña ordinaria solo entrega plantas comunes. El caldo utiliza alga de ribera y la planta del grado correspondiente.

## Desarrollo del personaje

Abre el árbol con `/trigger origins set 5` y la asignación de atributos con `/trigger origins set 190`. Los niveles 2 a 10 aportan un punto cada uno. Cada atributo admite tres puntos. Al nivel 7 puedes elegir una sola maestría en un atributo completo. Reasigna atributos y maestría en el taller por seis fichas. Las variantes de clase se reasignan aparte.

| Atributo | Por punto | Maestría |
|---|---|---|
| Potencia | +1 daño de técnica | Impacto aporta +2 con vínculo al 50% |
| Temple | +2 de salud máxima | Presencia aporta +2 de salud y 4 s de absorción al lanzar la especial |
| Agilidad | −0,5 s de espera en las cuatro habilidades de clase | Cadencia quita otro segundo |
| Espíritu | +1 de vínculo por avance y −1 s en la especial | Persistencia regenera al grupo durante 6 s al usar la especial |

Las especiales de etapa I, II y III tienen 16, 18 y 20 s de espera base. Afectan hasta 3, 4 o 6 enemigos en 4, 5 o 6 bloques. La rama Alba u Ocaso aporta un efecto al 25% y el segundo al 62%. El primer éxito con cada una de las 36 recetas de taller concede dos prácticas. Los siguientes dan una.

## Cómo orientarte

El taller central está en 0 / 71 / 21. Puedes volver después de la primera extracción para procesar materiales, consultar los pedidos y preparar comida. Los tres senderos iniciales están al norte, suroeste y sureste. Las fronteras son abiertas. Las calzadas sobreviven en fragmentos dentro de los reinos. Al cruzar una divisoria cambia la vegetación y el HUD indica el dominio.

Abre el diario personal con `/trigger origins set 180`. Alterna los avisos con `/trigger origins set 181`. Las bóvedas se abren por el sur. Baja la escalera, pisa las dos luces y vuelve a la losa dorada. Al resolver las nueve, el diario te reconoce como Archivista.

Entra a un coto y abre `/trigger origins set 131`. Derrota a tres miembros de la familia indicada dentro de la zona. Para las mazmorras activa primero los dos resonadores de cada recinto. Abre `/trigger origins set 84` en el círculo. El primer desafío de Articuno está al fondo de la Mina del Eco. Los dos resonadores están en el descenso.

## Guías incluidas

- **Mapas/** contiene una carta del continente, un mapa de acceso a las mazmorras y tres láminas regionales. Los números son referencias del índice, en orden independiente en cada lámina.
- **ORIGINS-Tres-Coronas.html** contiene el mapa interactivo. Pulsa **Explorar relieve 3D** en la ruina, en otro lugar o en un subbioma para girar la vista y cortar el terreno por altura. Busca una especie, pulsa una pieza y alterna entre el coste de la etapa y el total desde la base. Pulsa un componente para ver su profesión y llegar a sus recursos. Funciona sin conexión salvo los enlaces de referencia.
- **ORIGINS-Atlas.html** describe las clases, vínculos y habilidades. **ORIGINS-Galeria.html** muestra la armería 3D. **ORIGINS-Blockbench.zip** contiene los proyectos editables.
- **Tablas/** contiene siete CSV para revisar materiales, recetas, trabajos y posiciones. Para las partidas rigen esas tablas y el atlas de expedición. Los archivos TSV de diseño conservan nombres de familia históricos.
- Consulta [territorios y descubrimientos](docs/exploracion.md), [reglas de la partida](docs/server-alpha.md), [habilidades](docs/skill-trees.md), [modelos](docs/models.md) y [alcance de la alfa](docs/alpha-design.md).

## Generar desde el repositorio

Usa Python 3.12, Node.js 22 y JDK 21 desde la raíz. Los artefactos se generan en `build/`. El simulador Java conserva pruebas históricas con `src/test/fixtures/legacy_equipment.tsv`. Ese catálogo no se distribuye. El juego, el atlas y el editor toman las piezas exclusivamente de `content/equipment.tsv`. Las pruebas vigentes del catálogo están en `tools/check_data.py` y `tools/check_models.py`.

```sh
sh run-tests.sh
python3 -m pip install -r tools/requirements.txt
python3 tools/server.py
python3 tools/check_data.py
python3 tools/atlas.py
python3 tools/models.py
python3 tools/check_models.py
python3 tools/world.py
python3 tools/sections.py
python3 tools/guide.py
python3 tools/release.py
```


## Prueba de desarrollo: pacto y Quick Attack

- En una instancia de prueba, alcanza nivel 2, localiza a Pidgey, usa `/trigger origins set 2` para estudiarlo y `/trigger origins set 3` para confirmar un pacto elegible. Como en el sistema anterior, la afinidad puede denegar el pacto si no coincide la clase ni el elemento. Prueba en Hunter para utilizar esta condición.
- El jugador ejecuta Quick Attack con `/trigger origins set 45` (también ranura 5). Con 0,25 s de anticipación, desde terreno plano se desplaza hasta 4 bloques hacia la mirada y golpea una vez a cada hostil elegible en la trayectoria de 1,2 bloques de ancho. No concede invulnerabilidad. No usa a Pidgey para atacar. Una pared antes del primer paso no consume recarga; si hay recorrido válido el lanzamiento consume recarga, incluso sin blanco. La espera base es 8 s.
- En el mismo mundo, estudia una evolución: su ficha no ofrece pacto. Comprueba `/trigger origins set 73` y vuelve a leer el perfil: no debe cambiar el vínculo ni descontar materiales.
- Migración al cargar este datapack: un pacto antiguo con etapa no admitida se limpia al entrar; se conservan equipo, inventario, estudio, clase y nivel. Usa una copia de las partidas para probar migración. No se traslada la identidad de una criatura evolucionada a una inventada.

Pidgey, Rattata, Fletchling, Scyther y Taillow comparten este prototipo de vínculo; la asignación de cinco habilidades por especie y Guardian como sexta clase requieren integración adicional. Cuatro bases no existen en los encuentros previos (Igglybuff, Cleffa, Pichu y Happiny) y diez carecen de rutas heredadas: Magikarp, Shellder, Caterpie, Oddish, Ponyta, Vulpix, Paras, Poliwag, Onix y Diglett. No se sustituyen por evoluciones. Los kits anteriores y la regla de afinidad siguen vigentes donde existían. La prueba automatizada verifica el datapack generado y no sustituye la entrada con un cliente Minecraft.
