# ORIGINS | Signature art pilot

Tres piezas de Stage II v0.22, sin cambios al combate, balance, drops, inventario ni mapa. Arte de inventario y modelo original para una prueba visual con Java Edition 1.21.1. El sistema de afinidad/equipamiento y las recetas se integran aparte.

| Pieza | Vínculo | ID | Plantilla Minecraft | CustomModelData |
|---|---|---|---|---:|
| Stonefist Gauntlets | Geodude | stonefist_gauntlets | iron_ingot | 423200 |
| Boulder Mace | Geodude | boulder_mace | iron_axe | 423201 |
| Windfeather Bow | Pidgey | windfeather_bow | bow | 423202 |

## Archivos

- [Lámina](ORIGINS-Signature-Preview.png): dos ángulos de la geometría exportada con referencia de un bloque (16 unidades), sprite 32×32 nativo y vista reducida a 16px. No es captura de Minecraft ni de Blockbench.
- [Galería HTML](ORIGINS-Signature-Gallery.html): autocontenida; abrir en Edge o Chrome, seleccionar pieza y tensado, arrastrar para rotar. Con foco en el modelo, también funcionan las flechas y el botón de restablecer.
- [Proyectos Blockbench + PNG](ORIGINS-Signature-Blockbench.zip): seis archivos Java Block/Item editables; cubos nombrados y organizados por componentes, atlas RGBA de 64×64 enlazado internamente y copia del atlas incluida. Abra cada .bbmodel con **File → Open Model**. No se necesita asignar las texturas manualmente. El arco tiene reposo y tres modelos de tensado por separado.
- [Overlay de recursos](ORIGINS-Signature-Art-Overlay.zip): modelo sólido 3D para cada ID, con poses en primera y tercera persona, variantes de arco y sprites PNG de edición. Según las limitaciones de Java 1.21.1, en la misma capa se muestra el sólido en la GUI; los sprites están disponibles como PNG y en el visor, no sustituyen automáticamente ese sólido.

## Prueba en Minecraft

1. **Opción de un solo archivo:** active ORIGINS-Models-Signature.zip, generado con el paso opcional de abajo. Sustituye al Models base y al overlay, no se activa junto a ellos. Como alternativa, active primero el pack base de ORIGINS del mismo checkout y encima la capa Signature. El archivo de predicados del arco se comparte con Loom; no se puede apilar sobre otro pack que sustituya los mismos predicados sin fusionarlos.
2. En un mundo de prueba con permisos, conceda un elemento para previsualizar (estos stacks no representan un vínculo funcional):
   - /give @s minecraft:iron_ingot[minecraft:custom_model_data=423200]
   - /give @s minecraft:iron_axe[minecraft:custom_model_data=423201]
   - /give @s minecraft:bow[minecraft:custom_model_data=423202]
3. Revise GUI, primera y tercera persona, mano izquierda y las tres etapas de tensado. Los guantes se representan como par en un ítem y no añaden otro item o ataque. El overlay de un cliente no modifica el comportamiento del servidor.

## Reproducción

Desde la raíz, con Pillow instalado:

    python3 tools/models.py
    python3 tools/signature_art.py
    python3 tools/signature_art.py --verify-only

Para el pack completo, sin sustituir el ZIP original:

    python3 tools/signature_art.py --merge-base
    python3 tools/signature_art.py --verify-only --merge-base

Se escribe build/ORIGINS-Models-Signature.zip. Retiene pack.mcmeta y todos los demás archivos del pack base salvo los tres puntos de entrada de modelo que el overlay reemplaza; también conserva las reglas para otros CustomModelData, incluidas las de Loom y vanilla. La salida es determinista para las mismas entradas. No es una certificación de calidad artística final: todavía deben mejorarse materiales y siluetas a partir de feedback visual y medirse el encuadre dentro del juego.

Para la prueba offline de interacciones del visor, con Node y @napi-rs/canvas disponible:

    node tools/test_signature_gallery.cjs build

La prueba repinta las seis poses reales, cambia selectores, comprueba órbita por teclado y ratón, restablecimiento y genera una lámina sin depender de red. El verificador comprueba ZIPs, resolución y canal alfa, UV y texturas incrustadas, nombres/grupos, transformaciones y coexistencia del arco con los predicados anteriores. Aún falta una sesión con los clientes reales Minecraft/Blockbench. La apertura en el Blockbench web no se intentó con archivos del proyecto por privacidad.

## Dirección visual

- **Stonefist Gauntlets:** placas estratificadas y puente de bronce. Evitar puño de disfraz.
- **Boulder Mace:** roca recortada en planos y abrazadera asimétrica; asta separada visualmente.
- **Windfeather Bow:** laminaciones de madera, pálido remate en punta y cuerda que varía con el tensado. No usa alas ni cabeza de Pokémon como adorno.

La geometría y el pixel art son originales. Referencias de identidad de especie: [Geodude](https://in.portal-pokemon.com/pokedex/0074/), [Pidgey](https://in.portal-pokemon.com/pokedex/0016/). No se redistribuyen logos, imágenes oficiales ni texturas externas.
