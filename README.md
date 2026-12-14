# Cobblemon ORIGINS

Versión 0.4.0-alpha.1 para **servidor dedicado Fabric en Minecraft 1.21.1**. El catálogo contiene 227 especies de nueve generaciones. Hay 205 árboles de vínculo, 22 especies de fauna ordinaria, 5 clases con 20 habilidades y 227 modelos de equipo. El servidor guarda el progreso en el mundo. La bolsa, el pico y la pieza familiar son registros de ORIGINS y se gestionan por comandos.

**Usar un mundo de prueba independiente.** El módulo cambia las reglas de aparición y captura de Cobblemon y limita la construcción. El administrador debe registrar las vetas y los hábitats. Todavía no se distribuye un mapa.

## Probar la ruta

1. Instala en el servidor Java 21, Minecraft 1.21.1, Fabric Loader 0.20.1, Fabric API 0.116.19+1.21.1 y Cobblemon Fabric 1.8.4+1.21.1. Añade `origins.jar` a `mods/`. El cliente necesita el entorno compatible de Cobblemon. El JAR de ORIGINS solo se instala en el servidor dedicado. Activa `ORIGINS-Models.zip` sin descomprimir en los paquetes de recursos del cliente. Prueba `/origins ver Luxray` para inspeccionar su equipo.
2. Como operador, coloca tres bloques de mena de cobre separados entre sí. Apunta a cada uno y ejecuta `/origins veta`. Apunta luego a suelo firme con espacio libre encima y ejecuta `/origins habitat articuno Pidgey`. Hazlo fuera de la protección de aparición de Minecraft.
3. Como jugador, usa `/origins rito articuno Hunter` una sola vez y consulta `/origins guia`. Golpea una veta de cobre tres veces, dejando medio segundo entre golpes. Al completar la primera extracción alcanzas nivel 2.
4. Interactúa con el Pidgey registrado con la mano principal vacía. Agáchate y vuelve a interactuar para confirmar. Solo un compañero modifica tu rol a la vez. El ejemplar sale del mapa y se registra con su UUID de Pokémon, sin captura ni compañero invocable.
5. Completa otras dos extracciones de cobre. Usa en orden `/origins forjar`, `/origins equipar`, `/origins aprender` y `/origins tecnica`. Gust concede caída lenta y empuja a enemigos cercanos. Revisa el vínculo y el desgaste con `/origins estado`.

6. Revisa `/origins arbol`. Usa `/origins skill 1` y `/origins skill 5`. Activa `/origins barra` para lanzar al cambiar de ranura mientras estás agachado. Al nivel 3 recibes una segunda habilidad de clase. Al nivel 4 y con 25% de vínculo puedes abrir una senda de especie. Usa `/origins descansar` antes de pactar con otro individuo.

Consulta [roles, atributos, sendas y límites](docs/skill-trees.md). El atlas interactivo se incluye en el artefacto de GitHub Actions. Ábrelo en el navegador para simular combinaciones sin acceder a tu mundo.

## Compilar y verificar

Con un JDK 21, Python 3.10 o posterior y curl, ejecuta desde la raíz del repositorio

```sh
sh run-tests.sh
python3 tools/server.py --test
python3 tools/atlas.py
python3 tools/models.py
python3 tools/check_models.py
```

El primer comando comprueba las reglas independientes. El segundo descarga dependencias con SHA-256 fijado, construye `build/origins.jar` y ejecuta Fabric GameTest en dos procesos. Los informes son `build/gametest-initial.xml` y `build/gametest-reopen.xml`. El tercer comando genera `build/ORIGINS-Atlas.html`. Los dos últimos generan y verifican el [paquete de recursos, los proyectos de Blockbench y el visor 3D](docs/models.md). El artefacto de GitHub Actions se llama `origins-server`. No se deben instalar los JAR de desarrollo ni el de pruebas.

- [Operación, balance experimental y límites](docs/server-alpha.md)
- [Diseño de la alfa](docs/alpha-design.md)
- [Familias y especies](content/families.tsv)
- [Catálogo de equipo](content/equipment.tsv)
