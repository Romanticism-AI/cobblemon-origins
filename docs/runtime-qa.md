# Puerta de aceptación: Alpha I, primer corte jugable

## 1. Inspección reproducible del datapack

Desde la raíz de una copia del branch de runtime:

```sh
python3 -m pip install -r tools/requirements.txt
python3 tools/server.py
python3 tests/runtime_alpha.py
```

Para usar un paquete empaquetado, pasa `--pack ruta/ORIGINS-Data.zip --source ruta/al/checkout`. La prueba lee el ZIP generado, no una simulación del generador. Comprueba los ganchos load/tick, el comando de jugador, estudio y pacto, las seis clases y sus IDs, los handlers de las cuatro preevoluciones, ausencia del camino de evolución, la curva 1–10 y las nueve puertas de mazmorra. No confunde una habilidad de primer impacto con un AoE. `--require-uncapped-area` activa una puerta adicional para el catálogo completo; no la omitas al certificar la integración de Stage II.

En el primer prototipo, `--allow-deferred-roster --require-pidgey-action` comprueba el pacto raíz, la migración y Quick Attack (barrido de 4 bloques por pasos de 0,25, anchura 1,2, anticipación 0,25 s, 8 s de recarga base), sin exigir todavía los cuatro hábitats raíz ni Guardian. No uses este modo para aceptar Alpha I completa.

Para el branch de integración de Pidgey, añade `--require-pidgey-kit --models build/ORIGINS-Signature-Art-Overlay.zip`; confirma receta accesible desde el menú, requisito de estudio, arco con modelo 423202, recurso referenciado y sin anunciar Wind Barrage prematuramente. El overlay va encima del pack base; si las capas se fusionan, pasa en su lugar el ZIP fusionado.

Límite: este guard no ejecuta el motor de comandos de Minecraft. Sus rutas de pacto descubiertas son los handlers con una escritura directa o a un paso, no una certificación de cobertura de las 90 especies, fauna en el mundo, colisiones, clientes o rendimiento.

## 2. Prueba manual de cliente real, con pack publicado

Usa dos copias desechables en la instalación dedicada documentada; copia nueva para el recorrido limpio, copia de respaldo para migración. Activa el pack exterior o el pack incluido en el mundo y usa dos clientes Fabric/Cobblemon compatibles, con los mismos mods y en modo aventura. No hagas la prueba sobre la partida principal. No cambies niveles manualmente durante el recorrido limpio.

| Caso | Pasos por la entrada documentada | Aceptación |
|---|---|---|
| Rito | Como jugador nuevo, `/trigger origins`; inspecciona los tres grupos de reino; elige Guardian y vuelve al menú. | Cada reino ofrece 6 clases; la selección pronostica correctamente Lv 1 y no deja rehacer rito. Perfiles antiguos mantienen su clase numérica. |
| Estudio / pacto | Acércate a un espécimen de hábitat. Usa `/trigger origins set 2`; intenta pactar con `/trigger origins set 3` antes y después de la primera actividad de progreso. | Estudio en alcance, pacto se niega antes de Lv 2, raíz compatible admite pacto; sin duplicar UUID ni obviar reglas de reino/afinidad. |
| Tres controles negativos | Repite con forma posterior, ejemplar de pesca/rastreo no pactable y ejemplar ya vinculado. | Si el contexto permite estudio, estudiar no altera vínculo; pactar no asigna el espécimen. El dueño original no se ve afectado. Repetir con el segundo cliente simultáneo. |
| Raíces recuperadas | Busca Igglybuff, Cleffa, Pichu y Happiny en sus hábitats reales; repite tras regeneración. | Aparecen y se pueden estudiar; personaje compatible puede pactar con cada uno, incluso tras reinicio. Guardar especie, coordenadas y build. |
| Sin evolución | Tras pactar, prueba el comando histórico `/trigger origins set 73`; compara equipo, XP, vínculo, inventario y compañero. | No cambia especie ni consume material. No hay enlace de evolución en menú, guías ni atlas del paquete. |
| Migración | Arranca copia de una partida anterior con una evolución vinculada y otra con vínculo raíz. Registra puntuaciones/UUID antes y después; reinicia dos veces. | Evolucionado pierde únicamente el vínculo inválido si esa es la política aplicada; raíz compatible, estudio, clase, progreso y equipo se conservan; la limpieza no se repite. |
| Niveles 3, 6, 10 | Completa actividades reales; intenta cada desafío por debajo del nivel, luego en nivel con cero, uno y dos resonadores. Activa el segundo antes del primero como control negativo. Usa `/trigger origins set 84`. | Respeta reino, progresión y orden 3→6→10. Dos clientes no permiten saltar sellos ni dar premio fuera de recinto. Completa 45 acciones y contrasta el altar final: primera ofrenda 24 fichas, segundo intento no duplica. |
| Habilidad real | Con modo barra activo, compara `/trigger origins set 45` con agacharse y elegir la quinta ranura. Prueba fallo sin vínculo, enfriamiento, ataque a través de muro, blanco raíz/aliado y enemigo real según la habilidad. | Entradas equivalentes. Sin daño a dueño/aliados, teletransporte a través de paredes ni recarga duplicada. Mide el efecto visible y el estado después de morir/reconectar. |
| AoE | En recinto de prueba, prepara 3, 8 y 20 blancos elegibles; añade uno detrás de un muro y uno fuera de la forma. Prueba normal, élite y jefe. | Todos los elegibles reciben el pulso previsto una vez. Ningún límite arbitrario ni CC duro en oportunidades guionadas. No confundir límite de objetivo explícito con área. |

Guarda por caso: SHA, versión de Java/Fabric/Cobblemon, resultado, nombre de la cuenta de prueba (no credenciales), hora, log y vídeo/captura mínima cuando aparezca un fallo visual. Separa cualquier verificación con comandos de operador del recorrido limpio. Un ZIP que compila es evidencia estructural, no una Alpha aprobada para jugadores.
