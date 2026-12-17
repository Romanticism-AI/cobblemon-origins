advancement revoke @s only origins_moraine:gauge
execute at @s if dimension minecraft:overworld positioned 135.5 70 405.5 if entity @s[distance=..3.5,scores={owz_realm=1}] if score #build owz_state matches 2 if score @s om_phase matches 1 run function origins_moraine:event/gauge
