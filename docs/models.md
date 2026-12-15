# La armería de las Tres Coronas

El punto de partida de cada diseño es la función que ya cumple su material en la especie. Una placa desvía impactos, un flotador sostiene y una membrana frena una caída. La clase del personaje se elige por separado. Las formas evolutivas comparten el estudio y cada una conserva su propio material.

| Origen | Pieza | Propiedad que se conserva | Ficha en el taller |
|---|---|---|---:|
| Sneasel | Garfio de cornisa | Curvatura de la garra para ganar altura al saltar | 321 |
| Buizel | Botas de vadeo | Un flotador en cada tobillo para atravesar corrientes | 322 |
| Blastoise | Rompeolas | Caparazón abombado con placas separadas, borde marfil y agarre interior | 323 |
| Chandelure | Farol de vigilia | Fuego espectral visible a través de la jaula para revelar fauna | 324 |
| Magnemite | Aguja de veta | Polos del imán para localizar mineral disponible | 325 |
| Roselia | Cayado de savia | Dos cálices con tallo común para regenerar al grupo | 326 |
| Galvantula | Arco de urdimbre | Seda conductora entre nudos aislantes para ralentizar | 327 |
| Ampharos | Anillo del faro | Luz del orbe caudal para ver en la oscuridad | 328 |
| Sandshrew | Coselete de duna | Escamas solapadas para proteger con salud baja | 329 |
| Axew | Segur de muda | Curva del colmillo desprendido y encaje verde | 330 |
| Vulpix | Guardabrasa | Mechones en espiral que absorben el calor | 331 |
| Charizard | Manto de las térmicas | Paños de membrana y nervaduras que frenan la caída al agacharse | 332 |

## Inspección

Abre **ORIGINS-Galeria.html** sin conexión. Selecciona una pieza y utiliza el ratón, el dedo o las flechas para girarla. En el escudo revisa la concavidad y la empuñadura del reverso. Con el arco, pulsa Tensar y avanza hasta Soltar para comparar la curvatura y el recorrido de la cuerda. Los botones de vista cambian el ángulo de inspección. La iluminación del visor es una aproximación.

El mundo incluye el estilo de inventario plano. Para probar los modelos volumétricos utiliza el paquete completo **ORIGINS-3D.zip** según las instrucciones de instalación. En ambos paquetes el patrón puesto de cada prenda es una textura de 128 × 64 sobre la base de Minecraft. Las vistas de frente y espalda de la galería enseñan la capa de color aislada.

## Flujo de edición

1. Los materiales, profesiones, requisitos, descripciones y beneficios se definen en `content/equipment.tsv`. El primer número de `parts` es la cantidad del material de especie. Después aparecen pares de identificador y cantidad de componente. El orden fija los identificadores del modelo y del menú.
2. En `tools/carve.mjs` cada pieza tiene volúmenes propios sobre una cuadrícula común. La superficie frontal da el color de cada píxel del inventario. Un contorno de un píxel sobre transparencia conserva la silueta. Las piezas de material común comparten una escala de color. El compilador agrupa celdas contiguas en prismas.
3. `tools/parts.mjs` y `tools/forge.mjs` definen las partes anatómicas y los componentes del taller. `tools/models.py` exporta los dos estilos de paquete, los patrones de armadura y los doce archivos de Blockbench con sus texturas incrustadas. Los proyectos de Blockbench corresponden al reposo y son exportaciones editables. Cambiarlos a mano no actualiza el generador.
4. `tools/check_models.py` reconstruye la proyección de los prismas empaquetados y comprueba sus colores contra el PNG. También detecta intersecciones de celdas, elementos sueltos, estados de uso ausentes y discrepancias con los archivos del editor. Las dos botas se validan como piezas separadas.
5. `tools/commissions.py` administra el catálogo, la práctica del oficio, la sintonía y los efectos. Las fichas y tablas se generan desde las mismas recetas que utiliza el servidor. `tools/check_data.py` comprueba el enlace entre los registros y las funciones del datapack.

## Comprobación visual pendiente en el cliente

La galería permite comparar escala y forma en un visor ortográfico. Antes de distribuir la alfa a jugadores, revisa en un cliente Java 1.21.1 las posiciones de mano izquierda y derecha, el bloqueo del escudo, la cuerda del arco, el color del cuero al equiparlo y el recorte del inventario con distintas escalas de interfaz.
