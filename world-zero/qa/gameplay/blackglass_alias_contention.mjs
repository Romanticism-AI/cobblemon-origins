// Two live offline-mode Vanilla clients, distinct faces of the same approved
// Dry Fan slot. Console only prepares hosts and places test actors.
const HOME=[-895.5,104,673.5];
const PRIMARY={feet:[-968,91,675],host:[-967,91,675]};
const ALIAS={feet:[-995,88,655],host:[-994,88,655]};
const TAIL={feet:[-1018,95,726],host:[-1019,95,726]};
const SLOT='#dry_fan';
const ACTORS=['QAMoltres','QAMoltres2'];
const NS='origins_canonical_blackglass:operator/';
const sleep=ms=>new Promise(ok=>setTimeout(ok,ms));
const dist=(p,[x,y,z])=>p?Math.hypot(p.x-x,p.y-y,p.z-z):Infinity;
const center=([x,y,z])=>[x+.5,y,z+.5];
const marker=({feet:[x,y,z],host:[hx,,hz]})=>[x+.5+.32*(hx-x),y,z+.5+.32*(hz-z)];
const hasModel=(item,base,model)=>item?.name===base&&
  item.componentMap?.get('custom_model_data')?.data===model&&item.componentMap?.has('custom_data');
const amount=b=>b.inventory.items().filter(i=>hasModel(i,'raw_copper',423233)).reduce((s,i)=>s+i.count,0);

export async function prepareBlackglassAlias({command,enable,score,check}) {
  check(await score('#armed','owxb_gate')===0&&await score('#armed','owxb_alias')===0,'both replacement gates load OFF');
  await enable('origins_canonical_tool_issue:operator/arm');
  const sites=[{feet:[-1077,99,664],host:[-1077,99,665]},
               {feet:[-1032,94,713],host:[-1031,94,713]},PRIMARY,ALIAS,TAIL];
  const chunks=[...new Set(sites.flatMap(({feet,host})=>[feet,host]).map(([x,,z])=>`${Math.floor(x/16)*16} ${Math.floor(z/16)*16}`))];
  for(const c of chunks) command('forceload add '+c);
  try {
    for (const purpose of ['place_hosts','place_alias_hosts']) {
      for(let i=0;i<12;i++) {
        try { await enable(NS+purpose); break; }
        catch(e) {
          if(i===11||!String(e).includes('returned 0')) throw e;
          await sleep(350);
        }
      }
    }
    await enable(NS+'arm');
    await enable(NS+'arm_aliases');
    check(await score('#armed','owxb_gate')===1&&await score('#armed','owxb_alias')===1,'private replacement explicitly armed');
  } finally { for(const c of chunks) command('forceload remove '+c); }
}

