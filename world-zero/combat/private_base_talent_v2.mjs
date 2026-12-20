/** OFF, unapproved separate nine-point talent proposal. Does not change native v1 keys or profiles. */
import { IDS, TALENT, XP, read, save } from './progression_registry.mjs';
const ROLES=['Warrior','Rogue','Hunter','Mage','Priest'];
const EXTRA=Object.freeze([3,5,6,8,9]);
const prereq=Object.freeze({3:2,5:4,6:5,8:7,9:8});
const ALL=Object.freeze([...TALENT,...EXTRA].sort((a,b)=>a-b));
const CLAMPS=Object.freeze({
 guard:'own next pending ordinary direct hostile hit, higher defense only, no script; 40t',
 pace:'bounded owner move speed for 30t; higher only, no displacement',
 allyPace:'same native consenting ally, move speed for 30t; higher only, no displacement',
 hit:'one exact eligible positive PvE direct hit, flat percentage of B; no echo',
 recovery:'one exact own skill recovery, floor 4t, never changes cooldown',
 windup:'one exact next own cast windup, floor 3t, never changes cooldown',
 aid:'one exact native consenting ally heal, percentage of H, cap missing HP, no echoes',
 slow:'one exact enemy ordinary slow, nonboss; greater only, 20t',
 rinse:'one exact ordinary slow already on same consenting recipient, floor zero ticks',
 threat:'own ordinary one-hit threat only; no boss lock, transfer, forced aggro or taunt',
});
function row(skill, phase, a, b){
 function alt(x){
  const [name,op,amount,...facts]=x;
  return Object.freeze({name,op,amount,facts:Object.freeze(facts),clamp:CLAMPS[op]});
 }
 return Object.freeze({skill,phase,A:alt(a),B:alt(b)});
}
export const EXTENSION=Object.freeze({
 Warrior:Object.freeze({
 3:row('front_guard','stance_entry',['Solid Approach','guard',8,'grounded','frontThreat'],['Level Step','pace',8,'grounded','voluntary']),
 5:row('front_guard','confirmed_block',['Guard Flow','recovery',8,'blockedRealHit','sameFacing'],['Stand Firm','guard',10,'blockedRealHit','grounded']),
 6:row('front_guard','melee_reply',['Short Reply','hit',10,'firstVisible','actualDirect','frontThreat'],['Hold Attention','threat',18,'firstVisible','actualDirect','normalEnemy']),
 8:row('front_guard','switch_front',['Hold Corner','guard',12,'blockedRealHit','facingChanged'],['Guard Advance','pace',12,'blockedRealHit','voluntary']),
 9:row('front_guard','exact_followup',['Steel Return','hit',16,'actualDirect','sameAttacker','nextOnce'],['Slow the Advance','slow',12,'actualDirect','sameAttacker','nextOnce','normalEnemy'])}),
 Rogue:Object.freeze({
 3:row('sidestep','launch',['Side Grip','recovery',8,'sweptClear','grounded'],['Quick Exit','pace',8,'sweptClear','voluntary']),
 5:row('incision','isolated_reply',['Precise Nick','hit',10,'actualDirect','firstVisible','sameEnemy'],['Recoil Window','recovery',10,'actualDirect','firstVisible','sameEnemy']),
 6:row('sidestep','crossing_finish',['Low Step','guard',8,'sweptClear','grounded','facingChanged'],['Run the Edge','pace',12,'sweptClear','grounded','voluntary']),
 8:row('incision','lateral_finish',['Delayed Cut','hit',14,'sweptClear','flank','actualDirect'],['Clear Recovery','recovery',14,'sweptClear','flank','actualDirect']),
 9:row('incision','mark_reply',['Return Blade','hit',16,'sameEnemy','flank','actualDirect','nextOnce'],['Turn Away','guard',12,'sameEnemy','flank','actualDirect','nextOnce'])}),
 Hunter:Object.freeze({
 3:row('aim','first_draw',['Firm String','windup',1,'sight','grounded','stationary'],['Easy Draw','recovery',8,'sight','actualDirect','shortRay']),
 5:row('aim','range_check',['Long Line','hit',10,'sight','actualDirect','longRay'],['Close Read','recovery',12,'sight','actualDirect','shortRay']),
 6:row('aim','confirmed_contact',['True Mark','hit',12,'sight','actualDirect','sameEnemy'],['New Line','pace',10,'sight','actualDirect','newEnemy']),
 8:row('aim','corner_release',['Edge Aim','windup',2,'sight','sweptClear','grounded'],['Still Aim','hit',14,'sight','actualDirect','stationary']),
 9:row('aim','single_followup',['Far Sight','hit',16,'sight','actualDirect','longRay','nextOnce'],['Clear Retreat','pace',14,'sight','actualDirect','shortRay','nextOnce'])}),
 Mage:Object.freeze({
 3:row('burst','safe_channel',['Still Hands','windup',1,'stationary','sight'],['Clear Breath','recovery',8,'stationary','actualDirect']),
 5:row('burst','target_select',['Narrow Burst','hit',12,'oneTarget','actualDirect','sight'],['Wide Breath','recovery',10,'twoTargets','actualDirect','sight']),
 6:row('burst','confirmed_channel',['Clear Coil','recovery',12,'stationary','actualDirect'],['Grounded Coil','guard',8,'grounded','stationary','actualDirect']),
 8:row('burst','offset_caster',['Offset Lens','hit',14,'sweptClear','actualDirect','sight'],['Quick Orbit','pace',12,'sweptClear','actualDirect','voluntary']),
 9:row('burst','single_handoff',['Steady Circuit','hit',16,'actualDirect','oneTarget','nextOnce'],['Measured Circuit','guard',12,'actualDirect','twoTargets','nextOnce'])}),
 Priest:Object.freeze({
 3:row('aid','first_contact',['Kindled Aid','aid',8,'consent','sight','effectiveAllyHeal'],['Light Feet','allyPace',8,'consent','sight','effectiveAllyHeal']),
 5:row('cleanse','ordinary_care',['Bound Remedy','rinse',8,'consent','sight','ordinarySlow'],['Clear Hands','recovery',10,'consent','sight','removedOrdinarySlow']),
 6:row('aid','wound_check',['Open Hand','aid',12,'consent','sight','effectiveAllyHeal','woundedUnder40'],['Walking Aid','allyPace',10,'consent','sight','effectiveAllyHeal','voluntary']),
 8:row('cleanse','ally_recovery',['Clear Path','rinse',12,'consent','sight','ordinarySlow'],['Warm Path','aid',10,'consent','sight','removedOrdinarySlow','woundedUnder40']),
 9:row('aid','next_ally_followup',['Deep Aid','aid',16,'consent','sight','effectiveAllyHeal','nextOnce'],['Kindled Retreat','allyPace',14,'consent','sight','effectiveAllyHeal','nextOnce'])})
});
export const V2_NODES=ALL;
export const V2_REQUIRES=prereq;
const own=(v,k)=>v&&typeof v==='object'&&Object.hasOwn(v,k)?Object.getOwnPropertyDescriptor(v,k)?.value:undefined;
const safe=(v)=>Number.isSafeInteger(v)&&v>=0;
const record=(o)=>o!==null&&typeof o==='object'&&!Array.isArray(o);
const keys=(o,k)=>record(o)&&Object.keys(o).length===k.length&&k.every(x=>Object.hasOwn(o,x));
const uuid=(x)=>typeof x==='string'&&/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/.test(x)&&x!=='00000000-0000-0000-0000-000000000000';
const key=(x)=>typeof x==='string'&&/^[a-z0-9:_-]{1,80}$/i.test(x);
const branch=(x)=>x==='A'||x==='B';
const legacyFields=['bond','choices','classId','className','element','level','points','realm','xp'];
const bounded=(s)=>typeof s==='string'&&s.length>0&&s.length<=8192;
const sameLegacy=(a,b)=>JSON.stringify(a)===JSON.stringify(b); // exact immutable scalar and legacy bond data

