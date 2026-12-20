/** Unapproved bounded PvE candidates for the fifteen unnamed canonical role/tiers. No runtime or save writes. */
import { IDS, TALENT, XP, read } from './progression_registry.mjs';

const W='Warrior',R='Rogue',H='Hunter',M='Mage',P='Priest';
const S=Object.freeze([W,R,H,M,P]);
export const PRACTICE_ONLY=Object.freeze({
  Warrior:Object.freeze([2,'Braced Guard','Ready Guard']),
  Rogue:Object.freeze([4,'Shortstep','Longstep']),
  Hunter:Object.freeze([2,'Piercing Aim','Measured Recovery']),
  Mage:Object.freeze([2,'Long Focus','Condensed Pulse']),
  Priest:Object.freeze([4,'Shelter Aftercare','Steady Hands'])
});
const make=(name,profile,phase,tests,op,amount)=>Object.freeze({
 name,profile,phase,tests:Object.freeze(tests.split(' ')),op,amount
});
const pairs={
 [W]:{
  4:[make('Firm Footing','front_guard','settle','ordinary direct front grounded','reduce_hit_pct',12),
     make('Quick Brace','front_guard','settle','ordinary direct front block_succeeded','shorten_recovery_ticks',12)],
  7:[make('Edge Recovery','front_guard','recover','ordinary direct front block_succeeded facing_same','shorten_recovery_ticks',16),
     make('Steady Return','front_guard','recover','ordinary direct front block_succeeded slowed_ordinary','shorten_ordinary_slow_ticks',12)],
 10:[make('Turn the Blow','front_guard','counter','ordinary direct front marked_attacker next_once','add_direct_b_pct',18),
     make('Hold the Gap','front_guard','counter','ordinary direct front marked_attacker next_once elite_eligible','slow_pct_for_20t',12)]},
 [R]:{
  2:[make('Clean Incision','incision','impact','actual_direct exact_first flank','add_direct_b_pct',14),
     make('Clean Exit','incision','impact','actual_direct exact_first flank','move_pct_for_30t',10)],
  7:[make('Checked Landing','sidestep','settle','swept_clear voluntary grounded ended_clear','shorten_recovery_ticks',12),
     make('Hook Turn','sidestep','settle','swept_clear voluntary grounded ended_clear','move_pct_for_30t',14)],
 10:[make('Backline Read','incision','counter','actual_direct exact_first flank same_foe_after_step next_once','add_direct_b_pct',18),
     make('Side Ward','incision','counter','actual_direct exact_first flank same_foe_after_step next_once','guard_first_hit_pct_for_40t',10)]},
 [H]:{
  4:[make('True Flight','aim','impact','actual_direct exact_first sight long_ray no_proc','add_direct_b_pct',12),
     make('Recenter','aim','impact','actual_direct exact_first sight close_ray no_proc','shorten_recovery_ticks',14)],
  7:[make('Switch Quarry','aim','trigger','actual_direct exact_first sight new_foe no_proc','reduce_windup_ticks',2),
     make('Keep Quarry','aim','trigger','actual_direct exact_first sight same_foe no_proc','add_direct_b_pct',12)],
 10:[make('Last Light','aim','recover','actual_direct exact_first sight long_ray marked_foe next_once','add_direct_b_pct',18),
     make('Fletched Retreat','aim','recover','actual_direct exact_first sight marked_foe next_once grounded','move_pct_for_30t',16)]},
 [M]:{
  4:[make('Focused Spill','burst','impact','actual_direct exact_first sight no_proc two_targets','add_direct_b_pct',10),
     make('Singular Focus','burst','impact','actual_direct exact_first sight no_proc one_target','add_direct_b_pct',16)],
  7:[make('Anchored Focus','burst','settle','actual_direct sight no_proc stationary_complete','shorten_recovery_ticks',16),
     make('Lateral Focus','burst','settle','actual_direct sight no_proc swept_clear voluntary','move_pct_for_30t',12)],
 10:[make('Measured Conduction','burst','counter','actual_direct exact_first sight no_proc alternated_cast next_once','add_direct_b_pct',18),
     make('Quiet Lattice','burst','counter','actual_direct exact_first sight no_proc alternated_cast next_once','guard_first_hit_pct_for_40t',10)]},
 [P]:{
  2:[make('Thoughtful Aid','aid','healing','ally consent exact_effective visible wounded_under_40','add_capped_h_pct',12),
     make('Steady Passage','aid','healing','ally consent exact_effective visible ordinary_terrain_slow','shorten_ordinary_slow_ticks',12)],
  7:[make('Gentle Rinse','cleanse','settle','ally consent visible exact_removed_ordinary_slow wounded','add_capped_h_pct',10),
     make('Clearing Word','cleanse','settle','ally consent visible exact_removed_ordinary_slow','shorten_recovery_ticks',14)],
 10:[make('Steady Light','aid','counter','ally consent visible exact_effective wounded_under_40 next_once','guard_ally_first_hit_pct_for_40t',10),
     make('Kindled Steps','aid','counter','ally consent visible exact_effective ordinary_terrain_slow next_once','move_ally_pct_for_30t',12)]}
};
for(const tiers of Object.values(pairs)){
 for(const row of Object.values(tiers))Object.freeze(row);
 Object.freeze(tiers);
}
export const PROPOSALS=Object.freeze(pairs);
const value=(o,key)=>o!==null&&typeof o==='object'&&Object.hasOwn(o,key)?Object.getOwnPropertyDescriptor(o,key)?.value:undefined;
const code=(s)=>typeof s==='string'&&/^[a-z0-9:_-]{1,80}$/i.test(s);
const mapId=(p)=>IDS[p.className]===p.classId&&S.includes(p.className);
const ownerOps=new Set(['move_pct_for_30t','guard_first_hit_pct_for_40t','shorten_recovery_ticks','reduce_windup_ticks','reduce_hit_pct']);
const clamps=Object.freeze({
 reduce_hit_pct:'own_post_base_direct_hit_use_greater_not_sum',
 shorten_recovery_ticks:'one_own_skill_recovery_floor_4t_never_cooldown',
 shorten_ordinary_slow_ticks:'one_exact_ordinary_current_slow_floor_0t',
 add_direct_b_pct:'one_exact_eligible_direct_hit_additive_pct_of_B_no_proc',
 slow_pct_for_20t:'target_only_eligible_nonboss_slow_greater_not_sum_20t',
 move_pct_for_30t:'own_move_greater_not_sum_30t_no_displacement',
 move_ally_pct_for_30t:'consenting_ally_move_greater_not_sum_30t_no_displacement',
 guard_first_hit_pct_for_40t:'own_next_ordinary_direct_only_greater_not_sum_40t',
 guard_ally_first_hit_pct_for_40t:'consenting_ally_next_ordinary_direct_only_greater_not_sum_40t',
 add_capped_h_pct:'exact_recipient_missing_hp_capped_once_no_echo',
 reduce_windup_ticks:'one_own_cast_windup_floor_3t_never_cooldown',
});
const none=(reason,banked=null)=>Object.freeze({status:reason,banked,plan:null});