export async function blackglassAliasContention({primary,alternate,command,enable,score,check,waitUntil}) {
  const sides=[{bot:primary,site:PRIMARY,cues:{happy_villager:0,smoke:0}},{bot:alternate,site:ALIAS,cues:{happy_villager:0,smoke:0}}];
  const player=(s,o)=>score(s.bot.username,o);
  const node=o=>score(SLOT,o);
  const waitNode=(o,n,ms)=>waitUntil(async()=>await node(o)===n,`shared slot ${o}=${n}`,ms);
  const ids=[];
  for(const [i,s] of sides.entries()) {
    const b=s.bot;
    check(b.username===ACTORS[i]&&b.game.gameMode==='adventure','both actual unprivileged Adventure clients');
    check(await player(s,'owz_realm')===3&&await player(s,'owzp_lv')===1&&await player(s,'owzp_xp')===0,'native Moltres profile before gathering');
    check(!b.inventory.items().length,'fresh inventory, no manufactured tool or ore');
    b.chat('/trigger owxt_tool set 1');
    await waitUntil(async()=>await player(s,'owrh_uses3')===12,b.username+' issues one genuine pick');
    const pick=await waitUntil(()=>b.inventory.items().find(i=>hasModel(i,'wooden_pickaxe',423232)),b.username+' authentic pick');
    await b.equip(pick,'hand');
    await waitUntil(()=>hasModel(b.heldItem,'wooden_pickaxe',423232),b.username+' equipped pick');
    ids.push(await player(s,'owrh_id'));
  }
  check(ids.every(i=>Number.isInteger(i)&&i>0)&&ids[0]!==ids[1],'two unique issued worker identities');
  async function at(s,point) {
    command(`tp ${s.bot.username} ${point.join(' ')}`);
    await waitUntil(()=>dist(s.bot.entity.position,point)<.3,s.bot.username+' reached fixture footing');
  }
  function lookUp(s) {
    return Object.values(s.bot.entities).find(e=>e.name==='interaction'&&dist(e.position,marker(s.site))<.2);
  }
  async function swing(s) {
    const e=await waitUntil(()=>lookUp(s),s.bot.username+' has its physical marker');
    check(dist(s.bot.entity.position,center(s.site.feet))<.75,'actor remains within authentic work stance');
    await s.bot.lookAt(e.position.offset(0,.58,0),true);
    s.bot.attack(e);
  }
  async function reject(s,text) {
    const seen=[];
    const packet=p=>seen.push(JSON.stringify(p));
    const action=m=>seen.push(String(m));
    s.bot._client.on('action_bar',packet);
    s.bot.on('actionBar',action);
    try {
      await swing(s);
      await waitUntil(()=>seen.some(m=>m.includes(text)),s.bot.username+' witnessed actual '+text,4000);
    } finally {
      s.bot._client.off('action_bar',packet);
      s.bot.off('actionBar',action);
    }
  }
  async function cue(name) {
    // Observe wire-level particle delivery at both exact marker origins,
    // not a claim about graphics rendered on a monitor.
    try {
      return await waitUntil(()=>sides.every(s=>s.cues[name]>0),name+' packets on both known faces',2400);
    } catch(e) {
      if(!String(e).includes('Timeout: '+name)) throw e;
      return false;
    }
  }
  for(const s of sides) {
    s.listen=particle=>{
      const [x,y,z]=marker(s.site);
      const name=particle.name;
      if(name in s.cues&&dist(particle.position,[x,y+(name==='smoke'?.3:.5),z])<.09) s.cues[name]++;
    };
    s.bot.on('particle',s.listen);
  }
  const [a,b]=sides;
  try {
    for(const s of sides) await at(s,center(s.site.feet));
    await waitUntil(()=>lookUp(a)&&lookUp(b),'two actual interaction markers on distinct work faces');
    check(lookUp(a).id!==lookUp(b).id,'primary/alias are physically distinct entities');
    await waitNode('owxb_due',0);
    const initiallyReady=await cue('happy_villager');
    await swing(a);
    await waitNode('owxb_owner',ids[0]);
    await waitNode('owxb_hits',1);
    await reject(b,'Claimed by another worker');
    check(amount(b.bot)===0&&await player(b,'owrh_uses3')===12,'actual losing bidder obtains no ore and spends no uses');
    await waitNode('owxb_hits',1);
    for(const hit of [2,3]) {
      await sleep(460);
      await swing(a);
      if(hit===2) await waitNode('owxb_hits',2);
    }
    await waitUntil(()=>amount(a.bot)===1,'primary wins one actual material');
    check(amount(b.bot)===0&&await player(a,'owrh_uses3')===9,'only primary spends the expected three uses');
    const due=await node('owxb_due');
    check(due>0,'one shared recovery began');
    await reject(a,'Blackglass vein');
    await reject(b,'Blackglass vein');
    check(amount(a.bot)===1&&amount(b.bot)===0&&await player(a,'owrh_uses3')===9
      &&await player(b,'owrh_uses3')===12,'depletion rejected both without extra cost');
    const depletedCues=await cue('smoke');
    for(const s of sides) s.cues.happy_villager=0;
    // No time advancement, marker reset, wear or inventory commands.
    await waitNode('owxb_due',0,65000);
    check((await score('#global','owxb_now'))>=due,'authoritative clock reached the original recovery deadline');
    const regrownCues=await cue('happy_villager');
    await swing(b);
    await waitNode('owxb_owner',ids[1]);
    await waitNode('owxb_hits',1);
    await reject(a,'Claimed by another worker');
    check(amount(a.bot)===1&&await player(a,'owrh_uses3')===9,'former winner now blocked on primary');
    for(const hit of [2,3]) {
      await sleep(460);
      await swing(b);
      if(hit===2) await waitNode('owxb_hits',2);
    }
    await waitUntil(()=>amount(b.bot)===1,'alternate wins one actual material after shared renewal');
    check(amount(a.bot)===1&&await player(b,'owrh_uses3')===9,'exactly one award each through distinct faces');
    check(await player(a,'owzp_xp')===0&&await player(b,'owzp_xp')===0,'ordinary gathering minted no class XP');
    return {twoNonOpClients:true,separatePhysicalMarkers:true,sharedSlot:'dry_fan',
      firstCrossFaceClaimDenied:true,losingWear:0,losingCopper:0,
      firstExclusiveAward:true,bothFacesDepleted:true,naturalRegrowth:true,
      alternateExclusiveAward:true,awardCountPerClient:1,teleportSetup:true,walked:false,
      visuals:{initialReadyPacketsBoth:initiallyReady,depletedSmokePacketsBoth:depletedCues,
        regrownReadyPacketsBoth:regrownCues,renderedClient:false}};
  } finally {
    for(const s of sides) s.bot.off('particle',s.listen);
    await at(a,HOME);
    await at(b,HOME);
    await enable(NS+'disarm_aliases');
  }
}
