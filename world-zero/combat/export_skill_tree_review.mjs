/** Offline user-facing tree planner. No account, server, or native mutation. */
import fs from 'node:fs';
import { PROPOSALS, PRACTICE_ONLY } from './private_base_talent_proposals.mjs';
import { EXTENSION, V2_NODES, V2_REQUIRES } from './private_base_talent_v2.mjs';
const roles=['Warrior','Rogue','Hunter','Mage','Priest'];
const practiceEffect={
 Warrior:['Resistance I 3 s; recovery 9 s','Resistance I 2 s; recovery 8 s'],
 Rogue:['Clear sidestep 0.625 blocks; recovery 2.75 s','Clear sidestep 1 block; recovery 4.5 s'],
 Hunter:['Practice damage 5; recovery 9 s','Practice damage 4; recovery 7.5 s on impact, 9 s on miss'],
 Mage:['22 half-block ray samples; practice damage 2','13 half-block ray samples; practice damage 5'],
 Priest:['Aid to consenting wounded ally; Resistance I 2 s, recovery 10 s','Same successful aid; recovery 7.5 s']
};
const describe=(op,amount)=>{
 const text={reduce_hit_pct:'Reduces the eligible hit by '+amount+'%',
 shorten_recovery_ticks:'Shortens recovery by '+amount/20+' s',shorten_ordinary_slow_ticks:'Removes '+amount/20+' s from ordinary slow',
 add_direct_b_pct:'Adds '+amount+'% of B to one direct hit',slow_pct_for_20t:'Slows eligible enemy '+amount+'% for 1 s',
 move_pct_for_30t:'Move speed +'+amount+'% for 1.5 s',guard_first_hit_pct_for_40t:'First eligible hit protection '+amount+'% for 2 s',
 reduce_windup_ticks:'Shortens windup by '+amount/20+' s',
 guard:'Protection '+amount+'% for the next eligible hit',pace:'Owner move speed +'+amount+'% for 1.5 s',
 allyPace:'Consenting ally move speed +'+amount+'% for 1.5 s',hit:'Adds '+amount+'% of B to one eligible direct hit',
 recovery:'Shortens recovery by '+amount/20+' s',windup:'Shortens next windup by '+amount/20+' s',
 aid:'Adds '+amount+'% of H to one eligible heal',slow:'Ordinary slow '+amount+'% for 1 s',
 rinse:'Removes '+amount/20+' s from ordinary slow',threat:'Adds '+amount+'% one-hit threat',
 add_heal_h_pct:'Adds '+amount+'% of H to one eligible heal',ally_move_pct_for_30t:'Ally move speed +'+amount+'% for 1.5 s'};
 return text[op]??(op.replaceAll('_',' ')+' · '+amount);
};
export function tree(){
 return roles.map(role=>{
  const nodes=V2_NODES.map(level=>{
    const legacy=PRACTICE_ONLY[role];
    let options,kind='proposal';
    if(level===legacy[0]){
      kind='practice';options=[1,2].map((j,i)=>({name:legacy[j],effect:practiceEffect[role][i],conditions:['Historical private practice only']}));
    }else if(PROPOSALS[role][level]){
      options=PROPOSALS[role][level].map(x=>({name:x.name,effect:describe(x.op,x.amount),conditions:x.tests,skill:x.profile}));
    }else{
      const x=EXTENSION[role][level];options=['A','B'].map(k=>({name:x[k].name,effect:describe(x[k].op,x[k].amount),conditions:x[k].facts,skill:x.skill,clamp:x[k].clamp}));
    }
    return {level,requires:V2_REQUIRES[level]??null,kind,options};
  });
  return {role,nodes};
 });
}
const data=tree();
if(data.length!==5||data.some(r=>r.nodes.length!==9||r.nodes.some(n=>n.options.length!==2)))throw Error('tree scope');
const template=fs.readFileSync(new URL('./skill_tree_review.html',import.meta.url),'utf8');
if(template.split('__ORIGINS_TREE_DATA__').length!==2)throw Error('template marker');
if(process.argv[2])fs.writeFileSync(process.argv[2],template.replace('__ORIGINS_TREE_DATA__',JSON.stringify(data).replaceAll('</','<\\/')),{flag:'wx'});
