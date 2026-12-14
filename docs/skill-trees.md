# Roles, atributos y especies

## De la elección al primer combate

Consulta `/origins clases` antes de realizar el rito. El reino condiciona los encuentros locales y la selección secreta. Puedes elegir cualquiera de las cinco clases en cualquier reino. La profesión es independiente. La clase se mantiene al cambiar de compañero.

| Clase | Acción con `/origins rol` | Arquetipos y especialidad |
|---|---|---|
| Warrior | Guardia frontal. Resistencia y daño a hasta cuatro enemigos | Bastión absorbe daño, Vanguardia separa grupos y Berserker gana fuerza y vida |
| Rogue | Incisión. Golpe cercano y velocidad | Sombra da movilidad, Alquimista aplica veneno y control, Duelista permite interrumpir |
| Hunter | Tiro certero. Marca y gana daño desde siete bloques | Vigía revela enemigos, Trampero inmoviliza y Halcón gana altura y distancia |
| Mage | Estallido. Daño al objetivo y a los enemigos que lo rodean | Piromante quema, Criomante controla áreas y Tempestad combina descarga y empuje |
| Priest | Santuario. Curación cercana y regeneración propia | Oráculo limpia estados, Guardián protege y Espinas debilita la ofensiva cercana |

Los efectos adicionales del rol se aplican al usuario o a enemigos hostiles visibles. La curación base de Priest se comparte con jugadores próximos. No se han diseñado efectos ofensivos contra otros jugadores. Los tiempos y valores pertenecen a la alfa.

## Árboles y presupuestos

Abre `/origins arbol` para ver efectos, costes y opciones. Los enlaces del chat ejecutan la compra directamente. Usa `/origins estado` para revisar los puntos libres. Una victoria sobre un monstruo hostil atribuida al jugador da 8 XP humanos y 2,5 puntos porcentuales al vínculo activo. La minería también aporta XP. El nivel humano máximo es 10.

- **Arquetipos.** Recibes un punto en los niveles 3, 6 y 9. Cada punto compra el siguiente efecto de una rama. Puedes profundizar tres veces en una o repartir dos y uno. Ejemplo de compra con `/origins talento rol bastion`.
- **Atributos.** Desde nivel 2 recibes un punto por nivel, hasta nueve. Cada atributo tiene tres rangos. Por ejemplo, `/origins talento atributo potencia`. En nivel 7, con tres rangos en una rama, puedes elegir una maestría gratuita y exclusiva con `/origins talento maestria potencia`.
- **Especie.** Consigues puntos en los niveles 2, 4, 5, 7, 8 y 10. Cada compañero conserva su configuración y solo se aplican los efectos del activo. Los puntos sin gastar de una senda limitada permanecen disponibles para otra especie al cambiar de compañero.

| Atributo | Beneficio por rango | Maestría opcional |
|---|---|---|
| Potencia | +1 al daño o curación base | Impacto suma 2 de potencia y resta 1 bloque de alcance |
| Temple | +1 bloque de radio o alcance | Presencia suma 2 bloques y resta 1 de potencia |
| Agilidad | −0,75 s de espera | Cadencia acorta la espera en 2 s y la duración en 1 s |
| Espíritu | +1 s de duración base | Persistencia suma 3 s de duración y 1 s de espera |

Si dos nodos aportan el mismo efecto, se aplica una vez y la duración base aumenta un segundo por coincidencia. Las duraciones de control breve se calculan como fracciones de ese tiempo. Para redistribuir, usa `/origins reiniciar confirmar`. Cuesta tres minerales y devuelve los puntos de arquetipo, atributos y senda activa. Conservas la técnica aprendida, las esperas, el equipo, los vínculos y las configuraciones en reserva.

## Descubrimiento del vínculo

El rito escoge una de las seis familias locales de la clase y después una etapa de esa familia. El servidor guarda el resultado. El nombre de la especie perfecta no aparece en las sugerencias ni en el atlas. Al alcanzar el 25% con un compañero, su ficha revela exclusivamente el límite de esa especie.

| Límite | Regla |
|---|---|
| 0% | Fauna ordinaria o ninguna coincidencia de rol y afinidad |
| 62% | Coincidencia parcial sin resonancia adicional |
| 94% | Coinciden rol y afinidad, o una coincidencia parcial obtiene resonancia adicional |
| 100% | Solo la especie exacta seleccionada en el rito |

