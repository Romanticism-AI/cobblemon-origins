advancement revoke @s only origins_moraine:boss
execute at @s if dimension minecraft:overworld positioned 147.5 68 421.5 if entity @s[distance=..4.5,scores={owz_realm=1}] if score #build owz_state matches 2 if score @s om_phase matches 2 if score @s om_clock matches 45..99 if score @s om_hit matches 0 if entity @s[x=143,y=69,z=419,dx=8,dy=1,dz=4] run function origins_moraine:event/boss