function checkedProfile(p,account){
 if(!record(p)||!(keys(p,legacyFields)||keys(p,[...legacyFields,'uuid']))||!ROLES.includes(p.className)||IDS[p.className]!==p.classId
    ||Object.hasOwn(p,'uuid')&&p.uuid!==account||!record(p.choices)||!safe(p.points))throw Error('profile scope');
 if(p.bond!==null&&!keys(p.bond,['id','mode','uuid']))throw Error('bond scope');
 const selected=Object.entries(p.choices);
 if(selected.some(([n,b])=>String(+n)!==n||!ALL.includes(+n)||+n>p.level||!branch(b))
    ||p.points+selected.length!==p.level-1||EXTRA.some(t=>Object.hasOwn(p.choices,t)&&!branch(own(p.choices,prereq[t]))))
     throw Error('talent conservation');
 const v1=Object.fromEntries(selected.filter(([n])=>TALENT.includes(+n)));
 read(save({...p,choices:v1,points:p.level-1-Object.keys(v1).length}));
 return p;
}
export function readV2(text){
 if(!bounded(text))throw Error('unbounded ledger');
 const r=JSON.parse(text);
 if(!keys(r,['version','account','world','profile','revision','lastRequest','lastXpEpoch'])||r.version!==2
    ||!uuid(r.account)||!uuid(r.world)||!safe(r.revision)||!safe(r.lastRequest)||!safe(r.lastXpEpoch))throw Error('ledger scope');
 checkedProfile(r.profile,r.account);
 return r;
}
const no=(status)=>Object.freeze({status,next:null,expected:null});
const yes=(status,expected,next)=>Object.freeze({status,expected,next});
function approval(fn,ask,expected){
 if(typeof fn!=='function')return null;
 try{
  const a=fn(Object.freeze(ask));
  const allowed=own(a,'world')===ask.world&&own(a,'account')===ask.account&&own(a,'current')===expected
    &&own(a,'request')===ask.request&&own(a,'decision')===ask.kind&&own(a,'authenticated')===true&&own(a,'disposable')===true
    &&own(a,'ledgerAuthority')===true&&own(a,'fresh')===true&&own(a,'operation')===ask.operation;
  return allowed?a:null;
 }catch{return null;}
}
export function migratePrivate({enabled=false,source,world,account,request,authority}={}){
 if(enabled!==true)return no('OFF');
 if(!bounded(source)||!uuid(world)||!uuid(account)||!key(request))return no('BAD_SCOPE');
 let p;
 try{
  const bag=JSON.parse(source);
  if(!keys(bag,['version','profile'])||bag.version!==1)throw Error('wrong source schema');
  p=read(source);checkedProfile(p,account);
 }catch{return no('BAD_V1_LEDGER');}
 const a=approval(authority,{kind:'MIGRATE_V1_ONLY',world,account,request},source);
 const fence=own(a,'xpFence');
 if(!a||own(a,'noV2')!==true||!safe(fence)||(p.xp>0&&fence===0))return no('AUTHORITY_REFUSED');
 const next={version:2,world,account,profile:p,revision:0,lastRequest:0,lastXpEpoch:fence};
 readV2(JSON.stringify(next));
 return yes('PROPOSED_MIGRATION',source,JSON.stringify(next));
}
/** Produces only CAS preparation. Host must atomically compare exact expected bytes and commit one write. */
export function prepareV2({enabled=false,source,world,account,request,authority}={}){
 if(enabled!==true)return no('OFF');
 let r;
 try{r=readV2(source);}catch{return no('BAD_V2_LEDGER');}
 if(r.world!==world||r.account!==account||!record(request)||!safe(r.revision+1))return no('BAD_SCOPE');
 const kind=own(request,'kind'), seq=own(request,'seq'), revision=own(request,'revision'), token=own(request,'token');
 if(!safe(seq)||seq<=r.lastRequest||revision!==r.revision||!key(token))return no('STALE_REQUEST');
 let p=r.profile, epoch=r.lastXpEpoch;
 if(kind==='SPEND'){
  if(!keys(request,['kind','seq','revision','token','tier','branch']))return no('BAD_REQUEST');
  const tier=own(request,'tier'), b=own(request,'branch');
  if(!ALL.includes(tier)||!branch(b)||tier>p.level||p.points<1||Object.hasOwn(p.choices,tier)
      ||(EXTRA.includes(tier)&&!branch(own(p.choices,prereq[tier]))))return no('LOCKED_OR_TAKEN');
  p={...p,points:p.points-1,choices:{...p.choices,[tier]:b}};
 }else if(kind==='EXACT_XP_CREDIT'){
  if(!keys(request,['kind','seq','revision','token','epoch','delta'])||!safe(request.epoch)||request.epoch<=epoch
     ||!Number.isInteger(request.delta)||request.delta<1||request.delta>45||p.xp===45)
     return no('BAD_XP_REQUEST');
  epoch=request.epoch;
  const xp=Math.min(45,p.xp+request.delta), level=XP.findLastIndex(n=>n<=xp)+1;
  p={...p,xp,level,points:p.points+level-p.level};
 }else return no('NO_RESPEC_OR_OTHER_WRITER');
 const exact=Object.freeze({...request});
 if(!approval(authority,{kind,world,account,request:token,operation:exact},source))return no('AUTHORITY_REFUSED');
 if(!sameLegacy(exact,request))return no('STALE_DURING_AUTHORITY');
 checkedProfile(p,account);
 const next=JSON.stringify({...r,profile:p,lastRequest:seq,revision:r.revision+1,lastXpEpoch:epoch});
 return yes(kind==='SPEND'?'PROPOSED_SPEND':'PROPOSED_CREDIT',source,next);
}

