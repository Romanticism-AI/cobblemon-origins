# Cobblemon ORIGINS · Tres Coronas · 0.10.0-alpha.1

Los tres reinos parten de la **Ruina de las Tres Alas** en 0 / 71 / 0. Eira, la única sabia, orienta a todos junto al altar. La comunidad recupera el asentamiento con materiales de los ocho oficios. Cada reino tiene su propia cadena de mazmorras, cotos y recursos.

El mundo ocupa 4.096 × 4.096 bloques pregenerados con un borde de 4.064. Incluye 115 lugares descubribles contando el asentamiento, 24 cotos de familias diferentes, 283 puntos de fauna, 495 nodos, nueve bóvedas menores y nueve Pokémon alfa. La entrega incluye un mundo limpio. Se conserva el relieve de la 0.9. Para las pruebas de esta versión usa la copia incluida y conserva las partidas anteriores por separado.

El océano rodea el continente. Cada reino recibe 3.000.000 de columnas de tierra y siete subbiomas. Se descuentan el agua y las 16.241 columnas del asentamiento compartido antes de levantar las estructuras. En el atlas, pulsa **Subbiomas** y selecciona una de las 21 marcas para ver el relieve, los recursos y los lugares de ese entorno.

## Instalación

Usa una instancia de prueba de Minecraft Java 1.21.1 con Java 21, Fabric Loader 0.20.1, Fabric API 0.116.19 y Cobblemon Fabric 1.8.4. **Cobblemon es el único mod de juego.** Fabric API es una dependencia técnica obligatoria en esta instalación. ORIGINS funciona con un mundo, un datapack y un paquete de recursos. El ZIP excluye mods, plugins y ejecutables.

1. Descomprime una vez el ZIP de entrega. Conserva los ZIP interiores cerrados. Usa una partida nueva y conserva por separado cualquier mundo anterior.
2. Inicia la instancia una vez para generar la configuración y ciérrala. En `config/cobblemon/main.json` deja `"enableSpawning": false` y `"playerDamagePokemon": true`. El primer ajuste limita las apariciones a los hábitats del mapa y afecta a los demás mundos de esa instancia. En multijugador se configura en el servidor.
3. **Servidor dedicado.** Copia la carpeta completa `Tres-Coronas` junto a `server.properties`. Configura `level-name=Tres-Coronas`, `gamemode=adventure`, `force-gamemode=true` y `pvp=false`. Activa `ORIGINS-Models.zip` en los paquetes de recursos de cada cliente o distribúyelo mediante la URL directa del servidor y el SHA-1 incluido. Arranca con el datapack ya instalado dentro del mundo.
4. **Partida local.** Copia esa misma carpeta en `saves` de la instancia y abre «ORIGINS · Tres Coronas». La carpeta incluye `resources.zip`. Si los objetos aparecen con su aspecto de Minecraft, activa la copia externa del paquete de recursos. La prueba de ejecución se hizo en servidor dedicado.
5. Abre el chat y escribe `/trigger origins`. Elige reino y clase una vez. Si la guía no aparece, comprueba que el archivo esté en `Tres-Coronas/datapacks/ORIGINS-Data.zip` y revisa `/datapack list enabled` desde consola. Reinicia por completo después de instalar los patrones de armadura.

## Primera expedición

Para seguir este ejemplo elige Articuno y Warrior. Habla con Eira en 0 / 71 / −3 con `/trigger origins set 80`. Consulta «Ruta inicial» con `/trigger origins set 117`. Las coordenadas se indican en orden X, Y, Z.

1. En el Sendero del Abeto, cerca de 0, 71, −104, extrae al menos **3 Copper y 4 Oak**. Usa el pico o el hacha de ORIGINS y da tres golpes espaciados en cada nodo. Tu primera extracción te lleva al nivel 2.
2. Busca la familia de Squirtle en la Bahía del Deshielo, junto a 410, 71, −655. Acércate a cuatro bloques o menos y usa «Estudiar». El estudio desbloquea la familia en el taller. El pacto es opcional. Si aparece Wartortle podrás estudiar la línea, pero su material es distinto.
3. Derrota a un Squirtle salvaje marcado por el mapa con tu personaje hasta obtener **Squirtle Hull**. Las tijeras de Skinning en la mano secundaria añaden una Escama flexible. El drop especial es independiente de las tijeras. Un ejemplar vinculado queda fuera de la tabla.
4. Ve al Refugio del Abeto, cerca de 35, 71, −835. En «Taller → I» crea un Lingote I con 3 Copper, una Placa I con el lingote y 1 Oak, y un Listón I con 3 Oak.
5. En «Equipo → Escudo» combina la placa, el listón y Squirtle Hull para obtener **Turtle Shield**. Si quieres un anillo, guarda otro Hull, prepara un Lingote I y un Engaste I con 2 Copper y 1 Alga de Magikarp. Equípalo en la séptima u octava posición de la barra.

