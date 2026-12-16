# Atlas de expedición · 0.13

## Cómo leer el continente

El mundo pregenerado incluye el mar exterior. En la cartografía se cuenta una vez cada posición horizontal de tierra seca antes de colocar árboles, puentes y construcciones. La costa se ajusta al relieve por reino hasta alcanzar 3.000.000 de columnas. La superficie del círculo común de radio 72 se contabiliza aparte. Esta igualdad deja que varíen la pendiente, la longitud de costa, el número de islas y el tiempo de recorrido. Los 21 subtotales y las alturas del suelo figuran en `Tablas/Subbiomas.csv`.

Abre **Subbiomas** en el atlas para aislar un distrito. El límite destacado y el nombre bajo el cursor muestrean el terreno cada ocho bloques. Los totales usan el recuento bloque a bloque. Los números de la lámina del continente corresponden a estos distritos, mientras que los números en las cartas regionales identifican lugares. La brújula apunta al norte y las coordenadas horizontales usan X y Z.

### Cortes de terreno

Abre **Explorar relieve 3D** en el atlas con un navegador actualizado. Cada uno de los 124 lugares y los 21 subbiomas tiene una sección de 128 × 128 columnas leída de las regiones del guardado. La vista incluye los bloques de Y 48 a Y 127, con colores de mapa y cubos para formas parciales. Los personajes y la iluminación del cliente quedan fuera. En la Mina del Eco pulsa **Subsuelo** y ajusta el corte entre Y 58 e Y 69 para recorrer el descenso y observar las vigas. En las áreas abiertas usa la rueda y arrastra para ver las copas y los cambios de pendiente. Gira en pasos de 90°.

La Ruina de las Tres Alas conserva tres arquerías interrumpidas. El hielo, el cobre oxidado y la arenisca señalan cada salida. Los claros de los primeros parajes respetan los grupos de fauna y las zonas de extracción. En sus márgenes crecen abetos, robles y acacias según el reino.

Para comparar territorios a pie, prueba estas tres lecturas del relieve.

- **Articuno**. En las Lenguas glaciares, el hielo azul ocupa surcos largos. En el Karst blanco las chimeneas de calcita cortan la línea de visión. En los Fiordos de cobalto los desniveles se concentran junto al mar.
- **Zapdos**. La Dehesa de las abejas deja ver referencias lejanas. El Bosque de gigantes las oculta con varias alturas de copa y raíces anchas. En la Marisma del loto los bancos de arcilla, el manglar y los brazos de agua dividen el paso.
- **Moltres**. Las dunas orientan por sus crestas paralelas. Las barrancas forman escalones de arenisca con estratos amarillos. La depresión de la caldera se distingue por su borde anular y las Salinas de nácar por las costras claras del litoral.

Los biomas de Minecraft, la forma del terreno y los puntos de fauna son capas distintas. Los 21 nombres del atlas describen paisajes personalizados. El HUD del servidor registra los 124 lugares de interés y los reinos. Los 21 distritos no añaden recompensas repetibles.

## Una ruina para tres comunidades

Al entrar, gira alrededor del altar. Al norte del círculo se alzan las alas de hielo. En el suroeste asoma el cobre. La arenisca roja señala el sureste. Entre las alas quedan tres salidas cortas y un anillo de columnas de distinta altura. La única persona que espera allí es Eira. El pabellón del sur conserva mesas con las que empezar a fabricar. Las demás reparaciones dependen de las contribuciones de los jugadores.

Los muros de las otras construcciones conservan la huella de su antigua función. Los talleres carecen de parte del tejado y los puestos de las caravanas han perdido sus toldos. Se puede usar lo que queda. El regreso desde una baliza es gratuito. Desde la ruina solo puedes viajar a una baliza descubierta de tu propio reino. Al salir del centro elige un accidente del terreno como referencia. Los restos de calzada y los puentes locales no forman una carretera entre reinos.

