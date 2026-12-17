// Exact private replacement only. Console moves actors and opens reviewed
// guards; the native service and talent/attack triggers own all progression.
const NS='origins_canonical_drills';
const A='QAGuardA', B='QAGuardB';
const APPROACH=[-1284.5,108,-472.5];
const PADS={ [A]:[-1293.5,105,-454.5], [B]:[-1292.5,105,-454.5] };
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const distance=(p,[x,y,z])=>p?Math.hypot(p.x-x,p.y-y,p.z-z):Infinity;
const PROGRESSION=['owzp_class','owzp_lv','owzp_xp','owzp_pt','owzp_t2','owzp_t4','owzp_t7','owzp_t10',
  'owxw_r1','owxw_xp_step','owz_realm','owpa_home','owpa_slot1','ocs_stage','ocs_nonce'];

export async function frontGuardTalents({a,b,home,command,enable,score,check,waitUntil,confirmStance,noDummy}) {
  const read=(bot,key)=>score(bot.username,key);
  const cooldown=bot=>read(bot,'owad_cool').then(n=>n??0);
  const id=bot=>bot.registry.effectsByName.Resistance.id;
  const resistance=bot=>bot.entity.effects[id(bot)];
  const checkNames=()=>check(a.username===A&&b.username===B&&[a,b].every(q=>q.game.gameMode==='adventure'),
    'two independently adopted Warrior Adventure clients');
  async function stance(bot,target) {
    let last=Date.now();
    const forced=()=>last=Date.now();
    bot.on('forcedMove',forced);
    try {
      command(`tp ${bot.username} ${target.join(' ')}`);
      await waitUntil(()=>distance(bot.entity?.position,target)<.25&&bot.entity.onGround&&Date.now()-last>350,
        bot.username+' physically grounded at reviewed setup stance',22000);
      await confirmStance(bot.username,target);
    } finally {bot.off('forcedMove',forced);}
  }
  async function request(bot,obj,n,expected) {
    const messages=[];
    const listen=message=>messages.push(String(message));
    bot.on('messagestr',listen);
    try {
      bot.chat(`/trigger ${obj} set ${n}`);
      await waitUntil(()=>messages.some(l=>l.includes('Triggered')&&l.includes(obj)),bot.username+' admitted '+obj+' '+n,4500);
      if(expected) await waitUntil(()=>messages.some(l=>l.includes(expected)),bot.username+' received '+expected,4500);
    } finally {bot.off('messagestr',listen);}
  }
  async function profile(bot) {
    const result={};
    for (const key of PROGRESSION) result[key]=(await read(bot,key))??0;
    return result;
  }
  async function point(bot) {
    check(await read(bot,'owzp_class')===1&&await read(bot,'owzp_lv')===1&&await read(bot,'owzp_xp')===0&&await read(bot,'owzp_pt')===0,
      'fresh native Warrior has no points');
    await stance(bot,home);
    await waitUntil(async()=>await read(bot,'owz_entry_safe')===0,bot.username+' sanctuary invulnerability ends');
    await request(bot,'owxw_contract',2,'Follow the road');
    check(await read(bot,'owxw_r1')===1&&await read(bot,'owzp_lv')===1,'first service started but no point until route');
    await stance(bot,APPROACH);
    await waitUntil(async()=>await read(bot,'owzp_lv')===2,bot.username+' exact physical first-service approach earned L2');
    check(await read(bot,'owxw_r1')===2&&await read(bot,'owxw_xp_step')===1&&await read(bot,'owzp_xp')===1&&await read(bot,'owzp_pt')===1,
      'one real earned point and one XP from Stillwing approach milestone, no later milestones visited');
    return { class:'Warrior',starterServiceApproach:true,rank:2,xp:1,point:1,completedService:false };
  }
  async function cast(bot,duration) {
    check(!resistance(bot),'no preexisting Resistance before requested cast on '+bot.username);
    const events=[];
    const effect=(entity,value)=>{if(entity.id===bot.entity.id&&value.id===id(bot)) events.push(value);};
    bot.on('entityEffect',effect);
    try {
      await request(bot,'owad_use',1,'Your self-effect was applied.');
      const observed=await waitUntil(()=>events[0],bot.username+' native resistance packet',4500);
      check(events.length===1&&observed.duration===duration&&observed.amplifier===0,
        bot.username+' resistance should be '+duration+' ticks, saw '+JSON.stringify(events));
      return { duration:observed.duration, amplifier:observed.amplifier };
    } finally {bot.off('entityEffect',effect);}
  }
  async function denied(bot) {
    const effects=[];
    const watch=(entity,e)=>{if(entity.id===bot.entity.id&&e.id===id(bot)) effects.push(e);};
    bot.on('entityEffect',watch);
    try {
      await request(bot,'owad_use',1,'Your starter drill is still recovering.');
      await sleep(140);
      check(!effects.length,'an accepted-but-denied recast must not renew Resistance');
    } finally {bot.off('entityEffect',watch);}
  }
  async function ready(bot) {
    await waitUntil(async()=>await cooldown(bot)===0,bot.username+' native cooldown naturally reached zero',20000);
    await waitUntil(()=>!resistance(bot),bot.username+' Resistance ended by native packet',4500);
  }
  async function choose(bot,branch) {
    const n=branch==='A'?1:2;
    await request(bot,'owtal_tree',1,'Unspent points: 1');
    await request(bot,'owtal_tree',20+n,`Level 2 branch ${branch} saved. One point spent.`);
    check(await read(bot,'owzp_t2')===n&&await read(bot,'owzp_pt')===0,'real permanent branch, exactly one point spent');
    await request(bot,'owtal_tree',20+(3-n));
    await sleep(220);
    check(await read(bot,'owzp_t2')===n&&await read(bot,'owzp_pt')===0,'accepted repeat cannot replace branch or overdraw point');
    return branch;
  }
  checkNames();
  check(await score('#armed','owgt_gate')===0&&await score('#armed','owad_gate')===0&&await score('#talents','owtal_gate')===0,
    'all optional candidate gates loaded but still OFF');
  await enable('origins_canonical_contract:operator/arm_onboarding');
  command('scoreboard players set #articuno owxw_gate 1'); // exactly the existing test gate, not a player ledger
  await waitUntil(async()=>await score('#articuno','owxw_gate')===1,'native Stillwing service gate opt-in');
  const earned=[await point(a),await point(b)];
  for(const bot of [a,b]) {
    await stance(bot,PADS[bot.username]);
    check(bot.blockAt(bot.entity.position.offset(0,-1,0))?.name==='andesite'&&
      bot.blockAt(bot.entity.position)?.name==='air'&&bot.blockAt(bot.entity.position.offset(0,1,0))?.name==='air',
      'exact loaded, dry baked Frostpine guard pad');
    await waitUntil(()=>!resistance(bot),bot.username+' arrival protection expired');
  }
  await noDummy();
  await enable(NS+':operator/arm_baked');
  await enable('origins_canonical_talents:operator/arm');
  let defaultOff,unchosen,branches;
  try {
    check(await score('#baked','owad_gate')===1&&await score('#armed','owgt_gate')===0,'base drills on, replacement effects still OFF');
    for(const bot of [a,b]) await request(bot,'owad_use',2,'Front Guard Drill · Use /trigger owad_use set 1');
    defaultOff=await Promise.all([cast(a,40),cast(b,40)]);
    await ready(a); await ready(b);
    await enable(NS+':talent/arm');
    check(await score('#armed','owgt_gate')===1&&await read(a,'owzp_t2')===0,'replacement enabled but branch still unchosen');
    unchosen=await cast(a,40);
    await ready(a);
    await choose(a,'A'); await choose(b,'B');
    const before=[await profile(a),await profile(b)];
    const inventories=[a,b].map(bot=>JSON.stringify(bot.inventory.items().map(item=>[item.slot,item.name,item.count])));
    const [AEffect,BEffect]=await Promise.all([cast(a,60),cast(b,40)]);
    const initialA=await cooldown(a),initialB=await cooldown(b);
    check(initialA>=168&&initialA<=180&&initialB>=148&&initialB<=160&&initialA-initialB>=15&&initialA-initialB<=27,
      'native simultaneous cooldown snapshots A/B '+initialA+'/'+initialB);
    await Promise.all([denied(a),denied(b)]);
    await ready(b);
    const bReadyA=await cooldown(a);
    check(bReadyA>=10&&bReadyA<=25,'B ready while A still recovering by about 20 native ticks: '+bReadyA);
    const [secondB]=await Promise.all([cast(b,40),denied(a)]);
    check(await cooldown(a)>0,'A stayed on cooldown during the B-only recast');
    await ready(a);
    const secondA=await cast(a,60);
    for(const [i,bot] of [a,b].entries()) {
      check(JSON.stringify(await profile(bot))===JSON.stringify(before[i]),'no progression or dungeon authority change from guarded cast');
      check(inventories[i]===JSON.stringify(bot.inventory.items().map(item=>[item.slot,item.name,item.count])),'no inventory payout');
      check(await read(bot,'owad_outcome')===2&&await read(bot,'owad_hit')===0,'pure self-effect without target damage');
    }
    await noDummy();
    branches={a:{chosen:'A',first:AEffect,second:secondA,cooldownNearStart:initialA},
      b:{chosen:'B',first:BEffect,second:secondB,cooldownNearStart:initialB},
      aRemainingWhenBReady:bReadyA,earlyAttemptsBothDenied:true,bRecastWhileAStillDenied:true};
  } finally {
    await enable(NS+':talent/disarm');
    await enable(NS+':operator/disarm');
    await enable('origins_canonical_talents:operator/disarm');
  }
  check(await score('#armed','owgt_gate')===0&&await score('#armed','owad_gate')===0&&await score('#baked','owad_gate')===0&&
    await score('#talents','owtal_gate')===0,'all trial/drill/talent gates restored OFF');
  return { actors:[A,B],earned,defaultOff,unchosen,branches,legitimateNativeTalentChoices:true,
    branchReplaysDenied:true,pads:PADS,placementOnly:true,dummySpawned:false,XPOrPointsInjected:false,
    xpAndInventoryPreserved:true,scopedPrivateCandidate:true,canonicalBalanceApproved:false,realCobblemonCombat:false,disarmed:true };
}