## Aspecto del equipo

La galería funciona sin conexión. Busca una especie, gira el objeto y cambia entre los miembros de su familia. **Vestida** muestra el frente y la espalda del patrón equipado sobre un maniquí plano. Los botones de la fila de inventario permiten cambiar de modelo. La joyería y el drop se muestran como iconos.

- **Sprites**. El mundo trae este acabado de serie en `Tres-Coronas/resources.zip`. El archivo `ORIGINS-Models.zip` contiene la misma versión. El atlas emplea los mismos 1.671 iconos de 64 × 64 píxeles.
- **Volumen 3D**. Para una partida local, antes de abrirla, reemplaza `resources.zip` en la copia nueva del mundo por una copia de `ORIGINS-3D.zip` con el nombre `resources.zip`. En un servidor, distribuye el paquete 3D completo con el valor de `SHA1-3D.txt`. Las 707 piezas de la armería usan geometría en mano, suelo e inventario. Los materiales y la joyería conservan sus sprites.
- **Capa opcional**. Solo si ya gestionas paquetes por capas, puedes colocar `ORIGINS-Volumen.zip` sobre Models para obtener el mismo resultado. El paquete 3D completo ya la incorpora.
- **Al equipar una armadura**, Minecraft 1.21.1 conserva la silueta de su armadura base y aplica una textura de adorno individual. Las alas, placas y hombreras del objeto en mano no se proyectan en el cuerpo del jugador.

## Bancos de pesca

Busca los muelles en el filtro Pesca del atlas y lleva la caña del oficio. La pesca por golpes de los bancos conserva la reserva, el desgaste, la precisión y la regeneración. La caña lanzada al agua libre recoge plantas corrientes. El taller usa los recursos de los bancos. Los tres grados de caldo emplean alga de Magikarp y la planta del grado correspondiente.

## Cómo orientarte

El taller central está en 0 / 71 / 21. Puedes volver después de la primera extracción para procesar materiales, consultar los pedidos y preparar comida. Los tres senderos iniciales están al norte, suroeste y sureste. Las fronteras son abiertas. Las calzadas sobreviven en fragmentos dentro de los reinos. Al cruzar una divisoria cambia la vegetación y el HUD indica el dominio.

Abre el diario personal con `/trigger origins set 180`. Alterna los avisos con `/trigger origins set 181`. Las bóvedas se abren por el sur. Baja la escalera, pisa las dos luces y vuelve a la losa dorada. Al resolver las nueve, el diario te reconoce como Archivista.

Entra a un coto y abre `/trigger origins set 131`. Derrota a tres miembros de la familia indicada dentro de la zona. Para las mazmorras activa primero los dos resonadores de cada recinto. Abre `/trigger origins set 84` en el círculo. El primer desafío de Articuno está al fondo de la Mina del Eco. Los dos resonadores están en el descenso.

## Guías incluidas

- **Mapas/** contiene una carta del continente y tres láminas regionales. Los números son referencias del índice, en orden independiente en cada lámina.
- **ORIGINS-Tres-Coronas.html** contiene el mapa interactivo. Pulsa **Explorar relieve 3D** en la ruina, en otro lugar o en un subbioma para girar la vista y cortar el terreno por altura. Busca una especie, pulsa una pieza y alterna entre el coste de la etapa y el total desde la base. Pulsa un componente para ver su profesión y llegar a sus recursos. Funciona sin conexión salvo los enlaces de referencia.
- **ORIGINS-Atlas.html** describe las clases, vínculos y habilidades. **ORIGINS-Galeria.html** muestra la armería 3D. **ORIGINS-Blockbench.zip** contiene los proyectos editables.
- **Tablas/** contiene seis CSV para revisar materiales, recetas, trabajos y posiciones. Para las partidas rigen esas tablas y el atlas de expedición. Los archivos TSV de diseño conservan nombres de familia históricos.
- Consulta [territorios y descubrimientos](docs/exploracion.md), [reglas de la partida](docs/server-alpha.md), [habilidades](docs/skill-trees.md), [modelos](docs/models.md) y [alcance de la alfa](docs/alpha-design.md).

## Generar desde el repositorio

Usa Python 3.12, Node.js 22 y JDK 21 desde la raíz del repositorio. Los artefactos se generan en `build/`. Las clases Java de `src/main` se usan como simulador de diseño y referencia para compilar datos. No se instalan en Minecraft.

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
