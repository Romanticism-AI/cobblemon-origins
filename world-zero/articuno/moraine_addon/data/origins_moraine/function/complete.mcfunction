scoreboard players set @s om_phase 3
execute unless score @s om_paid matches 1.. run function origins_moraine:reward
title @s actionbar {"text":"Intake cleared. Usa el retorno o vuelve a pie.","color":"green"}
