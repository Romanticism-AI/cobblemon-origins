import {INITIAL, PLAN, outcome} from './alchemist_grade_plan.mjs'
import { mixedOrder,pulse } from './mixed_workshop.mjs'
// Opt-in native Zapdos scenario on the disposable Java 1.21.1 loopback fixture.
// Console only arms approved packs, plants approved terrain hosts without a
// connected client, and positions the unprivileged test character at reviewed
// sites. No inventory, XP, profession, or wear ledger is written by console.
const HOME = [672, 79, 290];
// Points from the exact canonical first-service proof in the rehearsal.
const CONTRACT_POINTS = {approach:[919,69,615],margin:[959,67,612]};
const PATCHES = [
  {id:"shelf",feet:[923,70,568],host:[923,70,567]},
  {id:"clay",feet:[928,71,580],host:[929,71,580]},
  {id:"bank",feet:[944,71,570],host:[943,71,570]},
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

export async function prepareStormfern({command,enable,score,waitUntil,observedPlant}) {
  await enable('origins_canonical_tool_issue:operator/arm');
  const src='origins_canonical_stormfern:operator/';
  command('forceload add 923 567 944 580');
  try {
    if(observedPlant) await observedPlant();
    else for (let i=0;i<12;i++) {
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

export async function stormfernMastery({bot,command,score,check,waitUntil,firstService=false,safePoultice=false,username='QAZapdos',waitForRegrowth=false,mixedProof=false,advancedAlchemist=false,privateGradePlan=null}) {
  check(['QAZapdos','QAFulgar2'].includes(username) && bot.username===username && bot.game.gameMode==='adventure','only the designated unprivileged QA Zapdos profile');
  const current=obj=>score(username,obj);
  const wantScore=(obj,n)=>waitUntil(async ()=>(await current(obj))===n,`${obj}=${n}`);
  const inventory=(name,model)=>bot.inventory.items().filter(e=>matches(e,name,model));
  const count=(name,model)=>inventory(name,model).reduce((n,e)=>n+e.count,0);
  const grade=q=>inventory('string',423231).filter(i=>i.componentMap.get('custom_data').data?.value?.origins_realm_harvest?.value?.quality?.value===q).reduce((n,i)=>n+i.count,0);
  const crafted=q=>inventory('paper',423241).filter(i=>i.componentMap.get('custom_data').data?.value?.origins_craft?.value?.quality?.value===q).reduce((n,i)=>n+i.count,0);
  const fiber=()=>count('string',423231);
  const wrap=()=>count('paper',423241);
  const poultice=()=>count('paper',423242);
  async function at(feet) {
    const target=centered(feet);
    await command(`tp ${username} ${target.join(' ')}`);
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
  async function harvest(site, startUses, finalFiber, renewal=false, wantedGrade=1) {
    const pos=marker(site);
    await at(site.feet);
    const node=()=>Object.values(bot.entities).find(e=>e.name==='interaction'&&dist(e.position,pos)<.21);
    await waitUntil(()=>Boolean(node()),`real interaction entity at Stormfern patch ${site.id}`);
    if(renewal) await waitUntil(async()=>await score('#sf_'+site.id,'owxsf_ready')===0,
      `natural Stormfern renewal: ${site.id}`,55000);
    for(let hit=1;hit<=3;hit++) {
      const entity=node();
      check(Boolean(entity),'approved Stormfern interaction remained visible');
      await bot.lookAt(entity.position.offset(0,.58,0),true);
      bot.attack(entity);
      await wantScore('owrh_uses2',startUses-hit);
      if(hit<3) {
        if(wantedGrade>hit) await pulse(score,waitUntil,'#sf_'+site.id,'owxsf_last','#now','owxsf_time');
        else await sleep(1500);
      }
    }
    await waitUntil(()=>fiber()===finalFiber,`genuine harvested Stormfern Fiber ${finalFiber}`);
  }
  for(let i=0;i<PATCHES.length;i++) await harvest(PATCHES[i],12-3*i,i+1,waitForRegrowth,advancedAlchemist?3:(mixedProof&&i===2?2:1));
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
  async function denyUnsafePoultice() {
    const before={fiber:fiber(),wraps:wrap(),wear:await current('owrh_uses2'),
      level:await current('owzp_lv'),xp:await current('owzp_xp'),points:await current('owzp_pt')};
    check(before.fiber===1&&before.wraps===1&&before.wear===3&&poultice()===0,
      'genuine negative case would leave fewer than two replacement harvests');
    await trigger('owrp_input',31,'Keep a Stormfern Wrap for your shears');
    check(fiber()===before.fiber&&wrap()===before.wraps&&poultice()===0,
      'unsafe Poultice leaves the real last Wrap and Fiber intact');
    await wantScore('owrp_2_alch',0);
    await wantScore('owrp_rank2',1);
    await wantScore('owrp_2_art',1);
    check(await current('owrh_uses2')===before.wear&&await current('owzp_lv')===before.level
       &&await current('owzp_xp')===before.xp&&await current('owzp_pt')===before.points,
      'denial changed neither wear nor class progression');
    return {unsafeOrderDenied:true,wrapsRetained:before.wraps,fiberRetained:before.fiber,
      availableShearsUses:before.wear,eligibleFutureHarvests:1,poultices:0,completedAlchemistOrders:0};
  }
  if(firstService) {
    const unsafePoulticeEvidence=safePoultice?await denyUnsafePoultice():null;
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
    if(advancedAlchemist) {
      const spec=(item,key,q)=>item.componentMap.get('custom_data').data?.value?.origins_craft?.value?.key?.value===key&&
        item.componentMap.get('custom_data').data?.value?.origins_craft?.value?.quality?.value===q;
      const countGrade=(key,model,q)=>inventory('paper',model).filter(i=>spec(i,key,q)).reduce((n,i)=>n+i.count,0);
      const state=async()=>({uses:await current('owrh_uses2'),fiber:grade(3),
        wraps:[1,2,3].map(q=>countGrade('stormfern_wrap',423241,q)),
        poultices:[1,2,3].map(q=>countGrade('reedlock_poultice',423242,q)),
        artisan:await current('owrp_2_art'),alchemist:await current('owrp_2_alch')});
      const equals=async(expected,action)=>check(JSON.stringify(await state())===JSON.stringify(expected),
        'exact native grade, practice, stock and wear after '+action);
      let expected=INITIAL,naturalHarvests=0;
      await equals(expected,'native first service');
      for(const action of (privateGradePlan??PLAN)){
        const after=outcome(expected,action);
        const [op,quality]=action,q=Number(quality);
        if(op==='H'){
          await harvest(PATCHES[naturalHarvests++%3],expected.uses,after.fiber,true,3);
        } else {
          await at(HOME);
          await sleep(250);
          if(op==='W') await trigger('owrp_input',20+q,`Stormfern Wrap Q${q} crafted.`);
          if(op==='P') await trigger('owrp_input',30+q,`Reedlock Poultice Q${q} crafted.`);
          if(op==='R'){
            const kit=inventory('paper',423241).find(it=>spec(it,'stormfern_wrap',q));
            check(Boolean(kit),'genuinely crafted exact repair Wrap');
            await bot.equip(kit,'off-hand');
            await waitUntil(()=>bot.inventory.slots[45]&&spec(bot.inventory.slots[45],'stormfern_wrap',q),'matching offhand Wrap on protocol');
            await trigger('owxsf_service',1,`One Q${q} wrap spent.`);
            await waitUntil(()=>!bot.inventory.slots[45],'wrap actually consumed');
          }
        }
        await waitUntil(async()=>JSON.stringify(await state())===JSON.stringify(after),'exact result for '+action);
        await equals(after,action);
        expected=after;
      }
      await at(HOME);
      await stage(4,3,3,2);
      return {paidService:true,advancedAlchemist:{realNaturalRegrowthHarvests:naturalHarvests,
        fiberGrade:3,outputByGrade:expected.poultices,completedAlchemistOrders:expected.alchemist,
        completedArtisanOrders:expected.artisan,remainingShearsUses:expected.uses,repairReserve:expected.wraps.some(n=>n>0)||expected.fiber+Math.floor(expected.uses/3)>=2,
        materialsInjected:false,classLedgerUnchangedAfterService:true,operatorWaypointPlacement:true}};
    }
    if(mixedProof) {
      const mastery=await mixedOrder({current,grade,crafted,check,trigger:(code,msg)=>trigger('owrp_input',code,msg),
        artisan:'owrp_2_art',other:'owrp_2_alch',rank:'owrp_rank2',code:22,
        name:'Stormfern Wrap',material:'Stormfern Fiber',wear:'owrh_uses2',
        gather:(g,i)=>harvest(PATCHES[i],11-3*i,2+i,true,g),home:()=>at(HOME)});
      return {paidService:true, mastery};
    }
    let safePoulticeEvidence;
    if(safePoultice) {
      const exhausted=[];
      for(const site of PATCHES) {
        const timer=await score('#sf_'+site.id,'owxsf_ready');
        check(timer>0,'first harvest cooldown was charged normally');
        exhausted.push(timer);
      }
      for(let i=0;i<PATCHES.length;i++) await harvest(PATCHES[i],11-3*i,2+i,true);
      await at(HOME);
      await trigger('owrp_input',21,'Stormfern Wrap Q1 crafted.');
      await waitUntil(()=>wrap()===1&&fiber()===2,'first replacement Wrap paid with genuine Fiber');
      await bot.equip(inventory('paper',423241)[0],'off-hand');
      await waitUntil(()=>Boolean(bot.inventory.slots[45]&&matches(bot.inventory.slots[45],'paper',423241)),
        'genuine crafted Wrap ready for routine repair');
      await trigger('owxsf_service',1,'Stormkeeper Shears serviced: +8 uses.');
      await wantScore('owrh_uses2',10);
      await waitUntil(()=>wrap()===0&&!bot.inventory.slots[45],'routine repair spends exactly one Wrap');
      await trigger('owrp_input',21,'Stormfern Wrap Q1 crafted.');
      await waitUntil(()=>wrap()===1&&fiber()===0,'second replacement Wrap paid with genuine Fiber');
      const renewed=await score('#sf_'+PATCHES[0].id,'owxsf_ready');
      check(renewed>exhausted[0],'second cooldown naturally began after the second harvest');
      await harvest(PATCHES[0],10,1,true);
      await at(HOME);
      check(await current('owrh_uses2')===7&&wrap()===1&&fiber()===1&&poultice()===0,
        'with 7 uses, two further complete harvests remain mathematically possible');
      await trigger('owrp_input',31,'Reedlock Poultice Q1 crafted.');
      await waitUntil(()=>wrap()===0&&fiber()===0&&poultice()===1,'a safe order delivered one genuine Poultice');
      await wantScore('owrp_2_alch',1);
      await wantScore('owrp_2_art',3);
      await wantScore('owrp_rank2',4);
      await stage(4,3,3,2);
      await wantScore('owrh_uses2',7);
      safePoulticeEvidence={safeOrderAccepted:true,patchHarvests:7,
        fullNaturalRegrowths:4,routineWrapRepair:true,eligibleFutureHarvests:2,
        completedAlchemistOrders:1,poultices:1,materialsInjected:false,wearBeforeCraft:7,wearAfterCraft:7};
    }
    return {contractAccepted:true,approachAwarded:true,marginAwarded:true,unpaidServiceDenied:true,paidService:true,
      fabricatedProgression:false,replayedServiceDenied:true,level:3,xp:3,talentPoints:2,
      remainingShearsUses:safePoultice?7:11,partConsumed:1,operatorWaypointPlacement:true,routeWalked:false,
      ...(safePoulticeEvidence?{safePoultice:safePoulticeEvidence,unsafePoultice:unsafePoulticeEvidence}:{})};
  }
  await denyUnsafePoultice();
  check(await current('owzp_xp')===progression&&await current('owzp_lv')===level,'professions did not mint class XP or levels');
  check(await current('owrh_uses2')===3,'no synthetic tool repair; nine accepted strikes consumed nine uses');
  return {patchesHarvested:3,fiberEarned:3,wrapCrafted:1,unsafePoulticeDenied:true,
    artisanPractice:1,alchemistPractice:0,workshopRank:1,remainingShearsUses:3,
    unqualifiedQ2Denied:true,staleClosedOrderDiscarded:true,insufficientStockDenied:true,classXpUnchanged:true,
    operatorWaypointPlacement:true,realWalkingVerified:false};
}
