// Exact private caller only. No self-launch, capabilities grant, stock injection or forced effect success.
import assert from 'node:assert/strict';
const BASE='d209f6897a45d73297724e890e5ddf1a05b7ccc4b1ff07c0f857def9ff774296';
const SELECT='eb311fd7cb1db6dd3c40238f13bb6ba30d24ef1ea5bbfe56ab81519ace2a0cc2';
const LINK='4fc2280df88eea19da4e0fb7d918b4c48b32229b7f3012254bfee7e0bc2fc3a4';
const BENCH='d328757e0e30ac5af6b3279d0acfed93701245a909a6d7d39ec59c45bc6508d6';
const COURT=[-1175.5,116,-501.5];
const OTHER=[-1174.5,116,-501.5];
const START=[-1284.5,108,-472.5];
const TREES=[[-1253,107,-434,1,0],[-1294,102,-421,0,1],[-1251,101,-377,1,0]];
const S='origins_private_guardian_selection', K='origins_private_guardian_training_shield';
const G='origins_private_guard_link';
const OBJ=['owzp_class','owzp_lv','owzp_xp','owzp_pt','owzp_t2','owxw_r1','owze_dur'];
const stock=bot=>bot.inventory.items().filter(i=>i.name==='stick'
  && i.componentMap?.get('custom_model_data')?.data===423211
  && i.componentMap?.get('custom_data')?.data?.value?.stillwing?.value?.timber?.value===1);
