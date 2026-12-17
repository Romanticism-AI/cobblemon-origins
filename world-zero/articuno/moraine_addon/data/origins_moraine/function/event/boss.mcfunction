scoreboard players set @s om_hit 1
scoreboard players remove @s om_hp 1
playsound minecraft:block.glass.break hostile @s ~ ~ ~ 0.8 0.8
execute if score @s om_hp matches ..0 run function origins_moraine:complete
