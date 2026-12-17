// Opt-in native Zapdos scenario on the disposable Java 1.21.1 loopback fixture.
// Console only arms approved packs, plants approved terrain hosts without a
// connected client, and positions the unprivileged test character at reviewed
// sites. No inventory, XP, profession, or wear ledger is written by console.
const BOT = 'QAZapdos';
const HOME = [672, 79, 290];
// Points from the exact canonical first-service proof in the rehearsal.
const CONTRACT_POINTS = {approach:[919,69,615],margin:[959,67,612]};
const PATCHES = [
  {feet:[923,70,568],host:[923,70,567]},
  {feet:[928,71,580],host:[929,71,580]},
  {feet:[944,71,570],host:[943,71,570]},
];
const sleep = ms => new Promise(resolve => setTimeout(resolve,ms));
const dist = (p,[x,y,z]) => p ? Math.hypot(p.x-x,p.y-y,p.z-z) : Infinity;
const centered = ([x,y,z]) => [x+.5,y,z+.5];
const marker = ({feet:[x,y,z],host:[hx,,hz]}) => [x+.5+.33*(hx-x),y,z+.5+.33*(hz-z)];
const CLEAR = 'Need 2 authentic Stormfern Fiber Q1 or better.';
const UNQUALIFIED = 'Practice Artisan here before crafting Q2.';
const matches = (item,name,model) => item.name===name &&
  item.componentMap?.get('custom_model_data')?.data===model &&
  item.componentMap?.has('custom_data');

export async function prepareStormfern({command,enable,score,waitUntil}) {
  await enable('origins_canonical_tool_issue:operator/arm');
  const src='origins_canonical_stormfern:operator/';
  command('forceload add 923 567 944 580');
  try {
    for (let i=0;i<12;i++) {
      try { await enable(src+'plant'); break; }
      catch (e) {
        if (i===11 || !String(e).includes('returned 0')) throw e;
        await sleep(350);
      }
    }
    await enable(src+'arm');
  } finally { command('forceload remove 923 567 944 580'); }
  command('scoreboard players set #zapdos owrp_gate 1');
  await waitUntil(async ()=>(await score('#zapdos','owrp_gate'))===1,'Stormlee workshop gate armed');
}