/** A native host must independently bind all opaque authorities/facts; no API here makes them true.
 * One role-tier-specific event only. Dispatchers must not multiply a single settle into multiple phases. */
export function resolveCandidate({enabled=false,profileSnapshot,event,exactAuthority}={}){
 if(enabled!==true)return none('OFF');
 if(typeof profileSnapshot!=='string'||profileSnapshot.length>4096)return none('BAD_LEDGER');
 let p;
 try{p=read(profileSnapshot);}catch{return none('BAD_LEDGER');}
 if(!mapId(p))return none('ROLE_RESERVED');
 const banked=p.points;
 if(!event||!exactAuthority||typeof exactAuthority!=='function')return none('AUTHORITY_MISSING',banked);
 const role=value(event,'role'), tier=value(event,'tier'), actor=value(event,'actor'), id=value(event,'id'),
     target=value(event,'target'), scope=value(event,'scope'), tick=value(event,'tick'),
     practice=value(event,'practice'), script=value(event,'scripted'), pvp=value(event,'pvp');
 if(role!==p.className||!TALENT.includes(tier)||!code(actor)||!code(id)||!code(target)||!scope
    ||typeof scope!=='object'||!Number.isSafeInteger(tick)||tick<0||pvp!==false||script!==false||practice!==false)
    return none('BAD_SCOPE',banked);
 if(tier===PRACTICE_ONLY[role][0])return none('UNCHANGED_PRACTICE_ONLY',banked);
 if(p.level<tier)return none('LOCKED',banked);
 const branch=value(p.choices,String(tier));
 if(branch!=='A'&&branch!=='B')return none('UNSELECTED',banked);
 const variant=PROPOSALS[role][tier]?.[branch==='A'?0:1];
 if(!variant||value(event,'profile')!==variant.profile||value(event,'phase')!==variant.phase)return none('WRONG_ACTION',banked);
 let a;
 try{a=exactAuthority({role,tier,actor,id,target,scope,tick,profile:variant.profile,phase:variant.phase,profileSnapshot});}
 catch{return none('AUTHORITY_REFUSED',banked);}
 if(!a||value(a,'event')!==event||value(a,'profileSnapshot')!==profileSnapshot||value(a,'scope')!==scope
    ||value(a,'authenticated')!==true||value(a,'admittedPvE')!==true||value(a,'currentLedger')!==true
    ||value(a,'proposedActionOnly')!==true)return none('AUTHORITY_REFUSED',banked);
 const facts=value(a,'facts');
 if(value(event,'role')!==role||value(event,'tier')!==tier||value(event,'actor')!==actor||value(event,'id')!==id
    ||value(event,'target')!==target||value(event,'scope')!==scope||value(event,'tick')!==tick||value(event,'scripted')!==false
    ||value(event,'practice')!==false||value(event,'pvp')!==false||value(event,'profile')!==variant.profile||value(event,'phase')!==variant.phase)
    return none('STALE_DURING_RESOLUTION',banked);
 if(!variant.tests.every(k=>value(facts,k)===true))return none('CONDITION_FAILED',banked);
 const self=ownerOps.has(variant.op)||(role===W&&variant.op==='shorten_ordinary_slow_ticks');
 const plan=Object.freeze({role,tier,branch,actor,target:self?actor:target,
   event:id,tick,skill:variant.profile,phase:variant.phase,name:variant.name,op:variant.op,amount:variant.amount,
   source:'unapproved_private_candidate',budget:'one_exact_event_no_stack',clamp:clamps[variant.op]});
 return Object.freeze({status:'PROPOSED_ONLY',banked,plan});
}

