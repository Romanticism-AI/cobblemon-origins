# Pruebas del mapa 0.13

## Alcance

La rama de partida fue `work/server-alpha` en `a6810c9`. El generador escribe un mundo nuevo para Minecraft Java 1.21.1. La partida distribuida está libre de datos de jugador. El servidor de pruebas recibió una copia independiente.

## Comprobaciones reproducibles

Desde la raíz, ejecuta la secuencia de generación de la guía. Las comprobaciones de Python requieren que las aserciones estén habilitadas.

| Comprobación | Resultado |
|---|---|
| Catálogo y datapack | 4.470 funciones. Nueve guardianes de familias locales, niveles 3, 6 y 10, orden de activación y requisitos para la recompensa de grupo. |
| Puntos de campo | 123 lugares regionales, 302 puntos de fauna y 531 nodos en coordenadas distintas. Los tres reinos cubren 35, 39 y 32 familias, con familias compartidas. |
| Acceso | 950.507 posiciones alcanzables en el modelo de corredores. Ningún destino sin aproximación. El algoritmo busca desde Tres Alas con dos bloques de altura libre y pasos de hasta un bloque. Se comprueba el centro exacto de altares, arenas y resonadores. |
| Bloques | Los 302 puntos de fauna y 123 lugares tienen suelo y dos bloques libres. Los 531 nodos tienen el material esperado o agua de pesca. Los tres miradores conservan libre su coordenada central. |
| Atlas | 145 secciones extraídas del guardado. Los filtros de altares, alfas y cotos muestran 3, 9 y 30 entradas. La ruta contiene nueve paradas por reino. |
| Servidor local | Se probaron tres personajes, uno por reino, en una instancia Fabric con Cobblemon. Cada personaje aceptó y canceló el primer contrato, activó seis resonadores y desafió a los tres alfas en orden. |

## Cómo repetir la prueba de campaña

1. Crea una partida de prueba y elige una clase y un reino. Lleva al personaje al coto inicial. Acepta un contrato con `/trigger origins set 131`. Para probar la cancelación usa `/trigger origins set 135`.
2. Al alcanzar el nivel 3 ve a la mina. Pasa por la segunda luz antes de la primera. La segunda debe seguir pendiente. Regresa a la primera, recorre ambas y usa `/trigger origins set 84` en la cámara. Comprueba que haya un solo alfa.
3. Tras la victoria, consulta el siguiente rumbo en el altar. Repite la prueba en la ruina a nivel 6 y en el santuario a nivel 10. Verifica una, dos y tres victorias en la guía de Eira.
4. Usa dos veces `/trigger origins set 187` en el altar regional. El saldo debe subir solo 24 fichas. Los tres personajes del ensayo pasaron de 36 a 60.

El ensayo automatizado utilizó posicionamiento y niveles de prueba. Las derrotas se forzaron desde consola con crédito al personaje para verificar los eventos. Se comprobó la invocación de los nueve guardianes, sus avisos y pulsos, y el incremento de victorias sin editar su contador. El cliente de protocolo no interpretó uno de los paquetes de recetas del mod. Las comprobaciones de juego se leyeron desde el servidor. Falta medir tiempos, dificultad y rendimiento con grupos humanos en un cliente gráfico. El atlas se probó por separado en Chromium.
