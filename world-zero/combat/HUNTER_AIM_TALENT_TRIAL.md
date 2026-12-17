# Aim Drill: dos alternativas privadas de nivel 2

El candidato se aplica solo al objetivo inerte y al carril Frostpine ya
verificado. No afecta jugadores, Pokémon ni entrenamientos de otra
clase. La elección existente de talentos se vuelve a verificar al usar
el ejercicio; el candidato no crea ni gasta puntos.

| Rama | Daño nominal al objetivo | Recuperación |
|---|---:|---:|
| Base | 4 | 180 ticks |
| A: Piercing Aim | 5 | 180 ticks |
| B: Measured Recovery | 4 | 150 ticks tras un impacto; 180 si falla |

A premia el impacto individual. B vuelve a estar disponible antes,
pero no gana tiempo si el tiro no llegó al objetivo admitido. La línea
de visión, la distancia mínima, el límite de alcance y la identidad del
objetivo siguen siendo los originales. No se decide aquí el balance
final ni la variante de ninguna especie.

```sh
python3 world-zero/combat/hunter_aim_talent_trial.py --proof FROSTPINE_PROOF \
  --job FROSTPINE_SPARSE_JOB --out /tmp/Hunter-Aim-Talent-Trial-OFF.zip
ORIGINS_HUNTS=HUNTS_DIR python3 -m unittest discover -s world-zero/combat -p test_hunter_aim_talent_trial.py
```

Este ZIP sustituye al pack de Drills en una copia privada. **No** debe
coinstalarse con el original ni con la variante privada de Front
Guard. No se arma en la carga. El compilador no enciende ningún
servidor. Hasta tener una traza con dos Hunters que ganen sus propios
puntos, el daño y la recarga de las nuevas ramas son valores compilados,
no un comportamiento nativo demostrado en combate.
