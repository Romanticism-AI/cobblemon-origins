/* Private Articuno class-choice compiler; no unverified skill or talent effect. */
import { compileScoreboard, IDS, registry, TALENT } from './progression_registry.mjs';
import { readFileSync } from 'node:fs';
const NS='origins_zero', P=NS+':progression/';
const chat=(text, color='aqua')=>'tellraw @s '+JSON.stringify({text,color});
function same(a,b){return JSON.stringify(a)===JSON.stringify(b)}
export function compile(source, world){
 registry(source);
 const built=world.realms?.articuno;
 const desk=world.sites?.stillwing_service_3;
 if(built?.status!=='built'||!same(built.anchor,[158,112,116])||
    !desk||desk.name!=='Trail Desk'||!same([desk.x,desk.feet_y,desk.z],[164,112,126])){
   throw Error('Compile against the authored Articuno test site and Trail Desk');
 }
 const f=compileScoreboard();
 f.load.push('scoreboard objectives add owzp_pick trigger');
 const enable='@a[gamemode=adventure,scores={owz_realm=1}]';
 const ready='if score #build owz_state matches 2';
 f.tick=[
   `execute ${ready} run scoreboard players enable ${enable} owzp_pick`,
   `execute ${ready} as @a[gamemode=adventure,scores={owz_realm=1,owzp_pick=1..}] at @s if dimension minecraft:overworld run function ${P}dispatch`
 ];
 f.dispatch=[
   'scoreboard players operation @s owzp_calc = @s owzp_pick','scoreboard players set @s owzp_pick 0',
   ...Object.entries(IDS).map(([name,id])=>`execute if score @s owzp_calc matches ${id} run return run function ${P}request/${id}`),
   `function ${P}menu`
 ];
 const options=[{text:'Articuno class trial • ',color:'aqua'}, ...Object.entries(IDS).map(([name,id])=>(
   {text:' ['+name+'] ',color:'gold',clickEvent:{action:'run_command',value:'/trigger owzp_pick set '+id}}
 ))];
 f.menu=[
   'tellraw @s '+JSON.stringify(options),
   chat('La inscripción se confirma en Trail Desk. Solo se guarda el perfil; este ensayo no habilita habilidades ni cambia tu partida de entrenamiento.','gray')
 ];
 for(const [name,id] of Object.entries(IDS)){
   f['request/'+id]=[
     'execute unless entity @s[x=164.5,y=112,z=126.5,distance=..4] run return run '+chat('Ve a Trail Desk para confirmar la clase.','yellow'),
     'scoreboard players add @s owzp_class 0',
     'execute unless score @s owzp_class matches 0 run return run '+chat('La clase del ensayo ya está elegida.','yellow'),
     'execute if score @s owzc_class matches 1.. run return run '+chat('Tu perfil de entrenamiento está activo. Usa la prueba de clases en un perfil nuevo.','yellow'),
     `function ${P}class/${id}`,
     chat('Clase de prueba: '+name+'. Perfil guardado; habilidades todavía no disponibles.'),
   ];
 }
 const out={'pack.mcmeta':JSON.stringify({pack:{pack_format:48,description:'ORIGINS | private class-profile trial'}})};
 for(const [k,v] of Object.entries(f)){
  out['data/'+NS+'/function/progression/'+k+'.mcfunction']=v.join('\n')+'\n';
 }
 for(const k of ['load','tick']){
  out['data/minecraft/tags/function/'+k+'.json']=JSON.stringify({values:[P+k]});
 }
 return out;
}
if(process.argv[1]?.endsWith('/class_gate.mjs') && process.argv.length===4){
 const [catalog,world]=process.argv.slice(2).map(p=>JSON.parse(readFileSync(p,'utf8')));
 process.stdout.write(JSON.stringify(compile(catalog,world)));
}
