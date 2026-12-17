/* Stage II progression rules. No exported skill proves native Minecraft play. */
export const IDS=Object.freeze({Warrior:1,Rogue:2,Hunter:3,Mage:4,Priest:5,Guardian:6});
export const XP=Object.freeze([0,1,3,6,10,15,21,28,36,45]);
export const TALENT=Object.freeze([2,4,7,10]);
export const SLOTS=Object.freeze([1,3,6,9,2]);
const TYPES=new Set(['Normal','Fire','Water','Electric','Grass','Ice','Fighting','Poison','Ground','Flying','Psychic','Bug','Rock','Ghost','Dragon','Dark','Steel','Fairy']);
const REALMS=new Set(['Articuno','Zapdos','Moltres']);
const fail=(why)=>{throw Error(why)};
export function registry(source) {
 const byId=new Map(), tally={};
 for(const r of source.registry){
  if(!/^F0[0-9]{2}$/.test(r.id)||!Object.hasOwn(IDS,r.class)||!r.species||byId.has(r.id))fail('invalid family');
  if(r.types.length<1||r.types.length>2||new Set(r.types).size!==r.types.length||r.types.some(t=>!TYPES.has(t)))fail('invalid family types');
  if(!r.realms.length||r.realms.some(k=>!REALMS.has(k)))fail('invalid family realms');
  byId.set(r.id,r); tally[r.class]=(tally[r.class]??0)+1;
 }
 if(byId.size!==90||Object.keys(IDS).some(k=>!tally[k]))fail('incomplete six-class catalog');
 const live=new Map();
 const p=byId.get('F004');
 if(p.species==='Pidgey'&&p.class==='Hunter'&&p.approval==='user_approved'&&source.approvedNotes.some(s=>s.startsWith('F004:')&&s.includes('Quick Attack')))
  live.set('F004:quick_attack',Object.freeze({slot:5,mode:'experimental_only',proof:'generated_commands',castTicks:5,cooldownTicks:160,reach:4,width:1.2,motion:'swept'}));
 // Never infer registration from a complete draft.
 return {byId,tally,live};
}
export function profile(className,realm,element) {
 if(!Object.hasOwn(IDS,className)||!REALMS.has(realm)||!TYPES.has(element))fail('invalid rite');
 return {classId:IDS[className],className,realm,element,xp:0,level:1,points:0,choices:{},bond:null};
}
const integer=(n,min,max)=>Number.isInteger(n)&&min<=n&&n<=max;
export function award(p,delta) {
 if(!integer(delta,1,45)||!integer(p.xp,0,45)||!integer(p.level,1,10))fail('invalid progression');
 const xp=Math.min(45,p.xp+delta);
 const level=XP.findLastIndex(t=>t<=xp)+1;
 return {...p,xp,level,points:p.points+Math.max(0,level-p.level)};
}
export function choose(p,node,variant) {
 if(!TALENT.includes(node)||!['A','B'].includes(variant)||p.level<node||p.points<1||Object.hasOwn(p.choices,node))fail('talent locked or taken');
 return {...p,points:p.points-1,choices:{...p.choices,[node]:variant}};
}
export function bond(p,c,id,proof) {
 const f=c.byId.get(id);
 if(!f||p.level<2||p.bond||f.class!==p.className||!f.realms.includes(p.realm)||!f.types.includes(p.element))fail('ineligible bond');
 if(!proof||proof.species!==f.species||proof.root!==true||proof.owner!==null||
    proof.mode!=='experimental_only'||!/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(proof.uuid??'')||
    !c.live.has(id+':quick_attack'))fail('no implemented species proof');
 return {...p,bond:{id,uuid:proof.uuid,mode:proof.mode}};
}
export function action(p,c,slot,mode) {
 if(!integer(slot,1,5)||p.level<SLOTS[slot-1])return null;
 if(slot!==5||!p.bond||mode!=='experimental_only')return null;
 const cap=c.live.get(p.bond.id+':quick_attack');
 return cap??null;
}
// Reference state for an engine callback. Persist this ledger with the game save.
// Advance only the engine-attributed player's profile after claiming the shared epoch.
export function settle(ledger,event,p) {
 if(!integer(event.epoch,1,Number.MAX_SAFE_INTEGER)||event.epoch!==ledger.active||
   ledger.claimed>=event.epoch||event.actor!==p.uuid||event.engineKiller!==p.uuid||
   event.inside!==true||event.targetOwned!==false||event.protected!==false||event.dimension!=='minecraft:overworld'||
   p.realm!==event.realm||event.encounterTag!=='owzc.foe')return null;
 return {ledger:{...ledger,claimed:event.epoch},player:award(p,1)};
}

