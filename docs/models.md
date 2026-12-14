# Armería 0.9

La galería interactiva permite filtrar por especie, pieza y rol, girar la vista, cambiar de categoría y comparar evoluciones. La exportación de Blockbench se organiza por familia y etapa. Abre los archivos .bbmodel para editar las geometrías. Ninguno de estos dos recursos se instala en Minecraft.

Cada una de las 227 especies tiene un arma, una armadura y un talismán. Hay 26 escudos adicionales. Las piezas comparten la paleta y el emblema de su familia y cambian con la etapa. Se generan 707 modelos y 891 estados contando el uso de arco, ballesta y escudo. Las geometrías son originales.

El paquete de recursos controla los modelos en mano, inventario y suelo. Al vestir las piezas se emplean 227 patrones de adorno sobre el cuerpo de armadura de Minecraft. Las capas y guanteletes usan la ranura del pecho. Las hombreras y demás volúmenes externos del modelo de inventario no sobresalen en el cuerpo. Los objetos emplean la mecánica de su material base.

El datapack registra los patrones y crea los objetos con identificadores CustomModelData en el intervalo 421000–423999. Conserva la columna series de art.tsv. Si usas otros paquetes que modifican esos objetos, revisa el orden de sus predicados.

Los controles automáticos verifican la continuidad de los sólidos, los estados de uso, el enrutamiento de modelos, las texturas y la correspondencia geométrica con Blockbench. La galería se probó con navegador de escritorio y ancho móvil. Falta validar el renderizado en un cliente gráfico y abrir los proyectos en el editor.

## Inventario ilustrado

Los 227 materiales propios y 56 recursos, derivados y productos se extraen de láminas originales del proyecto. El atlas de expedición incrusta los mismos PNG transparentes de 64 × 64 que usa el paquete base. Para comprobarlo, busca Squirtle, Wartortle, Oshawott y Dewott y observa respectivamente las placas marrones, el borde alado, la concha y el par de valvas. Los nombres de los materiales toman como referencia [Squirtle Hull](https://wiki.pokexgames.com/Squirtle_Hull) y [NPC Hugh](https://wiki.pokexgames.com/NPC_Hugh_(Itens)). Las ilustraciones son propias de ORIGINS.

Los 681 accesorios y las 707 piezas de la armería se componen a partir de bases ilustradas. La familia y la etapa intervienen en la elección de la base, el tinte del metal y la incrustación del material correspondiente. Hay siluetas compartidas. El control de unicidad distingue los archivos finales, sin medir la diferencia visual entre ellos cuando se reducen al tamaño de una ranura.

- En el paquete principal, `assets/origins_rpg/textures/item/sprite/` contiene materiales y joyería. `textures/item/equip/` contiene el resto del equipo.
- La capa `ORIGINS-Volumen.zip` necesita las texturas del paquete base. Si el servidor impone un paquete de mayor prioridad, prevalecerá el aspecto de ese paquete. La galería y los archivos de Blockbench corresponden a la capa volumétrica.
- Las láminas de origen se conservan en `content/sprites`. El compilador necesita Node.js para componer las piezas. El jugador solo instala el contenido descrito en la guía.
