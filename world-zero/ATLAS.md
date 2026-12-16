# Atlas de las Tres Alas · inspección de World Zero
<a href="preview/ORIGINS-Atlas.html">Abrir o descargar el HTML autónomo</a>. En GitHub usa el botón de descarga del archivo HTML. Una vez guardado, ábrelo en el navegador. No requiere Minecraft, servidor ni red. El modo a pie sigue siendo otro archivo y no se modifica.

- **Quebrada Ciega**: terreno y techo visible calculados desde los bloques de la muestra real, 144 × 128. Norte, escala, coordenadas del cursor, relieve, minimapa, navegación por ratón/teclado/tacto y capas. Al seleccionar un sitio, Y es la referencia de suelo/pies, no la altura del techo.
- **Plan de los reinos**: nueve hitos de diseño, no terreno disponible. No tiene escala ni coordenadas. No sugiere que las tres regiones estén construidas o que la muestra tenga una facción definitiva.
- **Propuestas**: la geometría existente y las interacciones del navegador no equivalen a recursos extraíbles, mobs ni mazmorras de producción. Las localizaciones candidatas del manifiesto solo aparecen junto con su capa y la opción Propuestas. El código no usa los datos del mapa anterior.

## Reproducir desde un checkout nuevo

Construir desde el `world.py` de la rama integrada, no desde una captura ni desde la versión anterior del atlas:
```sh
python3 world-zero/world.py /tmp/origins-geometry
python3 world-zero/build_atlas.py \
  --geometry /tmp/origins-geometry/Quebrada-Ciega.json \
  --content world-zero/content/Quebrada-Ciega.json \
  --source-ref "$(git rev-parse HEAD)"
CHROMIUM=chromium node world-zero/test_atlas.mjs world-zero/preview/ORIGINS-Atlas.html /tmp/origins-geometry
```
Omitir `--content` si no existe ese manifiesto en el checkout o si el exportador ya lo incluyó en su JSON. El preview de la rama se contrastó con terreno exacto de `60be45099c46cc8125f817427e84147ce931d777` y contenido candidato de `1037901c9e2cea8fc18aefdc9f6c4416efcd405c`. Cuando se fusionen nuevas formas, volver a generar y repetir la prueba para que la etiqueta Fuente coincida con la nueva geometría.