export function save(p) {
 return JSON.stringify({version:1,profile:p});
}
export function read(serialized) {
 const bag=JSON.parse(serialized), p=bag.profile;
 if(!p||bag.version!==1||IDS[p.className]!==p.classId||!REALMS.has(p.realm)||!TYPES.has(p.element)||
    !integer(p.xp,0,45)||p.level!==XP.findLastIndex(t=>t<=p.xp)+1||
    !integer(p.points,0,9)||!p.choices||typeof p.choices!=='object'||Array.isArray(p.choices))fail('malformed save');
 const used=Object.entries(p.choices);
 if(used.some(([n,v])=>String(+n)!==n||!TALENT.includes(+n)||p.level<+n||!['A','B'].includes(v))||p.points+used.length!==p.level-1)
  fail('invalid saved talent ledger');
 if(p.bond&&(p.classId!==3||p.level<2||!['Normal','Flying'].includes(p.element)||p.bond.id!=='F004'||p.bond.mode!=='experimental_only'||
   !/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(p.bond.uuid??'')))fail('invalid native proof ledger');
 return p;
}

/** Scoreboard function compiler for bindings. It exports no load/tick tags and changes no vanilla input. */
export function compileScoreboard(prefix='owzp') {
 if(!/^[a-z]{3,5}$/.test(prefix))fail('invalid scoreboard prefix');
 const q=(n)=>prefix+'_'+n, set=(n,v)=>'scoreboard players set @s '+q(n)+' '+v;
 const classes=['class','lv','xp','pt','calc',...TALENT.map(n=>'t'+n)];
 const load=classes.map(n=>'scoreboard objectives add '+q(n)+' dummy');
 const init=Object.values(IDS).map(id=>['class/'+id,[
   'scoreboard players add @s '+q('class')+' 0',
   'execute unless score @s '+q('class')+' matches 0 run return 0',
   set('class',id),set('lv',1),set('xp',0),set('pt',0),...TALENT.map(n=>set('t'+n,0))
 ]]);
 const gain=['execute unless score @s '+q('class')+' matches 1..6 run return 0',
   'execute if score @s '+q('xp')+' matches 45.. run return 0',
   'scoreboard players add @s '+q('xp')+' 1',
   ...XP.slice(1).map((t,i)=>'execute if score @s '+q('xp')+' matches '+t+' run function origins_zero:progression/level/'+(i+2))];
 const level=XP.slice(1).map((t,i)=>['level/'+(i+2),[
   'execute unless score @s '+q('xp')+' matches '+t+' run return 0',
   'execute unless score @s '+q('lv')+' matches '+(i+1)+' run return 0',
   set('lv',i+2),'scoreboard players add @s '+q('pt')+' 1'
 ]]);
 const talents=TALENT.flatMap(node=>[1,2].map(v=>['talent/'+node+'/'+v,[
   'execute unless score @s '+q('class')+' matches 1..6 run return 0',
   'execute unless score @s '+q('lv')+' matches '+node+'.. run return 0',
   'execute unless score @s '+q('pt')+' matches 1.. run return 0',
   'execute unless score @s '+q('t'+node)+' matches 0 run return 0',
   set('t'+node,v),'scoreboard players remove @s '+q('pt')+' 1'
 ]]));
 return Object.fromEntries([['load',load],['xp/credit',gain],...init,...level,...talents]);
}