export async function stormfernMastery({bot,command,score,check,waitUntil,firstService=false}) {
  check(bot.username===BOT && bot.game.gameMode==='adventure','only the designated unprivileged QA Zapdos profile');
  const current=obj=>score(BOT,obj);
  const wantScore=(obj,n)=>waitUntil(async ()=>(await current(obj))===n,`${obj}=${n}`);
  const inventory=(name,model)=>bot.inventory.items().filter(e=>matches(e,name,model));
  const count=(name,model)=>inventory(name,model).reduce((n,e)=>n+e.count,0);
  const fiber=()=>count('string',423231);
  const wrap=()=>count('paper',423241);
  const poultice=()=>count('paper',423242);
  async function at(feet) {
    const target=centered(feet);
    await command(`tp ${BOT} ${target.join(' ')}`);
    await waitUntil(()=>dist(bot.entity.position,target)<.65,`reviewed feet ${feet.join(' ')}`);
    await sleep(350);
  }
  async function trigger(obj,value,expect) {
    const messages=[];
    const collect=s=>messages.push(String(s));
    bot.on('messagestr',collect);
    try {
      bot.chat(`/trigger ${obj} set ${value}`);
      if(expect) await waitUntil(()=>messages.some(m=>m.includes(expect)),expect);
    } finally { bot.off('messagestr',collect); }
  }
  check(await current('owz_realm')===2 && await current('owzp_class')===2,'actual Stormlee Rogue chosen through the native entry');
  check(!bot.inventory.items().length,'fresh inventory; tools and ingredients must be earned');
  check((await current('owrp_rank2')??0)===0,'fresh workshop rank');
  await at(HOME);
  await trigger('owxt_tool',1);
  await wantScore('owrh_uses2',12);
  await waitUntil(()=>count('shears',423230)===1,'one issued genuine Stormkeeper Shears');
  await bot.equip(inventory('shears',423230)[0],'hand');
  await waitUntil(()=>Boolean(bot.heldItem&&matches(bot.heldItem,'shears',423230)),'genuine shears equipped');

  async function stage(step, level, xp, points) {
    await wantScore('owxw_r2',step);
    await wantScore('owzp_lv',level);
    check(await current('owzp_xp')===xp&&await current('owzp_pt')===points,
      'contract milestone respects the canonical curve and talent ledger');
  }
  if(firstService) {
    await stage(0,1,0,0);
    await trigger('owxw_contract',1,'first service circuit');
    await trigger('owxw_contract',2,'Follow the road');
    await stage(1,1,0,0);
    await at(CONTRACT_POINTS.approach);
    await stage(2,2,1,1);
    await at(CONTRACT_POINTS.margin);
    await stage(3,2,2,1);
    await at(HOME);
    await trigger('owxw_contract',3,'Hold one genuine Stormfern Wrap');
    await stage(3,2,2,1);
    check(await current('owrh_uses2')===12,'unpaid contract leaves untouched shears and cannot finish');
  }
  for(let i=0;i<PATCHES.length;i++) {
    const site=PATCHES[i],pos=marker(site);
    await at(site.feet);
    const node=()=>Object.values(bot.entities).find(e=>e.name==='interaction'&&dist(e.position,pos)<.21);
    await waitUntil(()=>Boolean(node()),`real interaction entity at Stormfern patch ${i+1}`);
    for(let hit=1;hit<=3;hit++) {
      const entity=node();
      check(Boolean(entity),'approved Stormfern interaction remained visible');
      await bot.lookAt(entity.position.offset(0,.58,0),true);
      bot.attack(entity);
      await wantScore('owrh_uses2',12-3*i-hit);
      if(hit<3) await sleep(1500); // deliberately miss the Q2/Q3 timing window.
    }
    await waitUntil(()=>fiber()===i+1,`genuine harvested Stormfern Fiber ${i+1}`);
  }
  await at(HOME);
  const progression=await current('owzp_xp');
  const level=await current('owzp_lv');
  check(await current('owrp_2_art')===0 && await current('owrp_2_alch')===0,'fresh local professions');
  await trigger('owrp_input',1,'Zapdos Workshop');
  await sleep(250); // A normal active workshop tick enabled the next request.
  await command('scoreboard players set #zapdos owrp_gate 0');
  try {
    await waitUntil(async ()=>(await score('#zapdos','owrp_gate'))===0,'workshop closed before click');
    await trigger('owrp_input',21,'Triggered [owrp_input]'); // vanilla accepted the already-enabled request.
    await waitUntil(async ()=>(await current('owrp_input'))===null,'closed workshop discarded the accepted stale order',5000);
    check(fiber()===3&&wrap()===0&&await current('owrp_2_art')===0,'closed workshop retained money and practice');
  } finally { await command('scoreboard players set #zapdos owrp_gate 1'); }
  await waitUntil(async ()=>(await score('#zapdos','owrp_gate'))===1,'workshop reopened for a fresh click');
  await sleep(250);
  check(fiber()===3&&wrap()===0&&await current('owrp_2_art')===0,'reopening does not execute the cancelled order');
  await trigger('owrp_input',22,UNQUALIFIED);
  check(fiber()===3 && wrap()===0 && await current('owrp_2_art')===0,'unqualified Q2 attempt changes neither stock nor Artisan mastery');
  await trigger('owrp_input',21,'Stormfern Wrap Q1 crafted.');
  await waitUntil(()=>fiber()===1&&wrap()===1,'two genuine fibers consumed for one genuine Stormfern Wrap');
  await wantScore('owrp_2_art',1);
  await wantScore('owrp_rank2',1);
  // The actual pack response must confirm failure; an unchanged ledger alone
  // could also mean the trigger never fired.
  await trigger('owrp_input',21,CLEAR);
  check(fiber()===1&&wrap()===1&&await current('owrp_2_art')===1,'insufficient-stock attempt cannot produce a wrap or practice');
  if(firstService) {
    check(await current('owrh_uses2')===3,'nine actual strikes wore shears down to three uses');
    check(await current('owzp_lv')===2&&await current('owzp_xp')===2,'crafting did not mint contract XP');
    await bot.equip(inventory('paper',423241)[0],'off-hand');
    const heldWrap=()=>Boolean(bot.inventory.slots[45]&&matches(bot.inventory.slots[45],'paper',423241));
    await waitUntil(heldWrap,'genuine crafted Stormfern Wrap in offhand');
    await trigger('owxw_contract',3,'First service complete.');
    await stage(4,3,3,2);
    await wantScore('owxw_xp_step',3);
    await wantScore('owrh_uses2',11);
    await waitUntil(()=>!heldWrap()&&wrap()===0,'one genuine wrap spent by the first-service order');
    await trigger('owxw_contract',3,'Triggered [owxw_contract]');
    await stage(4,3,3,2);
    check(await current('owrh_uses2')===11&&fiber()===1&&!heldWrap()&&wrap()===0,
      'replay changes neither wear nor stock; unrelated fiber remains');
    return {contractAccepted:true,approachAwarded:true,marginAwarded:true,unpaidServiceDenied:true,paidService:true,
      fabricatedProgression:false,replayedServiceDenied:true,level:3,xp:3,talentPoints:2,
      remainingShearsUses:11,partConsumed:1,operatorWaypointPlacement:true,routeWalked:false};
  }
  await trigger('owrp_input',31,'Reedlock Poultice Q1 crafted.');
  await waitUntil(()=>fiber()===0&&wrap()===0&&poultice()===1,'one real fiber and wrap consumed for one genuine Reedlock Poultice');
  await wantScore('owrp_2_alch',1);
  await wantScore('owrp_rank2',2);
  check(await current('owrp_2_art')===1,'Alchemist craft did not grant Artisan practice');
  check(await current('owzp_xp')===progression&&await current('owzp_lv')===level,'professions did not mint class XP or levels');
  check(await current('owrh_uses2')===3,'no synthetic tool repair; nine accepted strikes consumed nine uses');
  return {patchesHarvested:3,fiberEarned:3,wrapCrafted:1,poulticeCrafted:1,
    artisanPractice:1,alchemistPractice:1,workshopRank:2,remainingShearsUses:3,
    unqualifiedQ2Denied:true,staleClosedOrderDiscarded:true,insufficientStockDenied:true,classXpUnchanged:true,
    operatorWaypointPlacement:true,realWalkingVerified:false};
}
