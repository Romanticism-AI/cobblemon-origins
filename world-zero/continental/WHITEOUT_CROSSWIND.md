# Crosswind Survey • Whiteout arrival hall

Actividad opcional en el recinto continental de llegada, con la salida
siempre practicable. No ocupa el Whiteout del Lab antiguo y no abre el
tabique que protege el fondo. No sustituye la batalla Alfa.

El lector de muro busca el punto de cobre y el lector de bóveda mira el
hielo compacto real. Cada uno confirma su observación. Se reúnen junto a
las dos placas y el primer rol compara los materiales. La placa invertida
da una pista y permite reintentar. La pareja exacta recibe sólo
`owf_done=1`; no hay pago, victoria, huevo, habilidad, captura ni facción.
Un visitante solo puede inspeccionar el recinto tranquilamente.

Anclajes absolutos comprobados en el sparse job continental:
sala (-641,159,-2329); fondo (-626,159,-2329). Los controles están a
4/5/10/11 pasos, respectivamente, en ida y vuelta. La primera intersección
de dos rayos de ojo de jugador es cobre (-631,162,-2334) y hielo compacto
(-639,169,-2329). No se reescribe ninguna columna ni bloque; las placas son
entidades no colisionables cuando se arma el ensayo.

```sh
python -B world-zero/continental/whiteout_crosswind.py JOB.json PROOF.json out
python -B world-zero/continental/test_whiteout_crosswind.py JOB.json PROOF.json
```

La compilación fija los hashes del trabajo y prueba verdaderos. Sin
`--isolated-private-hooks`, no hay funciones load/tick. Con hooks,
`#armed owf_ctl` arranca apagado. Un puente futuro verificado, no incluido,
debería confirmar ambos miembros, reino y entorno antes de asignar por
jugador `owf_group`, `owf_run` monotónico, `owf_role` 1/2 y
`owf_expiry` en gametime y llamar `origins_crosswind:admit` como cada
miembro. No se admite por comando de jugador y no se despliega aquí.
El parser verifica datos y comandos; las pruebas de grupo y caminos son
offline, no ejecución de clientes.