### Cómo se lee cada límite

| Encuentro | Qué cambia al cruzar | Motivo para detenerse |
|---|---|---|
| Articuno y Zapdos | Nieve y hielo azul dan paso a raíces, suelo de musgo y dosel | Star Quartz en la Garganta de la Piedra Azul. Sage en la Turbera de las Centellas |
| Articuno y Moltres | Del nevero se pasa a escoria oscura, costras blancas y tierra roja | Sun Lily en el Jardín de Fumarolas. Iron en el Pedernal de la Nieve |
| Zapdos y Moltres | Un cauce con brazos secundarios separa los suelos húmedos de los abanicos de grava y arenisca | Ironwood en Raíces de Carbón. Cedar en el Soto de las Dos Lluvias |

Son lugares de encuentro opcionales. Los nodos funcionan con la misma reserva y regeneración que en el interior. Los seis tipos de material también aparecen lejos del límite. La persona que llegue primero puede ocupar un nodo, pero nadie debe controlar el paso para que su reino consiga un ingrediente.

## El diario y el HUD

El servidor consulta la posición cada cinco ticks, un cuarto de segundo a 20 TPS. Calcula el territorio con dos contornos definidos por tramos de 16 bloques. Un círculo de 72 bloques identifica la zona central. La detección del lugar usa la distancia tridimensional al marcador más cercano. El radio habitual es 25 bloques. Se amplía a 56 en los doce hábitats extensos y baja a 12 en la cámara subterránea de cada alfa.

- Al cruzar un dominio se anuncia su nombre. Cuando el cambio coincide con un descubrimiento, tiene prioridad el lugar.
- En la primera visita se muestra un subtítulo y una nota de campo. La barra de habilidades permanece disponible. Una visita repetida recibe un aviso más corto, sin sumar otra entrada. Para reactivarlo hay que salir seis bloques más allá del radio. Entre avisos repetidos hay una pausa de cuatro segundos.
- El diario se consulta con `/trigger origins set 180`. Las entradas en blanco dan un rumbo y una distancia aproximada desde la ruina. Tras visitar el lugar revelan nombre y coordenadas. Pasa el cursor para leer la descripción y recuperar las memorias resueltas.
- Con `/trigger origins set 181` puedes silenciar los avisos de territorio y lugar. Se siguen registrando los descubrimientos y recibes la respuesta de los sellos.
- El atlas HTML es una guía completa y funciona sin conexión. Ofrece filtros de caza, alfas, bóvedas, fronteras, hábitats, talleres y extracción. «Plano local» muestra posiciones de juego proyectadas sobre la superficie. En una mina o bóveda, consulta Y para distinguir la galería del terreno superior. La guía externa no lee tu partida.

## Ecología de campo

Los cotos son objetivos previsibles para completar contratos. Cada uno tiene tres focos de la familia principal y comprueba las bajas en las inmediaciones. Los puntos de aparición ordinaria se reevalúan cada 40 segundos y los del grupo cada 22 segundos si hay jugadores cerca. La densidad local puede aplazar la aparición. Las familias pasivas, huidizas, territoriales o agresivas conservan su conducta.

Los doce hábitats extensos tienen tres focos de día y otros tres de noche a unos 46 bloques del centro. Las seis fronteras y las nueve bóvedas aportan una pareja cada una. En total se alternan 51 focos diurnos y 51 nocturnos. El cambio a los 12.000 ticks controla las nuevas apariciones. Una criatura existente puede permanecer durante el siguiente turno. El ciclo comienza de nuevo a los 24.000 ticks.

