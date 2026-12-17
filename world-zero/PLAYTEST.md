# Articuno 1–3 | Integration candidate

**Estado:** producción de terreno/arte, toques de runtime y carga estática verificables. El recorrido no se ha jugado en un cliente ni se ha sometido a dos jugadores, muerte/reingreso o reinicio real. No es una alfa completa y no habilita Zapdos ni Moltres. No usar un mundo existente.

La primera llegada y reaparición van a **Stillwing Sanctuary**. La salida sur conduce a **Shelterwood Pass**, hacia **Frostpine Hollow** y una derivación a **Meltwater Bank**. **Moraine Intake** queda al final del sendero. La orientación, el altar y la protección breve de llegada pertenecen al santuario. La caza y recolección quedan fuera.

## Construcción reproducible

```sh
python3 -m pip install Pillow
python3 world-zero/build_articuno_playtest.py --output-dir build/articuno --java java
```

El comando genera el mapa en un ZIP, los complementos **Frostpine Economy** y **Moraine Intake**, el pack gráfico y los modelos Blockbench editables. Con `--java` usa el JDK 21 y descarga el JAR oficial fijado de Mojang para validar los comandos y los avances, sin arrancar Minecraft. El manifiesto de salida identifica los paquetes y conserva la distinción entre parseo, arranque y prueba con cliente.

Para una prueba **privada** de la progresión Hunter/Pidgey, pasa `--training-catalog /ruta/catalog.json` con el [catálogo aprobado exacto](https://raw.githubusercontent.com/Romanticism-AI/cobblemon-origins/db6e4a11bef54f02b3838dcfdd11be0cc6a56882/design/stage-ii/catalog.json); no se activa por defecto. Genera un cuarto datapack de entrenamiento con enemigo vanilla. La variante experimental Cobblemon se mantiene fuera del paquete combinado.

## Prueba con Minecraft real (pendiente)

1. Usa [la preparación de plataforma](platform/README.md) para un mundo desechable Java/Fabric/Cobblemon 1.21.1. El CLI no acepta ninguna EULA. Acopla los datapacks de Economía y Moraine, y el de entrenamiento **solo** para esta prueba; instala el pack gráfico en el cliente.
2. Arranca una instancia ya autorizada sin jugadores, ejecuta `function origins_zero:admin/build` y espera `#build owz_state = 2`. Si falla, no reutilices el guardado ni abras acceso.
3. Con dos cuentas sin OP, elige Articuno desde espera neutral (`/trigger owz_realm_pick set 10`). Prueba la salida sur, lectura de hitos, llegada a Frostpine Hollow, muerte fuera del santuario y reingreso después de reiniciar la instancia. Los reinos sin santuario no deben ofrecer una falsa aparición.
4. Encarga el **Stillwing Hand Axe** en **Keeper’s Store** (`/trigger owze_work set 1`). Dos jugadores golpean el mismo pino. Comprueba exclusividad de la reserva, tres golpes, agotamiento y regeneración. Fabrica un **Stillwing Repair Kit** (`set 2`), utilízalo con el hacha en mano (`set 3`) e inspecciona los modelos en inventario y mano.
5. Si instalaste el piloto de entrenamiento, inscríbete en **Trail Desk** (`/trigger owzc_input set 2`), derrota al enemigo de práctica en **Frostpine Hollow**, prueba **Quick Attack** contra obstáculos y vuelve para cerrar el parte tras el nivel 3. No cuenta como validación de una especie Cobblemon.
6. En **Moraine Intake**, opera válvula y manómetro. Confirma que el aviso de crecida se puede reconocer sin depender del color, que el borde seguro evita daño y que los tres golpes válidos cierran el encuentro. La salida debe seguir accesible durante el intento. Prueba que el retorno no paga XP de nuevo ni modifica el registro del segundo jugador.

Registra commit, manifiesto y log, recorrido continuo a altura de jugador, resultado por paso y defectos encontrados. No promuevas este paquete a alfa si faltan evidencias.


## Candidate of the full Articuno route through Whiteout Roost

Use `--frostwake --training-catalog <catalog.json>` for the explicitly private,
fresh-save laboratory through Hangingwater Pass and Frostwake Ascent. It adds
Iceglass Relay, an audited Tier II forge, Whiteout Roost, and the Trail Journal
(`/trigger owz_journal`, using milestone evidence, not granting power). It does
not update a previously generated test save; never copy a larger terrain pack
over a used world. Frostpine is still a vanilla training fixture by default
when this explicit build flag is selected; do not advertise live Bond balance.

Check the second milestone with two players independently operating the valve
circuits. Obtain the Moraine Pick at Hangingwater Forge after the Moraine
and training requirements; verify the three exposed ore approaches and
same-grade ore/ingot repair. For Whiteout Roost, verify the upper traverse and
the leeward path separately; the solo lookout and return remain open. Test the
ritual with two distinct players, including interruption/rejoin, and verify an
unrelated or unassigned third player cannot receive completion. The current
guardian is a provisional echo, and there is no production faction reward.