const grade=item=>item.componentMap?.get('custom_data')?.data?.value?.stillwing?.value?.quality?.value;
const qty=(bot,q)=>stock(bot).filter(i=>!q||grade(i)===q).reduce((n,i)=>n+i.count,0);
const shields=bot=>bot.inventory.items().filter(i=>i.name==='shield');
const pause=ms=>new Promise(resolve=>setTimeout(resolve,ms));
export function requireGuardianSlice(manifest) {
  assert.deepEqual(manifest,{
    base_class_sha256:'3f07d0774414b281cdfc61cced1f497a231584621e550c6f581ea1928c3e98e5',
    eula_written:false,exact_base_sha256:BASE,game_started:false,guard_link_sha256:LINK,
    load_default_off:true,pack_count:20,selection_sha256:SELECT,training_shield_sha256:BENCH
  },'not the exact prepared three-addon Guardian slice');
}
export const DISABLED='You cannot trigger this objective yet';
export function triggerOutcome(lines,objective,value,expected='Triggered') {
  if(lines.some(line=>line.includes(DISABLED))) return 'disabled';
  const acknowledgment='Triggered ['+objective+'] (set value to '+value+')';
  if(!lines.some(line=>line.includes(acknowledgment))) return 'pending';
  if(expected===DISABLED) return 'unexpected-acceptance';
  return expected==='Triggered'||lines.some(line=>line.includes(expected))?'accepted':'pending-receipt';
}
export async function earnedGuardianSlice({manifest,guardian,ally,command,score,waitUntil,logIndex,consoleLine}) {
  // Caller must physically verify manifest ZIP hashes and default-OFF before launching this scenario.
  requireGuardianSlice(manifest);
  const a=guardian.bot, b=ally.bot, caster=a.username, receiver=b.username;
  assert.notEqual(caster,receiver);
  const want=(who,o,v)=>waitUntil(async()=>await score(who,o)===v,who+' '+o+'='+v);
  const ledger=who=>Promise.all(OBJ.map(o=>score(who,o)));
  for(const [name,objective] of [['#armed','owgs_gate'],['#scope','owgs_gate'],
    ['#armed','owgb_gate'],['#armed','owgl_gate']]) await want(name,objective,0);
  // The entry and ordinary five-role adapter are armed by the existing isolated host.
  const triggerReceipts=[];
  async function trigger(bot,obj,n,match='Triggered') {
    const lines=[];
    const take=l=>lines.push(String(l));
    const who=bot.username;
    const optional=/^ow(?:gb_order|gl_use|gs_select)$/.test(obj);
    bot.on('messagestr',take);
    try{
      if(optional && match!==DISABLED) await want(who,obj,0); // server enabled it after scope/arm.
      bot.chat('/trigger '+obj+' set '+n);
      await waitUntil(()=>{
        const observed=triggerOutcome(lines,obj,n,match);
        if(observed==='unexpected-acceptance'||(observed==='disabled'&&match!==DISABLED))
          assert.fail(who+' '+obj+' wrong trigger outcome '+observed+'; recent client messages: '+JSON.stringify(lines.slice(-6)));
        return observed==='accepted'||(observed==='disabled'&&match===DISABLED);
      },who+' '+obj+' exact accepted/disabled witness; expected '+match);
      triggerReceipts.push({who,obj,n,expected:match,transport:match===DISABLED?'disabled':'accepted'});
    }catch(error){
      throw new Error(error.message+'; captured client chat: '+JSON.stringify(lines.slice(-8)),{cause:error});
    }finally{bot.off('messagestr',take);}
  }
  let scopeId=0;
  async function onsite(bot,[x,y,z],scope,objective) {
    const who=bot.username, marker='QA_GUARD_NATIVE_SCOPE_'+(++scopeId);
    const from=logIndex();
    await waitUntil(async()=>{
      command(`execute as ${who} at @s if entity @s[type=minecraft:player,gamemode=adventure,nbt={OnGround:1b,DeathTime:0s},x=${x},y=${y},z=${z},distance=..0.2] if function ${scope} run say ${marker}`);
      return await score(who,objective)===0;
    },who+' '+objective+' ready at reviewed feet');
    await consoleLine(from,l=>l.includes(marker),who+' authoritative selector scope '+scope);
  }
  async function at(bot,x,y,z) {
    command(`tp ${bot.username} ${x} ${y} ${z}`);
    await waitUntil(()=>bot.entity.onGround&&Math.hypot(bot.entity.position.x-x,
      bot.entity.position.y-y,bot.entity.position.z-z)<.15,'reviewed native feet');
    await pause(250);
  }
  for(const bot of [a,b]){
    await waitUntil(()=>bot.entity&&bot.game.gameMode==='adventure','native ordinary session');
    await trigger(bot,'owca_input',1,'Choose your home sanctuary');
    await trigger(bot,'owca_input',10,'Home bound: Stillwing Sanctuary');
    await want(bot.username,'owz_realm',1);
    await want(bot.username,'owz_entry_safe',0);
    await waitUntil(()=>bot.entity.onGround,'natural sanctuary arrival');
  }
  await at(a,...COURT); await at(b,...OTHER);
  await trigger(a,'owpa_pick',6,'Guardian is reserved for private testing');
  assert.ok([null,0].includes(await score(caster,'owzp_class')));
  await trigger(b,'owpa_pick',2,'Class chosen: Rogue');
  await trigger(a,'owgs_select',6,DISABLED);
  command('scoreboard players set #scope owgs_gate 84196');
  command(`execute as ${caster} at @s run function ${S}:operator/arm`);
  await want('#armed','owgs_gate',1);
  await trigger(b,'owgs_select',6,DISABLED);
  await onsite(a,COURT,S+':scope','owgs_select');
  await trigger(a,'owgs_select',6,'Private Legacy Guardian trial accepted.');
  assert.deepEqual((await ledger(caster)).slice(0,5),[6,1,0,0,0]);
  await trigger(a,'owgs_select',6,DISABLED);
  for(const f of ['tool_issue:operator/arm','frostpine:operator/arm','repair_kit:operator/arm',
    'contract:operator/arm_onboarding','talents:operator/arm']) command('function origins_canonical_'+f);
  command('scoreboard players set #articuno owxw_gate 1');
  assert.equal(qty(a),0); assert.equal(shields(a).length,0);
  await trigger(a,'owxt_tool',1);
  await want(caster,'owze_dur',12);
  await waitUntil(()=>a.inventory.items().some(i=>i.name==='wooden_axe'),'ordinary issued axe delivery');
  await a.equip(a.inventory.items().find(i=>i.name==='wooden_axe'),'hand');
  await trigger(a,'owxw_contract',2);
  await want(caster,'owxw_r1',1);
  await at(a,...START);
  await want(caster,'owxw_r1',2);
  assert.deepEqual((await ledger(caster)).slice(0,6),[6,2,1,1,0,2]);
  await trigger(a,'owtal_tree',21,'Level 2 branch A saved.');
  assert.deepEqual((await ledger(caster)).slice(0,6),[6,2,1,0,1,2]);
  await at(a,...COURT);
  command('function '+K+':operator/arm');
  await want('#armed','owgb_gate',1);
  await onsite(a,COURT,K+':scope','owgb_order');
  await trigger(a,'owgb_order',1,'Bring three genuine Frostpine Timber');
  assert.equal(shields(a).length,0);
  for(const [n,[x,y,z,dx,dz]] of TREES.entries()){
    await at(a,x+.5,y,z+.5);
    const lookup=()=>Object.values(a.entities).find(e=>e.name==='interaction'
      &&Math.hypot(e.position.x-x-.5-.31*dx,e.position.y-y,e.position.z-z-.5-.31*dz)<.22);
    await waitUntil(()=>Boolean(lookup()),'actual Frostpine rooted interaction');
    for(let hit=1;hit<=3;hit++){
      const node=lookup(); assert.ok(node);
      await a.lookAt(node.position.offset(0,.58,0),true);
      a.attack(node);
      await want(caster,'owze_dur',12-3*n-hit);
      await pause(970); // deliberately outside the 8–14-tick quality window for Q1.
    }
    await waitUntil(()=>qty(a)===n+1,'exact one stock payout from actual instance');
  }
  assert.ok(qty(a,1)>=1,'at least one genuine Q1; do not substitute/retag stock');
  await at(a,...COURT);
  await onsite(a,COURT,K+':scope','owgb_order');
  const before=await ledger(caster);
  // Full inventory QA filler is inert cobblestone only, disclosed; no recipe stock or progression.
  assert.equal(a.inventory.items().some(i=>i.name==='cobblestone'),false);
  for(const [group,max] of [['hotbar',9],['inventory',27]])
    for(let n=0;n<max;n++) command(`execute unless items entity ${caster} ${group}.${n} * run item replace entity ${caster} ${group}.${n} with minecraft:cobblestone 64`);
  await waitUntil(()=>a.inventory.slots.slice(9,45).every(Boolean),'real full ordinary inventory');
  const clearIndex=a.inventory.slots.findIndex((i,n)=>n>=9&&n<36&&i?.name==='cobblestone');
  assert.ok(clearIndex>=9);
  await trigger(a,'owgb_order',1,'Free a normal inventory slot.');
  assert.equal(qty(a),3); assert.equal(shields(a).length,0);
  command(`item replace entity ${caster} inventory.${clearIndex-9} with minecraft:air`);
  await waitUntil(()=>!a.inventory.slots[clearIndex],'exact one space freed');
  await trigger(a,'owgb_order',1,'Training shield made.');
  await waitUntil(()=>a.inventory.slots[clearIndex]?.name==='shield'&&qty(a)===2,'actual shield and repair stock');
  await trigger(a,'owgb_order',1,'One training shield was already made');
  assert.equal(qty(a),2); assert.equal(shields(a).length,1);
  assert.deepEqual(await ledger(caster),before);
  command(`clear ${caster} minecraft:cobblestone`);
  await waitUntil(()=>!a.inventory.items().some(i=>i.name==='cobblestone'),'filler removed only');
  await a.equip(shields(a)[0],'off-hand');
  const shieldLog=logIndex();
  command(`execute if items entity ${caster} weapon.offhand minecraft:shield run say QA_GUARD_REAL_OFFHAND`);
  await consoleLine(shieldLog,l=>l.includes('QA_GUARD_REAL_OFFHAND'),'server native shield offhand');
  async function nativeEffect(name,present) {
    const from=logIndex(), marker='QA_GUARD_EFFECT_'+name+'_'+(present?'YES':'NO');
    command(`execute ${present?'if':'unless'} data entity ${name} active_effects[{id:"minecraft:resistance"}] run say ${marker}`);
    await consoleLine(from,l=>l.includes(marker),marker);
  }
  await nativeEffect(caster,false); await nativeEffect(receiver,false);
  command('function '+G+':operator/arm');
  await want('#armed','owgl_gate',1);
  await onsite(a,COURT,G+':scope','owgl_use');
  await onsite(b,OTHER,G+':scope','owgl_use');
  await trigger(b,'owgl_use',1,'You volunteered to receive Guard Link');
  await trigger(a,'owgl_use',3); // no crouch, refusal.
  await pause(250);
  await nativeEffect(receiver,false);
  assert.ok([0,null].includes(await score(caster,'owgl_cool')));
  await trigger(b,'owgl_use',2);
  a.setControlState('sneak',true);
  try {
    await pause(250);
    await trigger(a,'owgl_use',3,'Guard Link needs exactly one nearby eligible volunteer');
    await nativeEffect(receiver,false); await nativeEffect(caster,false);
    await trigger(b,'owgl_use',1,'You volunteered to receive Guard Link');
    await trigger(a,'owgl_use',3,'Guard Link sent to the volunteer.');
    await nativeEffect(receiver,true); await nativeEffect(caster,false);
    assert.ok(await score(caster,'owgl_cool')>0);
    assert.equal(await score(receiver,'owgl_consent'),null);
    await trigger(b,'owgl_use',1,'You volunteered to receive Guard Link');
    await pause(2250); await nativeEffect(receiver,false);
    await trigger(a,'owgl_use',3);
    await pause(250); await nativeEffect(receiver,false);
    assert.ok(await score(caster,'owgl_cool')>0);
    assert.ok(await score(receiver,'owgl_consent')>0);
    await want(caster,'owgl_cool',0);
    await trigger(a,'owgl_use',3,'Guard Link sent to the volunteer.');
    await nativeEffect(receiver,true); await nativeEffect(caster,false);
  } finally {a.setControlState('sneak',false);}
  assert.deepEqual(await ledger(caster),before);
  for(const namespace of [G,K,S]) command('function '+namespace+':operator/disarm');
  for(const objective of ['owgl_gate','owgb_gate','owgs_gate']) await want('#armed',objective,0);
  return {source:BASE,selection:SELECT,bench:BENCH,guardLink:LINK,legacyNativeSelection:true,
    earnedL2Xp1AndChosenA:true,stockEarned:3,repairStockRetained:2,onePlainShield:true,
    capacityAndReplayRefused:true,stanceConsentCooldownAndRecast:true,ordinaryCheckpointsTeleported:true,
    nativeEffectsOnly:true,authenticatedCobblemon:false,triggerReceipts};
}
