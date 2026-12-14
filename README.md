# Cobblemon ORIGINS · Tres Coronas · 0.6.0-alpha.1

Explora tres reinos desde sus ruinas, reúne recursos compartidos, estudia una familia local y fabrica equipo con los materiales de cada especie. El mundo prediseñado incluye las rutas, los hábitats y los talleres. La partida comienza en el mercado central. Al elegir tu corte apareces en su atrio.

## Instalación

Usa una instancia de prueba de Minecraft Java 1.21.1 con Java 21, Fabric Loader 0.20.1, Fabric API 0.116.19 y Cobblemon Fabric 1.8.4. **Cobblemon es el único mod de juego.** Fabric API es una dependencia técnica obligatoria en esta instalación. ORIGINS funciona con un mundo, un datapack y un paquete de recursos. El ZIP excluye mods, plugins y ejecutables.

1. Descomprime una vez el ZIP de entrega. Conserva los ZIP interiores cerrados. Usa una partida nueva y conserva por separado cualquier mundo anterior.
2. Inicia la instancia una vez para generar la configuración y ciérrala. En `config/cobblemon/main.json` deja `"enableSpawning": false` y `"playerDamagePokemon": true`. El primer ajuste limita las apariciones a los hábitats del mapa y afecta a los demás mundos de esa instancia. En multijugador se configura en el servidor.
3. **Servidor dedicado.** Copia la carpeta completa `Tres-Coronas` junto a `server.properties`. Configura `level-name=Tres-Coronas`, `gamemode=adventure`, `force-gamemode=true` y `pvp=false`. Activa `ORIGINS-Models.zip` en los paquetes de recursos de cada cliente o distribúyelo mediante la URL directa del servidor y el SHA-1 incluido. Arranca con el datapack ya instalado dentro del mundo.
4. **Partida local.** Copia esa misma carpeta en `saves` de la instancia y abre «ORIGINS · Tres Coronas». La carpeta incluye `resources.zip`. Si los objetos aparecen con su aspecto de Minecraft, activa la copia externa del paquete de recursos. La prueba de ejecución se hizo en servidor dedicado.
5. Abre el chat y escribe `/trigger origins`. Elige reino y clase una vez. Si la guía no aparece, comprueba que el archivo esté en `Tres-Coronas/datapacks/ORIGINS-Data.zip` y revisa `/datapack list enabled` desde consola. Reinicia por completo después de instalar los patrones de armadura.

## Primera expedición

Para seguir este ejemplo elige Articuno y Warrior. Visita a Eira en el Atrio de la Escarcha. Consulta «Ruta inicial» con `/trigger origins set 117`. Las coordenadas se indican en orden X, Y, Z.

1. En el Prado de Campanillas, cerca de −48, 71, −248, extrae al menos **3 Copper y 4 Oak**. Usa el pico o el hacha de ORIGINS y da tres golpes espaciados en cada nodo. Tu primera extracción te lleva al nivel 2.
2. Busca la familia de Squirtle en la Bahía del Deshielo, junto a 105, 71, −185. Acércate a cuatro bloques o menos y usa «Estudiar». El estudio desbloquea la familia en el taller. El pacto es opcional. Si aparece Wartortle podrás estudiar la línea, pero su material es distinto.
3. Derrota a un Squirtle salvaje marcado por el mapa con tu personaje hasta obtener **Squirtle Hull**. Las tijeras de Skinning en la mano secundaria añaden una Escama flexible. El drop especial es independiente de las tijeras. Un ejemplar vinculado queda fuera de la tabla.
4. Ve al Refugio del Abeto, cerca de 44, 71, −244. En «Taller → I» crea un Lingote I con 3 Copper, una Placa I con el lingote y 1 Oak, y un Listón I con 3 Oak.
5. En «Equipo → Escudo» combina la placa, el listón y Squirtle Hull para obtener **Turtle Shield**. Si quieres un anillo, guarda otro Hull, prepara un Lingote I y un Engaste I con 2 Copper y 1 Trout. Equípalo en la séptima u octava posición de la barra.

## Guías incluidas

- **ORIGINS-Tres-Coronas.html** contiene el mapa interactivo. Busca una especie, pulsa una pieza y alterna entre el coste de la etapa y el total desde la base. Pulsa un componente para ver su profesión y llegar a sus recursos. Funciona sin conexión salvo los enlaces de referencia.
- **ORIGINS-Atlas.html** describe las clases, vínculos y habilidades. **ORIGINS-Galeria.html** muestra la armería 3D. **ORIGINS-Blockbench.zip** contiene los proyectos editables.
- **Tablas/** contiene cuatro CSV para revisar materiales, recetas, trabajos y posiciones. Para las partidas rigen esas tablas y el atlas de expedición. Los archivos TSV de diseño conservan nombres de familia históricos.
- Consulta [reglas de la partida](docs/server-alpha.md), [habilidades](docs/skill-trees.md), [modelos](docs/models.md) y [alcance de la alfa](docs/alpha-design.md).

## Generar desde el repositorio

Usa Python 3.12 y JDK 21 desde la raíz del repositorio. Los artefactos se generan en `build/`. Las clases Java de `src/main` se usan como simulador de diseño y referencia para compilar datos. No se instalan en Minecraft.

```sh
sh run-tests.sh
python3 -m pip install -r tools/requirements.txt
python3 tools/server.py
python3 tools/check_data.py
python3 tools/atlas.py
python3 tools/models.py
python3 tools/check_models.py
python3 tools/world.py
python3 tools/guide.py
python3 tools/release.py
```