| Reino | Ejemplo de exploración | Cambio que conviene observar |
|---|---|---|
| Articuno | En el Pinar de Cristal hay Cedar bajo ramas heladas | La actividad de Snom, Chingling y Starly cede a Hoothoot, Misdreavus y Sneasel |
| Zapdos | En las Lomas de la Magnetita hay Iron entre rocas con inclusiones metálicas | Beldum, Magnemite y Aron comparten la loma de día. Por la noche llegan Joltik, Geodude y Duskull |
| Moltres | En el Laberinto de Toba hay Copper entre tabiques erosionados | De día asoman Trapinch, Sandshrew y Dwebble. Al anochecer aparecen Ekans, Sandile y Houndour |

## Dos escalas de mazmorra

La entrada de cada bóveda menor está en el lado sur. Los sellos del este y del oeste se recuperan en cualquier orden. Entra en un radio de 2,4 bloques de cada luz y vuelve a la piedra de oro situada entre las dos mitades de la sala. Hay seis fichas y una memoria por jugador y bóveda. Las nueve memorias cuentan por qué llegaron los supervivientes a Tres Alas. Los materiales se renuevan aunque ya hayas completado la cámara.

| Región | Vestigios que puedes reconocer desde fuera | Recursos del subsuelo en el mismo orden |
|---|---|---|
| Articuno | Cadenas de la hielera, costillar del osario, tubos del coro | Iron, Cedar, Star Quartz |
| Zapdos | Rueda del batán, cubas del colmenar, bornes del aljibe | Cedar, Sage, Iron |
| Moltres | Bastidores del secadero, chimeneas del horno, arcos del acueducto | Sage, Star Quartz, Ironwood |

## Ruta de los guardianes

La distancia entre cámaras se mide en el plano horizontal. Los dos alfas más cercanos de todo el mapa son Glalie y Lairon, a 897,57 bloques. Dentro de un reino, la mínima es de 977,66 bloques entre la Galería de Ferrita y la Aguja de Tormenta. La primera cámara queda a 673–716 bloques de Tres Alas. El recorrido a pie es más largo por los cauces, desniveles y desvíos.

| Reino y nivel | Lugar y alfa | Función en el paisaje | Recorrido de los resonadores |
|---|---|---|---|
| Articuno 3 | Pozo de Cristal · Glalie | El hielo invade una explotación al pie del circo. Snorunt ocupa la rampa de entrada. | Galería este y derrumbe oeste |
| Articuno 6 | Faro de las Ánimas · Chandelure | La antigua luz guía a los viajeros hacia la colonia de Litwick que quedó en el fiordo. | Lente al NO y muelle al SE |
| Articuno 10 | Corona del Glaciar · Mamoswine | El guardián protege el paso desde los pastos de Swinub hasta el hielo permanente. | Aguja SO y espolón NE |
| Zapdos 3 | Galería de Ferrita · Lairon | El hierro de los rieles atrae a los Aron. Una rama del descenso lleva al torno. | Ramal sur y torno norte |
| Zapdos 6 | Archivo de la Tormenta · Gengar | Una descarga abrió la cubierta. Las sombras se ocultan entre estantes y cobre. | Depósito SO y colector NE |
| Zapdos 10 | Aguja de Tormenta · Luxray | El risco conductor domina las praderas de Shinx y el bosque húmedo. | Toma NO y colector SE |
| Moltres 3 | Cámara de Halita · Naclstack | La concentración de sal alimenta una colonia de Nacli bajo las dunas. | Dos cubas del sur, de arriba abajo |
| Moltres 6 | Cripta de Ceniza · Houndoom | La jauría de los Campos de Escoria ocupa los nichos cálidos de los hornos. | Nicho NO y urna SE |
| Moltres 10 | Boca de la Caldera · Hydreigon | La roca negra prolonga hasta el cráter el hábitat subterráneo de Deino. | Chimenea SO y respiradero NE |

El primer combate enseña a salir de un área. El segundo permite esquivar hacia el interior o hacia fuera. El tercero obliga a desplazarse en diagonal. La advertencia se dibuja alrededor del alfa, que puede moverse. Si el grupo abandona el recinto, el encuentro se reinicia tras 120 comprobaciones con la zona cargada. El huevo permanece en letargo. El altar regional reconoce las tres victorias y paga 24 fichas una vez.

