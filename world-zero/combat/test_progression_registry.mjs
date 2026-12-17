import * as rules from './progression_registry.mjs';
import {readFileSync} from 'node:fs';
export function tests(catalog,A) {
 const c=rules.registry(catalog), checks=[];
 function pass(name,fn){fn();checks.push(name);}
 const p=()=>rules.profile('Hunter','Articuno','Flying');
 const eq=(x,y)=>A(JSON.stringify(x)===JSON.stringify(y),JSON.stringify([x,y]));
 function rejects(fn){let blocked=false;try{fn();}catch{blocked=true;}A(blocked,'expected rejected operation');}
 pass('exact six roles 90 roots',()=>{eq(c.byId.size,90);eq(Object.keys(c.tally).length,6);eq(c.live.size,1)});
 pass('all six roles have identical 1–10 curve but no fabricated action',()=>{
  for(const name of Object.keys(c.tally)){
   const player=rules.profile(name,'Articuno','Normal');
   eq(rules.XP.map(t=>t?rules.award(player,t).level:player.level),[1,2,3,4,5,6,7,8,9,10]);
   const capped=rules.award(rules.award(player,45),45);
   eq([capped.xp,capped.level,capped.points],[45,10,9]);
   A([1,2,3,4,5].every(slot=>rules.action(capped,c,slot,'production')===null),'published action prematurely');
  }
 });
 pass('one irreversible A/B choice per unlocked node; durable points',()=>{
  const q=rules.award(p(),1);
  rejects(()=>rules.choose(p(),2,'A'));rejects(()=>rules.choose(q,4,'B'));
  const k=rules.choose(q,2,'B'); eq(k.points,0); rejects(()=>rules.choose(k,2,'A'));eq(rules.read(rules.save(k)),k);
  rejects(()=>rules.read(rules.save({...k,points:7})));rejects(()=>rules.read(rules.save({...k,choices:{'02':'B'}})));
 });
 pass('class/type/realm + individual root proof fail closed',()=>{
  const q=rules.award(p(),1), proof={species:'Pidgey',root:true,owner:null,mode:'experimental_only',uuid:'a0000000-0000-4000-a000-000000000001'};
  const b=rules.bond(q,c,'F004',proof);
  eq(rules.action(b,c,5,'experimental_only').cooldownTicks,160);
  eq(rules.action(b,c,5,'production'),null);eq(rules.action(b,c,4,'experimental_only'),null);
  for(const bad of [{owner:'someone'},{root:false},{uuid:'none'},{species:'Pidgeotto'},{mode:'production'}])
   rejects(()=>rules.bond(q,c,'F004',{...proof,...bad}));
  rejects(()=>rules.bond({...q,element:'Ghost'},c,'F004',proof));
  eq(rules.read(rules.save(b)),b);
 });
 pass('shared epoch pays only attributable engine killer; duplicate and protected blocked',()=>{
  const alice={...p(),uuid:'alice'},bob={...p(),uuid:'bob'},f={active:1,claimed:0};
  const e={epoch:1,actor:'alice',engineKiller:'alice',inside:true,targetOwned:false,protected:false,dimension:'minecraft:overworld',realm:'Articuno',encounterTag:'owzc.foe'};
  eq(rules.settle(f,e,bob),null);
  eq(rules.settle(f,{...e,engineKiller:'bob'},alice),null);
  for(const bad of [{inside:false},{protected:true},{targetOwned:true},{dimension:'minecraft:the_nether'},{realm:'Moltres'},{epoch:2},{encounterTag:'wild'}])
   eq(rules.settle(f,{...e,...bad},alice),null);
  const first=rules.settle(f,e,alice);eq([first.ledger.claimed,first.player.level],[1,2]);
  eq(rules.settle(first.ledger,e,alice),null);
  eq(rules.settle(first.ledger,{...e,actor:'bob',engineKiller:'bob'},bob),null);
  eq(rules.settle({active:2,claimed:1},{...e,epoch:2,actor:'bob',engineKiller:'bob'},bob).player.level,2);
 });
 pass('export guarded Java scoreboard commands without exposing player trigger routes',()=>{
  const f=rules.compileScoreboard();
  eq(Object.keys(f).length,25);
  for(const id of Object.values(rules.IDS)){A(f['class/'+id].includes('scoreboard players set @s owzp_class '+id),'compat ID missing');}
  A(f['level/10'].some(x=>x.includes('owzp_lv matches 9')),'level can be paid twice');
  A(f['talent/2/1'].some(x=>x.includes('owzp_t2 matches 0')),'talent can be reassigned silently');
  A(f['xp/credit'].every(x=>!x.includes('@a')),'credit leaks to another player');
  rejects(()=>rules.compileScoreboard('bad prefix'));
 });
 return checks;
}
if(process.argv[2])console.log('PASS',tests(JSON.parse(readFileSync(process.argv[2],'utf8')),(x,msg)=>{if(!x)throw Error(msg)}));
