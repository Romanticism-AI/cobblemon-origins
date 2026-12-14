# Armería 0.7

La galería interactiva permite filtrar por especie, pieza y rol, girar la vista, cambiar de categoría y comparar evoluciones. La exportación de Blockbench se organiza por familia y etapa. Abre los archivos .bbmodel para editar las geometrías. Ninguno de estos dos recursos se instala en Minecraft.

Cada una de las 227 especies tiene un arma, una armadura y un talismán. Hay 26 escudos adicionales. Las piezas comparten la paleta y el emblema de su familia y cambian con la etapa. Se generan 707 modelos y 891 estados contando el uso de arco, ballesta y escudo. Las geometrías son originales.

El paquete de recursos controla los modelos en mano, inventario y suelo. Al vestir las piezas se emplean 227 patrones de adorno sobre el cuerpo de armadura de Minecraft. Las capas y guanteletes usan la ranura del pecho. Las hombreras y demás volúmenes externos del modelo de inventario no sobresalen en el cuerpo. Los objetos emplean la mecánica de su material base.

El datapack registra los patrones y crea los objetos con identificadores CustomModelData en el intervalo 421000–423999. Conserva la columna series de art.tsv. Si usas otros paquetes que modifican esos objetos, revisa el orden de sus predicados.

Los controles automáticos verifican la continuidad de los sólidos, los estados de uso, el enrutamiento de modelos, las texturas y la correspondencia geométrica con Blockbench. La galería se probó con navegador de escritorio y ancho móvil. Falta validar el renderizado en un cliente gráfico y abrir los proyectos en el editor.

## Objetos con sprite

Los 227 materiales especiales, 681 accesorios y 56 recursos, derivados y productos de taller se dibujan en lienzos de 24 × 24 píxeles con fondo transparente. Se generan con una silueta, la paleta de la familia y marcas del grado. El paquete aplica los modelos `item/generated` a `echo_shard` mediante CustomModelData. El atlas usa los mismos PNG. Los archivos se encuentran en `assets/origins_rpg/textures/item/sprite/` dentro de ORIGINS-Models.zip. Los objetos con sprite se editan por separado de los 707 proyectos 3D.
