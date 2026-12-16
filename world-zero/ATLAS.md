# Atlas de las Tres Alas · inspección de World Zero
[Descarga el atlas y el recorrido](preview/ORIGINS-Quebrada-Ciega-Revision.zip), extrae ambos HTML en la misma carpeta y abre el atlas en el navegador. No requiere Minecraft, servidor ni red. El enlace del atlas abre la vista a pie del mismo paquete.

- **Quebrada Ciega**: terreno y techo visible calculados desde los bloques de la muestra real, 144 × 128. Norte, escala, coordenadas del cursor, relieve, minimapa, navegación por ratón/teclado/tacto y capas. Al seleccionar un sitio, Y es la referencia de suelo/pies, no la altura del techo.
- **Plan de los reinos**: nueve hitos de diseño, no terreno disponible. No tiene escala ni coordenadas. No sugiere que las tres regiones estén construidas o que la muestra tenga una facción definitiva.
- **Propuestas**: la geometría existente y las interacciones del navegador no equivalen a recursos extraíbles, mobs ni mazmorras de producción. Las localizaciones candidatas del manifiesto solo aparecen junto con su capa y la opción Propuestas. El código no usa los datos del mapa anterior.

## Reproducir desde un checkout nuevo

```sh
python3 world-zero/build_review_bundle.py
CHROMIUM=chromium node world-zero/test_atlas.mjs world-zero/build/ORIGINS-Atlas.html world-zero/build
CHROMIUM=chromium node world-zero/test_encounter.mjs world-zero/build/ORIGINS-Quebrada-Ciega-Encuentro.html world-zero/build
```

La fuente que se muestra en el atlas es el SHA-256 del JSON de geometría y contenido, no una captura ni el commit anterior. Solo se guarda un ZIP de distribución en el árbol activo; ambos HTML se regeneran desde sus fuentes.
