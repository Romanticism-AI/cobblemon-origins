# Armería 0.10

La galería interactiva permite filtrar por especie, pieza y rol, girar la vista, cambiar de categoría y comparar evoluciones. La exportación de Blockbench se organiza por familia y etapa. Abre los archivos .bbmodel para editar las geometrías. Ninguno de estos dos recursos se instala en Minecraft.

Cada una de las 227 especies tiene un arma, una armadura y un talismán. Hay 26 escudos adicionales. Cada especie tiene un perfil de color, contorno y relieve. Las familias mantienen formas y materiales relacionados. Se generan 707 modelos y 891 estados contando el uso de arco, ballesta y escudo. Las geometrías son originales.

El paquete de recursos controla los modelos en mano, inventario y suelo. Al vestir las piezas se emplean 227 patrones de adorno sobre el cuerpo de armadura de Minecraft. Las capas y guanteletes usan la ranura del pecho. Las hombreras y demás volúmenes externos del modelo de inventario no sobresalen en el cuerpo. Los objetos emplean la mecánica de su material base.

El datapack registra los patrones y crea los objetos con identificadores CustomModelData en el intervalo 421000–423999. Conserva la columna series de art.tsv. Si usas otros paquetes que modifican esos objetos, revisa el orden de sus predicados.

Los controles automáticos verifican la continuidad de los sólidos, los estados de uso, el enrutamiento de modelos, las texturas y la correspondencia geométrica con Blockbench. La galería se probó con navegador de escritorio y ancho móvil. Falta validar el renderizado en un cliente gráfico y abrir los proyectos en el editor.

## Inventario ilustrado

Los 227 materiales propios y 56 recursos, derivados y productos se extraen de láminas originales del proyecto. El atlas de expedición incrusta los mismos PNG transparentes de 64 × 64 que usa el paquete base. Para comprobarlo, busca Squirtle, Wartortle, Oshawott y Dewott y observa respectivamente las placas marrones, el borde alado, la concha y el par de valvas. Los nombres de los materiales toman como referencia [Squirtle Hull](https://wiki.pokexgames.com/Squirtle_Hull) y [NPC Hugh](https://wiki.pokexgames.com/NPC_Hugh_(Itens)). Las ilustraciones son propias de ORIGINS.

En la revisión 0.10 se renovaron los tres materiales de pesca y 38 ilustraciones de drops. Los otros 189 drops conservan su lámina individual de la entrega anterior. Las 707 piezas de la armería se proyectan desde sus volúmenes para generar el sprite. Los 681 accesorios usan volúmenes propios para componer los iconos, sin agregar modelos equipables. El contorno y las superficies del metal se calculan al proyectar cada conjunto de cubos.

### Cómo se construye cada diseño

`content/identity.tsv` define la paleta, la forma de los bordes, la figura central y una nota para cada una de las 227 especies. `tools/heraldry.py` traduce esos rasgos en geometría. `tools/geometry.py` define los cuerpos básicos por tipo de pieza y los cambios estructurales por familia. Las variantes comparten partes, por ejemplo los cuerpos de las túnicas. La prueba de geometría compara las posiciones y dimensiones de los cubos sin utilizar el color como criterio. La diferencia geométrica no garantiza que cada silueta se distinga en una ranura pequeña.

| Familia | Cambio entre etapas |
|---|---|
| Squirtle | El borde marfil de las placas evoluciona hacia aletas y espirales. En Blastoise los conductos se abren al frente y el dorso lleva dos bandas metálicas. |
| Oshawott | Una valva estriada da paso a dos piezas sobre índigo y después a una cresta de nácar. |
| Litwick | La mecha y la cera dan paso a los brazos de un farol y luego a un candelabro de cuatro llamas. |
| Beldum | Tres dedos alrededor del núcleo pasan a dos pinzas y al cruce de metal de Metagross. |
| Shinx | Las orejeras se transforman en mechones y una melena angular. Se conserva la estrella. |

La vista Vestida lee las caras del patrón real de 128 × 64 píxeles. El fondo del maniquí, la iluminación y la postura sirven de referencia. La imagen no reproduce el motor de renderizado de Minecraft. La galería presenta el color base de los cubos con luz simplificada. El paquete aplica además la textura del esmalte.

Los PNG de materiales y joyería están en `assets/origins_rpg/textures/item/sprite/`. Los demás iconos están en `assets/origins_rpg/textures/item/equip/`. Para comparar los dos acabados usa las instrucciones de la guía de instalación. Las 707 geometrías de la galería también se entregan en proyectos editables de Blockbench. El compilador usa Python y Node.js, sin dependencias de compilación para los jugadores.
