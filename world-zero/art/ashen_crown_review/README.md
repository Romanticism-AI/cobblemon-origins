# Ashen Crown: comparación de geometría Anvil
No es una captura de Minecraft. Ambos pares salen de los bloques sólidos reales
de los dos archivos fuente, con una cámara idéntica por par. No se añaden bloques
de terreno, un plano de suelo ni decoración; el fondo mate sólo separa el
vacío del recorte de la geometría. No se usan texturas oficiales. Paletas y
texturas pixeladas originales; iluminación deliberadamente constante para que
los cambios del volumen y las sombras se comparen entre los dos estados.

Fuente: stage20-inner.zip (Anvil de la prueba privada alojada, ver SHA en
`extract.py`) frente a Geometry.zip (candidato Ashen colapso, SHA allí
también). El recorte común comprende x=48..147 y z=2096..2191, y toda la
altura moderna de Minecraft. El extractor lee ambos archivos
independientemente y comprueba que la diferencia coincide con los 2658
bloques adicionales de la escultura, sin reemplazos. El estudio no representa
la iluminación de Minecraft, los shaders de materiales, visibilidad desde
los ojos de un jugador ni una aprobación artística del mapa.

Reproducir con un checkout ORIGINS que contiene `moltres/ashen_crown_collapse.py`,
ambos ZIP originales (no incluidos), Blender 4.3 y Python con Pillow:
```
mkdir -p OUTPUT
python extract.py CHECKOUT STAGE20_INNER.zip GEOMETRY.zip OUTPUT/voxels.json
blender -b -t 4 --python studio.py -- OUTPUT
python review.py OUTPUT
```

`Comparison-Proof.json` registra los hashes de los archivos fuente y de los
renderizados originales. Versiones distintas de Blender o bibliotecas de
imagen pueden producir otros bytes aunque la geometría extraída coincida.
`studio.py -- OUTPUT --quick` permite pruebas de encuadre a 510×310; omita
`--quick` al generar los cuatro paneles finales de 1080×650. La lámina usa
tipografías del sistema DejaVu Sans (incluidas habitualmente en Linux).
