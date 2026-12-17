advancement revoke @s only origins_moraine:return
execute at @s if dimension minecraft:overworld positioned 152.5 68 425.5 if entity @s[distance=..3.5,scores={owz_realm=1}] if score #build owz_state matches 2 if score @s om_phase matches 3 run function origins_moraine:event/return
