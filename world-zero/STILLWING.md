# Stillwing Sanctuary | Articuno

La primera zona de ORIGINS es el santuario del reino elegido: primer acceso y reaparición. **Stillwing Sanctuary** es el primero que se construye. Los santuarios de Zapdos y Moltres no se presentan como jugables hasta contar con geometría y reaparición propias. Quebrada Ciega no es el prólogo y su HTML no demuestra calidad del mapa.

## Qué debe leer un jugador sin interfaz

La figura que da identidad al conjunto es una sala de refugio sobre una repisa de sotavento, con perfil inclinado visible desde la llegada y una abertura fría hacia la montaña. La roca contiene y sostiene al edificio. El recorrido sale por un borde escalonado hacia el paisaje; la sala principal no acaba en otra pared plana y no se orienta mediante letreros por todos lados. El altar es un hito que se reconoce al despertar, no un obstáculo en la trayectoria de salida. Pocos volúmenes diferenciables, no una colección de microzonas nombradas.

El interés de [la arquitectura alpina de Paradise](https://www.nps.gov/places/paradise-historic-tour-paradise-inn.htm) está en que la forma responde a nieve y uso, y en separar cobijo, estancia y recorrido exterior; no se copia la forma del edificio. En [una historia oficial de Pokémon](https://www.pokemon.com/uk/animation/seasons/4/episode-32-freeze-frame), Articuno rescata viajeros de una montaña y recibe un homenaje: inspira un refugio de peregrinos, no se presenta como conducta universal ni se recrea el episodio.

## Programa mínimo

| Lugar | Función | Usuario que acaba de reaparecer |
| --- | --- | --- |
| **Hearth & Bell** | Enclave de calor, campana, bancos, cobijo para viajeros. | Orientar sin estorbar el paso. |
| **Keeper’s Store** | Suministros comunes y reparación futura al lado de una entrada de servicio. | Acceso lateral opcional, no cola frente al respawn. |
| **Trail Desk** | Información de trayecto donde ya se leen la luz y el terreno de salida. | La puerta se entiende aun sin hablar con un NPC. |

El refugio no contiene hunts ni extracción. Los nombres de lugares, rótulos y atlas van en inglés; las explicaciones y diálogos de trabajo pueden estar en español. Mantener identificadores internos estables y no traducir el nombre visible de vuelta al español. El santuario debe parecer ocupado por cómo se usan sus espacios, no por añadir diez NPC inmóviles.

## Aceptación

- Llegada, reaparición y salida coinciden con geometría real: superficie seca, espacio libre de cabeza, apoyo continuo y ningún peligro inmediato. El servidor no envía a otro reino si falta la zona elegida. Se separan primer acceso, muerte y reconexión. La elección no se vuelve a pedir por defecto.
- Vista al llegar, vista desde la reaparición y vista al salir. Registrar cámara normal, no enfocar el punto de interés artificialmente. Escala, sombras y contraste requieren pruebas con texturas del cliente de Minecraft; el HTML queda para orientación. Un render de bloques puede adelantar errores, nunca aprobar por sí mismo la estética.
- Próximos santuarios con geografías propias y funciones equivalentes, no copias estilísticas: Zapdos en una terraza ventosa con reparos y agua visible; Moltres en un balcón de roca con sombra y un centro de recuperación audible/visible sin fuego sobre la ruta. No habilitarlos con coordenadas provisionalmente apuntadas a Articuno.
