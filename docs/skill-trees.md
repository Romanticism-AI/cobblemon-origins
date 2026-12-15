# Clases y vínculo

Abre Habilidades desde `/trigger origins`. Se desbloquea una habilidad en los niveles 1, 3, 6 y 9. Sus variantes A y B aparecen en 2, 4, 7 y 10. El menú muestra el efecto al pasar el cursor. Cada variante se mantiene hasta reasignarla.

| Clase | 1 · Nv. 1 | 2 · Nv. 3 | 3 · Nv. 6 | 4 · Nv. 9 |
|---|---|---|---|---|
| Warrior | Guardia frontal (9) | Golpe de escudo (8) | Grito de guerra (16) | Torbellino (14) |
| Rogue | Incisión (9) | Hoja envenenada (10) | Bomba de humo (16) | Ejecución (14) |
| Hunter | Tiro certero (9) | Disparo de red (10) | Retirada (15) | Multidisparo (13) |
| Mage | Estallido (9) | Nova de hielo (11) | Barrera arcana (17) | Rayo en cadena (14) |
| Priest | Santuario (9) | Castigo (8) | Purificación (14) | Bendición (20) |

## Uso en combate

Con Barra activa, agáchate y cambia a una ranura del 1 al 5. La rueda también puede activar habilidades. La barra muestra las esperas en ticks, a razón de 20 por segundo. Un cero indica que terminó la espera. Se siguen aplicando los requisitos de nivel y equipo. Los disparos dirigidos buscan un enemigo en la línea de visión. Las áreas actúan por distancia y pueden atravesar paredes. Los efectos de grupo benefician a los jugadores próximos, sin comprobar su reino.

La clase funciona por sí sola. Para modificarla, lleva el arma de la familia en la mano principal o su armadura puesta. El talismán de la especie exacta en la mano secundaria potencia la tercera habilidad y suma un punto de daño a la especial ofensiva. Los escudos adicionales usan el bloqueo normal de Minecraft.

- **10%** activa el efecto de especie en la primera habilidad y habilita la quinta, con 16, 18 o 20 segundos de espera según la etapa.
- **25%** permite elegir Alba u Ocaso. Su primer efecto modifica la segunda habilidad.
- **50%** añade el segundo efecto a la tercera habilidad.
- **62%** añade un punto de daño base y aplica los dos efectos elegidos en la cuarta habilidad.
- **94%** añade otro punto de daño base.
- **100%** añade a la cuarta habilidad el primer efecto de la ruta opuesta y reduce en un segundo las esperas de clase.

Cada perfil recibe una especie perfecta oculta de una familia local de su clase y un tipo de afinidad. Solo la coincidencia exacta alcanza 100%. Si coinciden la clase y el tipo, el tope es 94%. Una coincidencia parcial admite 62% o 94% según la semilla del jugador y la especie. Sin coincidencias, o para fauna ordinaria, no hay pacto.

Para evolucionar el vínculo se exige el arma de la forma siguiente, nivel 4 y 25% para la primera evolución, nivel 6 y 50% para la segunda. El límite se vuelve a calcular y puede reducir el porcentaje. La senda se conserva. Liberar elimina el vínculo y su senda.

Consulta [habilidades](../content/roles.tsv), [variantes](../content/variants.tsv) y [efectos de especie](../content/species.tsv). Algunos efectos dependen de la presencia de objetivos. El simulador contiene las mismas reglas de asignación que el servidor.

Abre el árbol con `/trigger origins set 5` y la asignación de atributos con `/trigger origins set 190`. Los niveles 2 a 10 aportan un punto cada uno. Cada atributo admite tres puntos. Al nivel 7 puedes elegir una sola maestría en un atributo completo. Reasigna atributos y maestría en el taller por seis fichas. Las variantes de clase se reasignan aparte.

| Atributo | Por punto | Maestría |
|---|---|---|
| Potencia | +1 daño de técnica | Impacto aporta +2 con vínculo al 50% y equipo compatible |
| Temple | +2 de salud máxima | Presencia aporta +2 de salud y 4 s de absorción al lanzar la especial |
| Agilidad | −0,5 s de espera en las cuatro habilidades de clase | Cadencia quita otro segundo |
| Espíritu | +1 de vínculo por avance y −1 s en la especial | Persistencia regenera al grupo durante 6 s al usar la especial |

Las especiales de etapa I, II y III tienen 16, 18 y 20 s de espera base. Afectan hasta 3, 4 o 6 enemigos en 4, 5 o 6 bloques. La rama Alba u Ocaso aporta un efecto al 25% y el segundo al 62%. El primer éxito con cada una de las 36 recetas de taller concede dos prácticas. Los siguientes dan una.
