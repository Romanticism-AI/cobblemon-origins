# Quebrada Ciega · La galería del contrapeso

**Construido y comprobable en el visor.** Candidato a un tramo de nivel 1–3 dentro de la cuenca de autoría. Usa exactamente la geometría de World Zero, sin modificar el terreno, generar enemigos, añadir una llave, trasladar al jugador ni tomar componentes de la 0.15. No es una mazmorra de combate acabada.

| Paso | Lugar | Lo que ocurre |
|---|---|---|
| Enseñar | Medidor de crecidas, x84/y58/z41 | La guardia pide observar las antiguas bandas de humedad. El medidor explica por qué la marca seca y la repisa lateral sirven de resguardo. |
| Aplicar | Primer giro, x97/y58/z43 | El jugador acciona el ensayo en el punto seco. No se puede adelantar accionando el contrapeso. |
| Presión | Repisa lateral, x99/y58/z45 | El aviso da 8 s para apartarse del eje. Hay que permanecer el último segundo en la repisa; si se falla, se repite el ensayo local, sin daño, pérdida de inventario ni teletransporte. La crecida del prototipo se representa con avisos y no es fluido dinámico. |
| Regreso | Contrapeso x101/y58/z42; pasarela río abajo x51–76/z74–76 | La pasarela baja físicamente como parte del mismo mapa. El parte solo se cierra tras pasar sobre los tramos este, centro y oeste, en ese orden, y volver a la guardia. No se exige escoger una de las dos rutas anteriores ni reunir materiales. |

Las alturas de la tabla son de pies del jugador. El refugio desemboca en el mismo cruce de sendas; alto y bajo son opciones del territorio, no escondites para llaves. La repisa corresponde a una cavidad saneada al costado del canal, no es un marcador en medio de un pasillo. Tallar una leyenda de marca seca y comprobar la lectura con luz de Minecraft quedan como parte del pase artístico, no se simulan como hechos aquí.

### Estado y multijugador

- En el visor, el avance es personal y se guarda en esa pestaña cuando el navegador admite `sessionStorage`. Recargar lleva al refugio y reconstituye la pasarela si ya se soltó. Un pulso a medio camino vuelve a «Ensayar»; no se almacena un temporizador que se pueda eludir cerrando la página.
- Completar la prueba registra el parte una vez. No da moneda, XP, llaves, botín ni ventaja de combate.
- En Minecraft **pendiente**: estado persistente personal de enseñanza, preparación y crédito; estado físico compartido e idempotente de una sola pasarela por mundo. Que el primer grupo abra la pasarela no completa el parte de jugadores que lleguen después. Ningún jugador puede volver a cerrar la pasarela bajo otros. No se comparte el temporizador ni la resolución de una prueba personal. No hay código Java/Fabric que implemente este contrato.
- Para el atlas, `world-zero/encounter/quebrada.json` distingue `browser_playable` de `planned_not_implemented`. No marcar una caza, enemigo ni aparición de Minecraft como ya colocados por este trabajo.

### Reproducir

```sh
python3 world-zero/test_world.py
python3 world-zero/build_encounter.py
CHROMIUM=chromium node world-zero/test_encounter.mjs world-zero/build/ORIGINS-Quebrada-Ciega-Encuentro.html world-zero/build
```

El HTML es autocontenido y funciona sin red. La prueba manda teclado real, recorre celdas usando la locomoción con colisión, comprueba que el contrapeso no abre antes de tiempo, espera los pulsos sin simular el reloj, recarga el archivo para verificar la pasarela y solo entonces permite cerrar el parte. No sustituye la evaluación visual ni un pase con dos clientes de Minecraft.

