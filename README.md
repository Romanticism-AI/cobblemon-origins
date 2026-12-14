# Cobblemon ORIGINS · 0.5.0-alpha.1

**Cobblemon es el único mod de juego.** Para esta versión se usa Minecraft Java 1.21.1 con Fabric Loader 0.20.1, Fabric API 0.116.19 y Cobblemon Fabric 1.8.4. Fabric API es una dependencia obligatoria de Cobblemon en esta configuración. ORIGINS se distribuye en dos paquetes de datos y recursos. No instales JAR de ORIGINS, complementos de Paper ni servidores híbridos.

## Probar una partida

1. Prepara un servidor de prueba con Java 21 y las versiones anteriores. Usa la misma instalación de Cobblemon en el cliente. Para un mapa controlado configura `gamemode=adventure` y `generate-structures=false` antes de crear el mundo. En `config/cobblemon/main.json` puedes desactivar `enableSpawning` para utilizar solo hábitats registrados. Hazlo con el servidor detenido.
2. Copia `ORIGINS-Data.zip` sin descomprimir en `world/datapacks/` antes de arrancar. Si tu mundo tiene otro nombre, usa su carpeta. Haz un arranque completo para registrar los patrones de armadura. Comprueba `/datapack list enabled`. Esta versión empieza perfiles nuevos y no convierte el progreso de la antigua alfa.
3. Activa `ORIGINS-Models.zip` en Paquetes de recursos de cada cliente. También puedes distribuirlo como paquete del servidor desde una URL directa con su SHA-1. El ZIP exterior de la entrega solo sirve para transportar los archivos.
4. Como operador en creativo, prepara tres bloques de mena de cobre expuestos. Registra cada bloque con `/execute positioned X Y Z run function origins:admin/vein`, sustituyendo X Y Z por sus coordenadas. En un claro, sobre suelo firme, ejecuta `/function origins:admin/habitat/pidgey`. Deja espacio para que el ejemplar camine. Para otra especie usa el autocompletado. Se admiten 131 especies salvajes. Separa los hábitats más de 12 bloques.
5. En aventura, abre `/trigger origins`, elige Articuno y Hunter y golpea una veta tres veces con el pico, con al menos medio segundo entre golpes. Al llegar a nivel 2, acércate al Pidgey libre a menos de cuatro bloques y pulsa Estudiar y Confirmar. Cada acción utiliza el ejemplar elegible más cercano en ese momento.
6. Reúne cuatro unidades de cobre. Abre la guía y pulsa Arma para fabricar Pigeon Bow. Sostén el arco y usa la habilidad 5 para probar Gust. Con la capa equipada puedes cambiar de ranura y conservar el vínculo. Para probar la progresión completa consulta la guía de [servidor](docs/server-alpha.md) y las [habilidades](docs/skill-trees.md).

## Contenido y alcance

Hay 227 especies, 205 vínculos, 22 especies de fauna, 5 clases, 20 habilidades base y 40 variantes. La [armería](docs/models.md) incluye un arma, una pieza de armadura y un talismán propios de cada especie, más 26 escudos. Los diseños son originales. El mapa de los tres reinos y los sistemas de profesiones avanzadas siguen en desarrollo.

## Generar y revisar

Desde la raíz del proyecto, con Python 3.10 o posterior, ejecuta lo siguiente.

```sh
python3 tools/server.py
python3 tools/check_data.py
python3 tools/models.py
python3 tools/check_models.py
python3 tools/atlas.py
```

Los paquetes, la galería, el atlas y los proyectos de Blockbench quedan en `build/`. GitHub Actions los entrega en `origins-packs`. Las clases de Java en `src/main` sirven para simular el balance y verificar el diseño con `sh run-tests.sh` y JDK 21. El proceso de distribución excluye clases Java y JAR. Los ensayos de ese simulador y las pruebas de ejecución en Minecraft se documentan por separado.