## Hábitats recuperados

- **Articuno** conserva una ribera templada entre el bosque de alerces y el deshielo. En el antiguo invernadero la nieve atraviesa la techumbre de vidrio. En la Cueva de los Ecos, Zubat se refugia bajo el hielo y el cuarzo.
- **Zapdos** recibe a Turtwig y Dreepy en el Lago de la Lluvia y a Lotad en la Marisma del Junco. Los remolinos se ajustaron a esa distribución. Los canales del molino sostienen el huerto. Joltik coloniza la Sima de la Seda.
- **Moltres** conserva agua dulce en los oasis, la acequia y el borde de la laguna. Psyduck ocupa el coto de la laguna. Dwebble aprovecha las lajas de arenisca del Abrigo de los Caparazones. Los bancales de sal y los afloramientos de basalto mantienen abierta la vista entre bosquetes.

Las capas de clima y relieve se mezclan cerca de las divisorias. El río, las crestas y los collados son transitables. El atlas solo dibuja los límites de registro del HUD cuando seleccionas **Fronteras**. Los turnos de aparición y los recursos renovables modelan la actividad local. Las especies carecen de una simulación de reproducción o de depredación autónoma.

## Referencias de diseño

- [WorldPainter, terrenos y capas](https://www.worldpainter.net/trac/wiki/Manual/Paints) y [objetos personalizados](https://www.worldpainter.net/trac/wiki/CustomObjects). El generador propio combina máscaras de pendiente, sustrato, altura y densidad de copa. Reserva el espacio de las entradas, los nodos y las zonas de aparición antes de añadir vegetación y afloramientos. No requiere instalar WorldPainter.
- [Wynncraft, Rekindled World](https://forums.wynncraft.com/threads/2-1-rekindled-world-changelog.316880/). La revisión enlaza identidad visual, puntos de interés y actividades. En el atlas se puede pasar del contorno de un subbioma a los recursos de sus parajes y de ahí a las recetas.

- [Wynncraft, descubrimientos](https://wynncraft.wiki.gg/wiki/Secret_discoveries) y [guía de la comunidad](https://forums.wynncraft.com/threads/returning-players-read-this-what-has-changed-updated.250419/). Se separó el descubrimiento por presencia del secreto que requiere una acción. El diario premia explorar sin convertir cada cruce en una fuente repetible de fichas.
- [Areas](https://modrinth.com/project/areas) y [Area Hints](https://modrinth.com/mod/area-hints). Se adaptó la idea del aviso contextual con controles por jugador. ORIGINS usa títulos, marcadores y puntuaciones de Minecraft. No se instalan esos mods.
- [Guild Wars 2, Maguuma](https://www.guildwars2.com/en/news/gameplay-features-making-the-most-of-maguuma/) y [World of Warcraft, diseño de niveles](https://worldofwarcraft.blizzard.com/es-mx/news/16595426/artcraft-dise%C3%B1o-de-niveles-parte-4). El relieve y la silueta anticipan qué se puede hacer. La cámara bajo el pozo exige descender y la rueda de un batán señala su entrada desde lejos.
- [Albion Online, biomas y materiales](https://albiononline.com/news/guide-world-albion). Los materiales adicionales de las áreas nuevas responden a la geología y la vegetación, conservando la autonomía básica de los tres reinos.
- [World of Warcraft, Boralus](https://worldofwarcraft.blizzard.com/es-mx/news/21952595). El asentamiento agrupa servicios que se vuelven a usar. El circuito de regreso, entrega y fabricación funciona con una sola sabia y las obras comunitarias.

La distribución, distancias, cifras, arquitectura y relatos son decisiones de diseño de esta alfa. Falta calibrar la presión de los cotos y el tiempo de viaje con grupos reales.
