advancement revoke @s only origins_moraine:drain
execute at @s if dimension minecraft:overworld positioned 145.5 73 393.5 if entity @s[distance=..3.5,scores={owz_realm=1}] if score #build owz_state matches 2 unless score @s om_phase matches 1.. run function origins_moraine:event/drain
