# Operación de la alfa técnica

Consulta la [ruta de prueba](../README.md) para instalar el servidor. Los precios, los porcentajes, las acciones de combate y la relación provisional entre minería y nivel humano están sujetos a pruebas de balance.

## Preparación del mapa

El servidor guarda por mundo las coordenadas del mundo principal. El operador necesita permiso 2 y debe apuntar al bloque a cinco metros o menos. No se crean puntos automáticamente.

| Comando del operador | Acción |
|---|---|
| `/origins veta` | Registra la mena normal de cobre, hierro u oro que estás mirando. |
| `/origins habitat <reino> <especie>` | Coloca un punto sobre el suelo seleccionado. El autocompletado filtra el catálogo por reino y etapa salvaje. |
| `/origins retirar` | Retira el registro al apuntar a la veta o al suelo de un hábitat. Elimina el ejemplar silvestre asociado si está cargado. |

Un punto admite un ejemplar activo a la vez. Revisa los puntos cada segundo en zonas cargadas. Requiere suelo, espacio y un jugador a menos de 40 bloques. Al pactar o detectar la ausencia del ejemplar, espera 30 segundos de tiempo del mundo. La entidad puede desplazarse hasta 12 bloques del punto. Los encuentros ajenos al registro quedan fuera del pacto.

Para abrir una zona pequeña que admita todas las clases, registra Geodude, Rattata, Pidgey, Psyduck y Jigglypuff. Las cinco familias son locales en los tres reinos. Añade las familias regionales para ofrecer todas las opciones del rito. Usa varias rutas de cobre con suficientes vetas para los jugadores simultáneos.

## Personaje

- Usa `/origins rito <articuno|zapdos|moltres> <Warrior|Rogue|Hunter|Mage|Priest>` una vez. La especie perfecta y la afinidad se guardan en el servidor.
- Consulta `/origins guia` para obtener el siguiente paso y `/origins estado` para ver tu ficha. La guía prioriza puntos compatibles disponibles y usa distancia en línea recta.
- Con nivel 2 puedes pactar con un individuo salvaje compatible. El pacto consume el encuentro. Usa `/origins descansar` para guardar al compañero activo y `/origins reserva` para elegir uno de los anteriores.
- La primera pieza se fabrica con `/origins forjar`. El mismo comando mejora una pieza existente sin renovar su condición ni cambiar su UUID. `/origins equipar` alterna entre pieza activa y guardada. Se usa un único espacio de equipo familiar gestionado por el servidor.
- `/origins aprender` consume un punto al llegar al 10% de vínculo. `/origins tecnica` requiere la pieza correcta equipada y en buen estado. Un uso válido consume cinco de condición y activa 20 segundos de espera. `/origins reparar` consume dos minerales y restaura hasta 50 de condición.
- Las técnicas ofensivas seleccionan enemigos hostiles visibles en la dirección de la mirada, con un alcance que depende de la familia. Sing afecta el área cercana. Life Dew también beneficia a otros jugadores cercanos visibles. Los efectos son interpretaciones provisionales para combate en tiempo real.

## Extracción y fabricación

| Mena | Pico mínimo | Nivel de minería | Golpes | Regeneración | XP y vínculo por extracción |
|---|---|---|---|---|---|
| Cobre | T1 | 1 | 3 | 30 s | 10 XP y 5 puntos porcentuales |
| Hierro | T2 | 3 | 4 | 60 s | 20 XP y 10 puntos porcentuales |
| Oro | T3 | 5 | 5 | 90 s | 30 XP y 15 puntos porcentuales |

El primer golpe reserva la veta. Deja al menos ocho ticks entre golpes. Al cambiar de veta, salir del alcance, desconectarse o pasar tres segundos sin golpear, se pierde la reserva. El mineral llega al completar la extracción. La veta se convierte en piedra y recupera su apariencia al regenerarse. Los tiempos se expresan a 20 ticks por segundo. El crédito de vínculo empieza después del pacto y respeta el tope familiar.

El pico virtual empieza en T1 y dura 30 extracciones. Con `/origins mejorar` se gastan cinco minerales para T2 y diez para T3. `/origins pico` restaura el pico por un mineral. Si está roto y la bolsa quedó vacía, permite una sola extracción de recuperación.

Los tres recursos aportan mineral a la misma bolsa de prueba. El tier, el nivel de minería y el pico afectan el rendimiento o la calidad. La fabricación paga primero con la calidad mínima disponible. Las muestras familiares son un mecanismo temporal para probar la economía antes de las tablas de botín.

| Etapa de la pieza | Origen de la muestra | Coste adicional |
|---|---|---|
| 1 | Pacto | 2 minerales Q1 o mejores |
| 2 | 25% de vínculo | 4 minerales Q2 o mejores |
| 3 | 50% de vínculo | 6 minerales Q3 |

Cada etapa necesita una muestra y solo existe si figura en el catálogo. Para el equipo ordinario, estudia la familia con la mano vacía y usa `/origins fabricar <especie>`. Consulta el [sistema de progresión](skill-trees.md).

## Guardado y límites

El archivo del mundo es `data/origins_rpg.dat`. Usa el guardado normal de Minecraft. Conserva una copia del mundo antes de cambiar de versión. Ante un archivo ilegible o una asignación incompatible, revisa el registro y restaura el conjunto completo. No borres el archivo para forzar un inicio limpio. Las reservas parciales de golpes son temporales. Los tiempos de regeneración sí se conservan.

Se interceptan la elección de inicial, el uso ordinario de Poké Balls, el impacto de captura, la interacción con el PC y las apariciones del evento de Cobblemon. Hay restricciones sobre rotura y colocación directa de bloques. El cliente puede seguir mostrando botones. Falta comprobar otras rutas de modificación del mundo, estructuras, líquidos, explosiones, comandos externos e interacciones con otros mods. No se recomienda abrir esta compilación al público.

Las pruebas automáticas usan un servidor Fabric GameTest, un jugador de prueba conectado al servidor simulado y jugadores de Fabric. El segundo proceso de Java abre un archivo de ensayo creado por el primero con el gestor de persistencia de Minecraft. No se ha probado una sesión gráfica de dos clientes, un cierre forzado ni carga sostenida de un servidor público. En mundos temporales nuevos, Cobblemon puede registrar que faltan archivos de respaldo del jugador simulado. El guardado de ORIGINS se verifica de forma independiente.

## Prueba de competencia

La prueba `MiningLoadTest` simula 64 recolectores en parejas sobre 32 vetas de cobre. Todos cambian simultáneamente a la veta siguiente cada tres segundos. Se comprueban la reserva del último golpe, la regeneración y la ausencia de cobros duplicados. La reserva anterior se libera incluso si falla el intento sobre la nueva veta. La simulación ejecuta 1.280.000 intentos secuenciales sobre el núcleo. No mide latencia de red ni rendimiento con 64 clientes.
