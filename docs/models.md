# Armería de ORIGINS 0.4

## Instalación y uso

1. Guarda una copia de tu mundo antes de actualizar. Sustituye el JAR anterior por `origins.jar` en `mods/` del servidor dedicado Fabric 1.21.1. El formato de progreso pasa a la versión 3.
2. En el cliente, abre Opciones → Paquetes de recursos → Abrir carpeta. Copia `ORIGINS-Models.zip` sin descomprimir y actívalo con prioridad suficiente. El JAR de servidor por sí solo deja los objetos con su aspecto base y pueden faltar texturas de armadura. Todos los participantes necesitan el paquete para ver las piezas.
3. Usa `/origins ver Charizard` o `/origins ver Luxray`. El servidor envía una vista giratoria privada de ocho segundos. Hazlo mirando hacia una zona despejada. `/origins cerrar` termina la vista. El comando sin especie muestra tu pieza de vínculo forjada, aunque esté guardada.
4. Para obtener el objeto físico consulta `/origins equipo Luxray`, estudia la familia y usa `/origins fabricar Luxray`. Solo los objetos recién fabricados reciben los modelos de esta versión. La vista previa no entrega objetos. El equipo ordinario se puede intercambiar. El equipo de vínculo es un registro persistente y no ocupa ranuras de inventario. `/origins equipar` activa sus efectos.
5. Abre `ORIGINS-Galeria.html` sin conexión para girar, acercar y comparar las etapas. La galería representa los cubos y colores base de cada pieza sin iluminación de Minecraft. El atlas de vínculos permite simular habilidades, atributos y límites. Para editar una pieza descomprime `ORIGINS-Blockbench.zip` y abre el proyecto .bbmodel correspondiente a su familia y etapa. El ZIP de edición no se instala en el juego.

## Cobertura visual y límites

Los 227 diseños originales representan una pieza icónica por especie. Hay 153 objetos de mano, incluidos 26 escudos, y 74 prendas. Las piezas usan siluetas por tipo, paletas por etapa, relieves y detalles propios de la familia. Se incluyen las variantes de carga del arco, la ballesta y el bloqueo del escudo. Los modelos no contienen mallas ni texturas extraídas de Cobblemon.

La geometría 3D aparece en la vista de objeto, la mano y el inventario. Al vestir una pieza se utiliza la forma de la armadura de Minecraft con una textura de adorno individual. Las capas y guanteletes ocupan el pecho. Los volúmenes externos, como aletas y hombreras, no sobresalen del cuerpo al equipar. Los objetos mantienen el comportamiento de su base vanilla. Una varita o una daga no adquiere por sí sola una mecánica de combate nueva.

La versión usa CustomModelData del intervalo 421000–421999 con rutas de modelos de Minecraft 1.21.1. Otros paquetes que sustituyan los mismos archivos de objetos pueden requerir combinar sus listas de predicados. No cambies la columna `series` de las familias existentes en [art.tsv](../content/art.tsv). Los números de modelo se calculan con la serie y la etapa. El JAR contiene los patrones de adorno. El ZIP contiene las texturas, la declaración de atlas y las geometrías.

## Pruebas

Desde la raíz ejecuta los comandos del README. El compilador verifica geometrías únicas sin usar el color como diferencia. Los controles de exportación recorren las referencias y las variantes de uso, comprueban los UV y la conexión de los cubos y comparan las posiciones del modelo de juego con las del archivo de edición. Las botas y guanteletes se comprueban en dos grupos. Fabric prueba el registro de adornos, los identificadores, la fabricación y el envío de la vista privada.

Queda pendiente verificar el renderizado real con dos clientes de Cobblemon, ambas manos, escudos al bloquear, carga de proyectiles, armadura puesta y compatibilidad con otros paquetes. También queda pendiente abrir los proyectos en Blockbench para confirmar su presentación en el editor.