/** Source invariant, used for future explicit review; no registration or data update. */
export function auditProposal(){
 if(JSON.stringify(TALENT)!=='[2,4,7,10]'||JSON.stringify(XP)!=='[0,1,3,6,10,15,21,28,36,45]')throw Error('re-review canonical ledger');
 const names=new Set(), uniqueDispatch=new Set();let rows=0;
 for(const role of S){
  for(const tier of TALENT){
   const duo=PROPOSALS[role][tier];
   if(tier===PRACTICE_ONLY[role][0]){if(duo)throw Error('practice shadowed');continue;}
   if(!duo||duo.length!==2)throw Error('missing role tier');
   for(const v of duo){
    if(names.has(v.name)||v.tests.length===0||!Object.hasOwn(clamps,v.op)||!Number.isInteger(v.amount)||v.amount<=0||v.amount>20)throw Error('invalid effect');
    names.add(v.name);
   }
   if(duo[0].profile!==duo[1].profile||duo[0].phase!==duo[1].phase)throw Error('branches of one tier must share dispatch');
   const key=role+':'+duo[0].profile+':'+duo[0].phase;
   if(uniqueDispatch.has(key))throw Error('different tiers may not share a receipt phase');
   uniqueDispatch.add(key);rows++;
  }
 }
 return Object.freeze({selectableRoles:S.length,reservedGuardian:false,rows,choices:names.size,
  knownPractice:5,canonicalSpendable:TALENT.length,unspentAtCap:XP.length-1-TALENT.length,activated:false});
}
