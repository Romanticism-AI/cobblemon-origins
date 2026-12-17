# Articuno: plataforma de prueba reproducible

**Plataforma fijada:** Minecraft Java **1.21.1** + Java **21** + Fabric Loader **0.20.1** (launcher Installer **1.1.2**) + Fabric API **0.116.19+1.21.1** + Cobblemon Fabric **1.8.4+1.21.1**. Cobblemon es el único mod de juego; Fabric API es su dependencia. Paper es otra plataforma y no se usa aquí. El importador consume la geometría nueva; no monta ningún mapa, script, datos de juego ni paquete de 0.15.

## Ejecutar en una instancia desechable

1. Obtén las tres dependencias **exactas** y guárdalas con este esquema. No vienen en este repositorio:

   ```
   dependencies/
     fabric-server.jar
     mods/
       fabric-api-0.116.19+1.21.1.jar
       Cobblemon-fabric-1.8.4+1.21.1.jar
   ```

   [Launcher Fabric para el pin exacto](https://meta.fabricmc.net/v2/versions/loader/1.21.1/0.20.1/1.1.2/server/jar) ·
   [Fabric API oficial](https://modrinth.com/mod/fabric-api/version/xAFIszFy) ·
   [Cobblemon oficial](https://modrinth.com/mod/cobblemon/version/PdOzYHKU).
   Las sumas SHA-256 están en [platform-lock.json](platform-lock.json); el script también comprueba el manifiesto interno. El primer arranque real del [launcher de Fabric](https://wiki.fabricmc.net/install) descarga los componentes de Minecraft y Loader que falten para este perfil. Se fija **la serie mayor de Java**; usa Java 21 actualizado.

2. Prepara una carpeta que aún no exista. Da al script el **datapack interno**, no el instalador ZIP exterior. El argumento `--addon-pack` se puede repetir y el orden queda registrado.

   ```sh
   python3 world-zero/platform/instance.py prepare --instance ./run-stillwing-test \
       --datapack ./build/ORIGINS-World-Zero-1.21.1.zip --dependencies ./dependencies
   python3 world-zero/platform/instance.py start --instance ./run-stillwing-test \
       --java /path/to/jdk21/bin/java --dry-run
   ```

   El perfil solo escucha en `127.0.0.1:25565` (o el `--port` del paso anterior); conserva autenticación Mojang y lista blanca, y rechaza RCON, query, cambios en binarios y datapacks adicionales no registrados. No copies un mundo existente. Tampoco copies este directorio a un anfitrión de producción. Los módulos admitidos son datapacks Java formato 48, en espacios `origins_*` o `stillwing_economy`, sin conflictos, sin generación de mundo ni reemplazo de las etiquetas vanilla. Para el paquete integrado, ejecuta también `world-zero/qa/check_pack_set.py` y la comprobación Brigadier/preset de la rama central.

3. Solo en una instancia que ya estás autorizado a ejecutar, usa el mismo comando `start` sin `--dry-run`. El lanzador comprueba que la instancia ya contiene una EULA aceptada. **No crea ni altera `eula.txt` y se detiene antes de lanzar el servidor si falta.** El servidor usa por defecto modo espectador, sin forzarlo al reingresar. No se necesita publicar la instancia en Internet. Añade por consola a los testers que corresponda a tu lista blanca; no les concedas operador.

4. Espera a `Done` en la consola y comprueba que está habilitado el datapack nuevo. Sin clientes conectados, usa:

   ```text
   function origins_zero:admin/build
   scoreboard players get #build owz_state
   ```

   Espera **2**. No reconstruyas tras reiniciar; el estado pertenece al guardado nuevo. Si hay 0, 1 persistente, o 3, no abras la instancia a jugadores. El setup deshabilita spawn natural vanilla al construir la cuenca y fija `enableSpawning=false` y `playerDamagePokemon=true` para Cobblemon. Los encuentros tienen que invocarse mediante contenido explícito. El starter o las pantallas de Cobblemon aún necesitan validación en un cliente real; este perfil no asegura que hayan quedado suprimidas.

5. Conecta un cliente Java 1.21.1 con los **mismos Fabric, Fabric API y Cobblemon** desde ese equipo. Usa una cuenta admitida sin operador. El menú neutral no es un reino jugable: `/trigger owz_realm_pick set 10` elige Articuno y lleva a **Stillwing Sanctuary** en (158,112,116), yaw −108/pitch −10. Los intentos 20 y 30 no seleccionan ni trasladan: no se han abierto Zapdos y Moltres. El estado se conserva al reconectar.

## Contrato para módulos

- `#build owz_state = 2` + `@s owz_realm = 1` + jugador Adventure = participante de Articuno; no reescribir estos campos ni enviar al jugador a otra corte.
- `owz_entry_safe` vale 0 fuera del resguardo; empieza en **80 ticks** en entrada o respawn válido. Se corta al salir del radio de 7 bloques, de Overworld o de Adventure. Los módulos de combate deben ignorar a los jugadores con el marcador positivo para selección y daño desprotegido. La Resistencia vanilla 4 dura como máximo un segundo extra; no garantiza protección de daño de vacío, comandos o sistemas que omitan el contrato.
- Economía, combate y demás guardan su propio scoreboard/storage en nombres separados. Los addons declaran `load` / `tick` sin `replace`; nunca instalan sobrescrituras de `origins_zero:realm/*`, presets, activos de terceros o namespace 0.15.
- Rutas de poder/cliente extra no se instalan por esta herramienta. Sin pruebas de un cliente real, un bot o una lectura de NBT no certifican jugabilidad.

## Evidencia: no mezclar niveles de prueba

| Nivel | Verificación |
|---|---|
| Estático | `python3 -m unittest discover -s world-zero/tests -p 'test_*.py'`; exportación de la geometría, controles de carga, persistencia ficticia, checksums y ensayo seco de la CLI con Java 21 real. |
| Arranque servidor | Instancia autorizada, Fabric y ambos mods cargados, consola `Done`, datapacks reconocidos, importación con estado 2 y sin errores. Verifica tras `save-all flush`, `stop` y nuevo arranque; sigue en 2 y no hay autoconstrucción. |
| Cliente real | Cuenta normal, 20/30 no cambian reino; 10 abre Articuno con vista del altar; segundo intento falla; desconecta y reconecta lejos del punto de inicio; muerte solo devuelve al santuario propio; si una prueba obstruye el pad vuelve a espera, conserva el reino y no se habilita un reino ajeno. Restaura el pad antes de retirar la instancia. Comprueba un segundo jugador por separado si vas a evaluar multijugador. |
| Estado grabado | Después de **detener** el servidor, ejecuta `python3 world-zero/platform/save_evidence.py --instance ./run-stillwing-test --server-stopped`. Resume el estado `level.dat` / `scoreboard.dat` / `playerdata` local, sin publicar nombres y sin declarar que el cliente jugó. |

La instancia de este desarrollo se preparó y pasó el ensayo seco con el stack exacto; el arranque se bloqueó porque no estaba autorizada por EULA. No se generó `level.dat`. El recorrido de un jugador real no está certificado.
