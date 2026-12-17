scoreboard players add @s om_clock 1
execute if score @s om_clock matches 100.. run scoreboard players set @s om_clock 0
execute if score @s om_clock matches 0 run scoreboard players set @s om_hit 0
execute if score @s om_clock matches 1 run title @s actionbar {"text":"El agua sube. Busca el borde.","color":"yellow"}
execute if score @s om_clock matches 1 run playsound minecraft:block.bubble_column.upwards_ambient hostile @s ~ ~ ~ 1 0.7
execute if score @s om_clock matches 30 run title @s actionbar {"text":"¡Crecida!","color":"aqua"}
execute if score @s om_clock matches 30 run playsound minecraft:entity.player.splash hostile @s ~ ~ ~ 1 0.9
execute if score @s om_clock matches 30..44 at @s run particle minecraft:splash 147 68.2 421 4 0.15 3 0.2 26 normal @s
execute if score @s om_clock matches 30 if entity @s[x=143,y=68,z=415,dx=8,dy=0,dz=9] unless entity @s[y=69,dy=2] unless score @s owz_entry_safe matches 1.. run damage @s 2 minecraft:freeze
execute if score @s om_clock matches 45 run title @s actionbar {"text":"Frostline expuesto. Golpea desde el borde.","color":"green"}
execute if score @s om_clock matches 45 run playsound minecraft:block.amethyst_block.chime hostile @s ~ ~ ~ 1 1.2
