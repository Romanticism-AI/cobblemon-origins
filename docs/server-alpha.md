# Operación de la alfa 0.5

El datapack guarda el perfil mediante marcadores y etiquetas del mundo. Al respaldar una partida, conserva el mundo completo, incluidos los datos de jugador y las entidades. Las pruebas deben realizarse en un mundo independiente. Activar el pack afecta a todos los jugadores conectados.

## Controles

Usa los enlaces de chat de `/trigger origins`. Para accesos directos escribe `/trigger origins set N` y sustituye N por el número correspondiente. Los jugadores no necesitan permisos de operador.

| N | Acción |
|---|---|
| 1 | Guía o elección inicial si no hay perfil |
| 2 y 3 | Estudiar y pactar con el ejemplar libre más cercano |
| 4 | Solicitar la liberación del vínculo. El menú pide confirmar |
| 5 y 6 | Árbol y activación o desactivación de la barra |
| 41 a 45 | Usar una de las cinco habilidades |
| 51 a 58 | Elegir A o B para las habilidades 1 a 4, por parejas |
| 61 a 64 | Fabricar arma, armadura, talismán o escudo de la última familia estudiada |
| 65 a 68 | Refinar una pieza sostenida, en el mismo orden |
| 71 y 72 | Elegir Alba u Ocaso |
| 73 | Evolucionar el vínculo con el arma de la etapa siguiente en la mano |
| 74 | Borrar las cuatro variantes a cambio de seis unidades de cobre |

## Ruta y costes provisionales

La primera extracción o victoria sobre un enemigo admitido abre el nivel 2. Las siguientes metas de acciones acumuladas son 3, 6, 10, 15, 21, 28, 36 y 45. El vínculo empieza en 10% y gana cinco puntos por acción hasta su límite. Los Pokémon quedan fuera de la lista de blancos de clase.

El primer impacto reserva la veta por tres segundos y cada golpe válido renueva esa reserva. Un jugador puede mantener varias reservas hasta que expiren. El tercer impacto entrega una o dos unidades de cobre, más una desde el nivel 5 y otra con pico de diamante. El saldo se guarda en el perfil. La mena pasa a piedra durante 600 ticks cargados. El administrador debe mantener el mapa en aventura para impedir que se rompan los bloques. Los nodos funcionan en chunks cargados.

Cada pieza cuesta 4, 8 y 12 de cobre en las etapas 1, 2 y 3. Requieren nivel 2, 4 y 6, respectivamente. La primera etapa se entrega con el comportamiento de /give, que puede dejar el objeto en el suelo si el inventario está lleno. Cada refinado sustituye el objeto por el de la etapa siguiente con durabilidad completa. Se pierden los cambios de nombre. El refinado de piezas encantadas queda bloqueado para conservarlas. El objeto de estudio es la familia más reciente. El pacto permanece aunque se estudie otra.

## Límites de esta prueba

El administrador registra los hábitats. Se intenta generar un ejemplar si hay jugadores cerca y no quedan ejemplares de ORIGINS libres en 12 bloques. El control se repite cada 30 segundos. Los Pokémon de hábitat se crean con la propiedad uncatchable. Se comprueban origen, especie, reino y etiqueta antes del pacto. El individuo queda marcado como vinculado y su UUID se guarda en cuatro marcadores. Puede seguir visible hasta desaparecer. No se añade un Pokémon al equipo de Cobblemon. Al evolucionar cambia el registro del vínculo en ORIGINS.

Se filtran recetas de Poké Balls y conjuntos de generación de estructuras de Cobblemon de menor prioridad. El filtro no borra inventarios ni terreno explorado. Quedan por revisar los objetos de botín, la selección inicial de Cobblemon, las incorporaciones a aldeas, la captura por otras vías y la protección integral del mapa. Configura el mundo como indica el README. La prueba no reemplaza la interfaz de Cobblemon.

## Verificaciones

Se arrancó un servidor local con Minecraft 1.21.1, Fabric Loader, Fabric API y Cobblemon 1.8.4. Se comprobó la carga de las funciones y del registro de adornos con un arranque completo. Las pruebas de sesión usaron dos clientes automatizados, comandos de consola y eventos de golpe simulados. Se comprobaron reserva compartida, progreso, elección de clase, pacto con Pidgey, fabricación de las tres piezas, refinado a Otto Bow, protección de objetos encantados, evolución a Pidgeotto, efecto de Gust, tiro a distancia, XP por victoria y persistencia tras reiniciar. Para aislar el refinado y la evolución se asignaron recursos, nivel y porcentaje de prueba.

El cliente automatizado no interpreta todas las recetas de Cobblemon y se reconecta tras tiempos de espera. Estos ensayos cubren el estado del servidor. Quedan pendientes una sesión gráfica de extremo a extremo, pruebas de carga sostenida y el balance de todas las combinaciones.