/** Pure, optional planner, never issues effects and never alters old four overlay variants. */
export function resolveExtraV2({enabled=false,source,event,authority}={}){
 if(enabled!==true)return Object.freeze({status:'OFF',plan:null});
 const nope=(status)=>Object.freeze({status,plan:null});
 let r;
 try{r=readV2(source);}catch{return nope('BAD_V2_LEDGER');}
 if(!record(event)||!keys(event,['account','world','revision','target','tier','skill','phase','token','practice','scripted','pvp','tick'])
   ||event.account!==r.account||event.world!==r.world||event.revision!==r.revision||!uuid(event.target)||!key(event.token)
   ||!safe(event.tick)||event.practice!==false||event.scripted!==false||event.pvp!==false)return nope('BAD_SCOPE');
 const t=event.tier;
 if(!EXTRA.includes(t))return nope('LEGACY_UNCHANGED');
 const b=own(r.profile.choices,t), row=EXTENSION[r.profile.className][t];
 if(!branch(b)||!branch(own(r.profile.choices,prereq[t])))return nope('UNSELECTED');
 if(event.skill!==row.skill||event.phase!==row.phase)return nope('WRONG_ACTION');
 const update=JSON.stringify(event);
 let receipt;
 try{receipt=authority(Object.freeze({event,source,account:r.account,world:r.world}));}catch{return nope('AUTHORITY_REFUSED');}
 if(JSON.stringify(event)!==update||own(receipt,'event')!==event||own(receipt,'current')!==source
    ||own(receipt,'authenticated')!==true||own(receipt,'disposable')!==true||own(receipt,'admittedPvE')!==true
    ||own(receipt,'freshSingleBaseClassAction')!==true)return nope('AUTHORITY_REFUSED');
 const v=row[b], facts=own(receipt,'facts');
 if(!v.facts.every(x=>own(facts,x)===true))return nope('CONDITION_FAILED');
 const self=['guard','pace','windup','recovery'].includes(v.op);
 const friendly=['aid','rinse','allyPace'].includes(v.op);
 if((friendly||!self)&&event.target===r.account)return nope('BAD_SCOPE');
 return Object.freeze({status:'PROPOSED_ONLY',plan:Object.freeze({event:event.token,tick:event.tick,owner:r.account,
  recipient:self?r.account:event.target,tier:t,branch:b,action:row.skill,phase:row.phase,
  talent:v.name,op:v.op,amount:v.amount,clamp:v.clamp,authority:'unapproved_private_v2_no_native_writer'})});
}
export function auditV2(){
 let candidates=0;const names=new Set();
 for(const role of ROLES)for(const t of EXTRA){
  const e=EXTENSION[role][t];
  for(const v of [e.A,e.B]){
   if(names.has(v.name)||!v.clamp||v.amount<1||v.amount>20||!v.facts.length)throw Error('invalid review proposal');
   names.add(v.name);candidates++;
  }
 }
 if(ALL.join(',')!=='2,3,4,5,6,7,8,9,10'||XP[0]!==0||XP.length!==10)throw Error('re-review canonical ledger');
 return Object.freeze({roles:5,newPairs:25,newChoices:candidates,historicPairs:4,earnAtLevel1:0,maxSpendAt10:9,native:false});
}