Para coincidencias parciales, una función estable del UUID del jugador y el identificador de la especie mejora aproximadamente una de cada cuatro al 94%. Dos ejemplares de la misma especie tienen el mismo límite para ese personaje. El progreso pertenece al individuo. Reiniciar atributos, cambiar de compañero, recargar el mundo o ampliar el catálogo conserva la asignación.

| Vínculo mínimo | Nodo | Qué cambia |
|---|---|---|
| Pacto | Vista del árbol | Muestra las dos ramas sin desvelar el máximo personal |
| 10% | Técnica familiar | `/origins aprender` desbloquea `/origins tecnica` |
| 25% | Alba I u Ocaso I | Añade un efecto a la acción de clase |
| 50% | Alba II u Ocaso II | Repite la opción elegida para añadir su segundo efecto |
| 62% | Dominio | +1 potencia |
| 94% | Resonancia | +2 s de duración base |
| 100% | Plenitud | Incorpora el primer efecto de la otra senda y reduce la espera en 1 s |

Como ejemplo, un Warrior con Luxray puede elegir **Alba** para detectar enemigos y ganar fuerza o **Ocaso** para añadir absorción y un pulso contra enemigos próximos. Si un Mage recibió afinidad eléctrica, Luxray puede modificar su Estallido sin convertirlo en Warrior. Usa `/origins talento vinculo alba` dos veces a medida que cumplas los requisitos. Continúa con `dominio`, `resonancia` y `plenitud` según lo permita el vínculo. Los modificadores de especie necesitan la pieza familiar activa y consumen un punto de condición por uso del rol. Una pieza guardada o rota deja operativa la acción básica de clase.

## Compañeros y evolución

- `/origins descansar` permite pactar con otra especie. `/origins reserva` enumera los compañeros guardados. `/origins llamar Shinx` intercambia directamente al activo y al indicado. Una misma especie solo puede ocupar un puesto por jugador.
- `/origins evolucionar` comprueba los requisitos. Necesitas la pieza de la etapa siguiente y 25% para la primera evolución o 50% para la segunda. El proceso es independiente de mejorar la pieza. `/origins evolucionar confirmar` conserva el UUID, el equipo y la técnica familiar. Devuelve los puntos de senda para el nuevo árbol y reduce el progreso que exceda el nuevo máximo. Una especie perfecta puede dejar de serlo al evolucionar. La evolución del registro es irreversible.
- Los mundos 0.2 guardaban únicamente la familia de cada pacto. La migración asigna la primera etapa a esos registros y a la antigua familia perfecta, sin repetir el sorteo. Haz una copia del mundo antes de abrirlo con la nueva versión. La versión antigua no interpreta el formato nuevo.
- Para que todas las especies perfectas se puedan alcanzar en un mapa, registra al menos la forma inicial de cada familia vinculable en un reino válido. Las evoluciones no salvajes se consiguen mediante la progresión anterior.

## Equipo ordinario y familiar

Consulta `/origins equipo Luxray`. Interactúa con un ejemplar registrado con la mano vacía para estudiar la familia. Con `/origins fabricar Luxray` puedes crear el objeto ordinario de esa etapa en el inventario. Cada etapa requiere nivel humano 2, 4 o 6 y cuesta 4, 8 o 12 minerales de calidad mínima 1, 2 o 3. Estos objetos usan modelos y comportamiento base de Minecraft con nombre, descripción, identificador propio y tintes de cuero. Los tipos exóticos usan representaciones provisionales. No hay 227 modelos tridimensionales exclusivos.

El equipo de vínculo se mejora con `/origins forjar` y se activa con `/origins equipar`. Se mantiene en el registro del servidor para impedir que un objeto transferido o renombrado conceda técnicas. La fabricación por componentes de profesiones todavía está pendiente.

## Referencias de diseño

- [Wynncraft 2.0](https://wynncraft.com/updates/2.0) inspiró las tres ramas de especialización por clase.
- [SAO World, habilidades](https://saoworld.net/es/wiki/skills) y [comandos](https://saoworld.net/es/wiki/guides/commands) sirvieron como referencia para separar el aprendizaje, el equipamiento y el uso.
- [Pokémon Conquest, vínculos](https://www.serebii.net/conquest/link.shtml) sirvió como referencia para las diferencias de compatibilidad entre especies y el posible cambio al evolucionar. La regla de una única especie perfecta, los umbrales y los costes anteriores son decisiones de ORIGINS.
