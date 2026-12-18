import { mixedOrder,pulse } from './mixed_workshop.mjs'
import { plan as residualPlan } from './residual_fitting_native.mjs'
// Actual Moltres profession loop on the private loopback Java 1.21.1 fixture.
// Console prepares approved hosts before login and positions an unprivileged
// player at verified feet. It never grants items, XP, skill ranks, or wear.
const HOME = [-896,104,673];
// Verified landmarks from the canonical first-service evidence in the rehearsal.
const CONTRACT_POINTS = {approach:[-991,90,598],margin:[-1017,86,627]};
const DEPOSITS = [
  {id:'basalt_shoulder',feet:[-1077,99,664],host:[-1077,99,665],grade:1},
  {id:'calcite_rib',feet:[-1032,94,713],host:[-1031,94,713],grade:2},
  {id:'dry_fan',feet:[-968,91,675],host:[-967,91,675],grade:1},
];
const sleep = ms => new Promise(resolve => setTimeout(resolve,ms));
const dist=(p,[x,y,z])=>p ? Math.hypot(p.x-x,p.y-y,p.z-z) : Infinity;
const centered=([x,y,z])=>[x+.5,y,z+.5];
const marker=({feet:[x,y,z],host:[hx,,hz]})=>[x+.5+.32*(hx-x),y,z+.5+.32*(hz-z)];
const matches=(i,name,model)=>i.name===name&&i.componentMap?.get('custom_model_data')?.data===model&&
  i.componentMap?.has('custom_data');
const dataOf=(i,key)=>i.componentMap.get('custom_data').data.value[key]?.value;

export async function prepareBlackglass({command,enable,score,waitUntil}) {
  await enable('origins_canonical_tool_issue:operator/arm');
  const src='origins_canonical_blackglass:operator/';
  const chunks=Array.from(new Set(DEPOSITS.flatMap(({host,feet})=>[host,feet])
    .map(([x,,z])=>`${Math.floor(x/16)*16} ${Math.floor(z/16)*16}`)));
  for(const chunk of chunks) command('forceload add '+chunk);
  try {
    for(let i=0;i<12;i++) {
      try { await enable(src+'place_hosts'); break; }
      catch(e) {
        if(i===11 || !String(e).includes('returned 0')) throw e;
        await sleep(350);
      }
    }
    await enable(src+'arm');
  } finally { for(const chunk of chunks) command('forceload remove '+chunk); }
  command('scoreboard players set #moltres owrp_gate 1');
  await waitUntil(async ()=>(await score('#moltres','owrp_gate'))===1,'Emberwell workshop gate armed');
}

export async function blackglassMastery({bot,command,score,check,waitUntil,firstService=false,mixedProof=false,reserveProof=false,equipProof=false,maintenanceProof=false,residualProof=false,residualProgress,enable,noOperatorItems=false,actor='QAMoltres',consoleLine,logIndex}) {
  check(['QAMoltres','QACrownRunner'].includes(actor),'reviewed Moltres QA actor only');
  const BOT=actor;
  check(bot.username===BOT&&bot.game.gameMode==='adventure','only the designated unprivileged QA Moltres profile');
  const current=obj=>score(BOT,obj);
  const want=(obj,n)=>waitUntil(async ()=>(await current(obj))===n,`${obj}=${n}`);
  const inventory=(name,model)=>bot.inventory.items().filter(i=>matches(i,name,model));
  const count=(name,model)=>inventory(name,model).reduce((n,i)=>n+i.count,0);
  const ore=()=>count('raw_copper',423233);
  const grade=q=>inventory('raw_copper',423233).filter(i=>{
    const record=dataOf(i,'origins_realm_harvest');
    return record?.realm?.value===3 && record.gather?.value===1 && record.quality?.value===q;
  }).reduce((n,i)=>n+i.count,0);
  const rivet=()=>count('copper_ingot',423243);
  const fitting=()=>count('copper_ingot',423244)+(bot.inventory.slots[45]&&matches(bot.inventory.slots[45],'copper_ingot',423244)?bot.inventory.slots[45].count:0);
  async function at(feet) {
    const target=centered(feet);
    command(`tp ${BOT} ${target.join(' ')}`);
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
  check(await current('owz_realm')===3&&await current('owzp_class')===4,'actual Emberwell Mage chosen through native entry');
  check(!bot.inventory.items().length,'fresh inventory, no inserted copper or tools');
  check((await current('owrp_rank3')??0)===0,'fresh workshop rank');
  await at(HOME);
  await trigger('owxt_tool',1);
  await want('owrh_uses3',12);
  await waitUntil(()=>count('wooden_pickaxe',423232)===1,'one genuine issued Ashford Pick');
  await bot.equip(inventory('wooden_pickaxe',423232)[0],'hand');
  await waitUntil(()=>Boolean(bot.heldItem&&matches(bot.heldItem,'wooden_pickaxe',423232)),'genuine Ashford Pick main hand');
  const seen=async(phase,extra={})=>{
    if(!residualProof || !residualProgress) return
    const wear=await current('owrh_uses3'), level=await current('owzp_lv'), xp=await current('owzp_xp')
    const raw=[grade(1),grade(2),grade(3)]
    const now=await score('#global','owxb_now')
    check(Number.isSafeInteger(now)&&now>=0,'authoritative native progress clock')
    residualProgress(phase,{wear,level,xp,observedCopperByGrade:raw,observedRivets:rivet(),
      observedFittings:fitting(),...extra},now)
  }
  await seen('issued-tool-observed')
  let unissuedToolDenied = null;
  async function mine(site, expectedOre, remainingUses) {
    const point=marker(site),holder='#'+site.id;
    await at(site.feet);
    const node=()=>Object.values(bot.entities).find(e=>e.name==='interaction'&&dist(e.position,point)<.21);
    await waitUntil(()=>Boolean(node()),`authored Blackglass interaction at ${site.id}`);
    async function strike() {
      const entity=node();
      check(Boolean(entity),'real ore marker remains available');
      await bot.lookAt(entity.position.offset(0,.58,0),true);
      bot.attack(entity);
    }
    if (firstService && !reserveProof && !equipProof && !noOperatorItems && expectedOre===1 && remainingUses===9) {
      // A plain wooden pick is an inert negative control: same vanilla item as
      // the Ashford Pick, but deliberately no ORIGINS identity components.
      // Console does not issue authentic gear, wear, resources, or XP.
      const markerId=node().id;
      const plainPick=i=>i.name==='wooden_pickaxe'&&!i.componentMap?.has('custom_data')
        &&!i.componentMap?.has('custom_model_data');
      const snapshot=async()=>[
        await score(holder,'owxb_owner'),await score(holder,'owxb_hits'),
        await score(holder,'owxb_due'),await current('owrh_uses3'),
        await current('owzp_xp'),await current('owzp_lv'),await current('owzp_pt'),ore(),
      ];
      const before=await snapshot();
      check(before[0]===0&&before[1]===0&&before[2]===0&&before[3]===12&&before[7]===0,
        'first untouched deposit has no owner/strikes/cooldown and full-wear issued pick');
      command(`give ${BOT} minecraft:wooden_pickaxe 1`);
      const plain=await waitUntil(()=>bot.inventory.items().find(plainPick),'plain unissued wooden pick');
      await bot.equip(plain,'hand');
      await waitUntil(()=>bot.heldItem&&plainPick(bot.heldItem),'unissued pick in native main hand');
      for(let i=0;i<3;i++) {
        check(node()?.id===markerId,'the exact deposit is still present after invalid tool hits');
        await strike();
        await sleep(450);
      }
      check(JSON.stringify(await snapshot())===JSON.stringify(before),
        'wrong-tool hits cannot reserve or exhaust the node, change uses, yield material, or grant XP/talent');
      await bot.equip(inventory('wooden_pickaxe',423232)[0],'hand');
      await waitUntil(()=>Boolean(bot.heldItem&&matches(bot.heldItem,'wooden_pickaxe',423232)),'issued Ashford Pick in native main hand');
      check(node()?.id===markerId,'retry uses the same physical interaction');
      unissuedToolDenied={sameVanillaBase:true,materialDelta:0,xpDelta:0,wearDelta:0,nodeUnreserved:true,sameMarker:true};
    }
    if(noOperatorItems) await waitUntil(async()=>{
      const due=await score(holder,'owxb_due')
      return due===0||(due!==null&&(await score('#global','owxb_now'))>=due)
    },'natural renewal for the distinct paid order',75000)
    await seen('gather-attempt-ready',{site:site.id})
    await strike();
    await waitUntil(async ()=>(await score(holder,'owxb_hits'))===1,'first real mining strike recorded');
    const accepted=await score(holder,'owxb_last');
    if(site.grade>=2) {
      // Read the authoritative server clock and deliberately hit inside the
      // eight-to-fourteen-tick quality window on the middle strike only.
      await waitUntil(async ()=>(await score('#global','owxb_now'))-accepted>=9,'Blackglass Q2 timing window');
    } else await sleep(1500);
    await strike();
    await waitUntil(async ()=>(await score(holder,'owxb_hits'))===2,'second real mining strike recorded');
    check(await score(holder,'owxb_quality')===Math.min(2,site.grade),`earned expected grade Q${site.grade} on exact node`);
    if(site.grade===3) await pulse(score,waitUntil,holder,'owxb_last','#global','owxb_now');
    else await sleep(1500);
    await strike();
    await want('owrh_uses3',remainingUses);
    await waitUntil(()=>ore()===expectedOre,`genuine Blackglass Copper received at ${site.id}`);
    await seen('genuine-cut-observed',{site:site.id,authenticTotalCopper:ore()})
    if(unissuedToolDenied && expectedOre===1 && remainingUses===9) {
      unissuedToolDenied.realIssuedToolRetry=true;
    }
  }
  async function stage(step, level, xp, points) {
    await want('owxw_r3',step);
    await want('owzp_lv',level);
    check(await current('owzp_xp')===xp&&await current('owzp_pt')===points,
      'contract milestone respects the canonical curve and talent ledger');
  }
  if(firstService) {
    await stage(0,1,0,0);
    await trigger('owxw_contract',1,'first service circuit');
    await trigger('owxw_contract',2,'Follow the road');
    await stage(1,1,0,0);
    await seen('first-service-accepted')
    await at(CONTRACT_POINTS.approach);
    await stage(2,2,1,1);
    await seen('paid-route-approach')
    await at(CONTRACT_POINTS.margin);
    await stage(3,2,2,1);
    await seen('paid-route-margin')
  }
  for(let j=0;j<DEPOSITS.length;j++) await mine(DEPOSITS[j],j+1,12-3*(j+1));
  check(grade(1)===2&&grade(2)===1&&grade(3)===0,'actual harvest yielded two Q1 and one Q2 tagged copper');
  await at(HOME);
  const xp=await current('owzp_xp'),lv=await current('owzp_lv');
  await trigger('owrp_input',42,'Practice Blacksmith here before crafting Q2.');
  check(ore()===3&&rivet()===0&&await current('owrp_3_black')===0,'unqualified Q2 order preserves real copper and mastery');
  await trigger('owrp_input',41,'Blackglass Rivet Q1 crafted.');
  await waitUntil(()=>grade(1)===0&&grade(2)===1&&ore()===1&&rivet()===1,'cheapest two Q1 copper consumed; genuine Q2 retained');
  await want('owrp_3_black',1);
  await want('owrp_rank3',1);
  await seen('first-q1-rivet-paid')
  await trigger('owrp_input',41,'Need 2 authentic Blackglass Copper Q1 or better.');
  check(ore()===1&&rivet()===1&&await current('owrp_3_black')===1,'insufficient-stock response preserves inventory and practice');
  // Fill only genuinely empty normal inventory slots. The ore and rivet
  // were earned above; no operator command touches either ingredient.
  if(reserveProof||equipProof||noOperatorItems) await trigger('owrp_input',51,'Cistern Fitting Q1 crafted.');
  else {
  for(const [group,size] of [['hotbar',9],['inventory',27]]) {
    for(let slot=0;slot<size;slot++) {
      command(`execute unless items entity ${BOT} ${group}.${slot} * run item replace entity ${BOT} ${group}.${slot} with minecraft:cobblestone 64`);
    }
  }
  await waitUntil(()=>bot.inventory.slots.slice(9,45).every(Boolean),'full real workshop inventory');
  await trigger('owrp_input',51,'Make room for the crafted item.');
  check(grade(2)===1&&rivet()===1&&fitting()===0
     &&(await current('owrp_3_art')??0)===0&&await current('owrp_rank3')===1,
    'full inventory debits neither copper nor rivet and grants no practice');
  check(bot.inventory.slots[35]?.name==='cobblestone','verified designated filler slot');
  command(`item replace entity ${BOT} inventory.26 with minecraft:air`);
  await waitUntil(()=>!bot.inventory.slots[35],'exactly one normal slot freed');
  check(ore()===1&&fitting()===0&&(await current('owrp_3_art')??0)===0,
    'opening a slot does not replay the refused order');
  await trigger('owrp_input',51,'Cistern Fitting Q1 crafted.');
  await waitUntil(()=>bot.inventory.slots[35]?.componentMap?.get('custom_model_data')?.data===423244,
    'one fitting delivered to the only initially free slot');
  command(`clear ${BOT} minecraft:cobblestone`);
  await waitUntil(()=>bot.inventory.items().every(i=>i.name!=='cobblestone'),'fixture filler removed');
  }
  await waitUntil(()=>ore()===0&&rivet()===0&&fitting()===1,'real mixed Q2 copper and Q1 rivet produce one Cistern Fitting');
  await want('owrp_3_art',1);
  await want('owrp_rank3',2);
  check(await current('owrp_3_black')===1&&await current('owrh_uses3')===3,'Artisan did not advance Blacksmith or repair the pick');
  check(await current('owzp_xp')===xp&&await current('owzp_lv')===lv,'crafts did not mint class XP or levels');
  await seen('first-q1-fitting-paid')
  await bot.equip(inventory('copper_ingot',423244)[0],'off-hand');
  await waitUntil(()=>bot.inventory.slots[45]?.componentMap?.get('custom_model_data')?.data===423244,
    'genuinely crafted Cistern Fitting equipped offhand');
  await trigger('owrp_input',91,'Wait until the tool has at least 10 uses of wear. No item spent.');
  check(fitting()===1&&await current('owrh_uses3')===3,'premature maintenance preserves exact fitting and wear');
  // Revisit the first public deposit after natural renewal. No timer, gear,
  // wear score or inventory is fabricated by the operator.
  await waitUntil(async ()=>{
    const due=await score('#'+DEPOSITS[0].id,'owxb_due');
    return due===0 || (due!==null && (await score('#global','owxb_now'))>=due);
  },'first Blackglass deposit cooldown elapsed',75000);
  await mine(mixedProof?{...DEPOSITS[0],grade:2}:DEPOSITS[0],1,0);
  if(firstService) {
    await at(HOME);
    await trigger('owxw_contract',3,'First service complete.');
    await stage(4,3,3,2);
    await want('owxw_xp_step',3);
    await want('owrh_uses3',10);
    await waitUntil(()=>fitting()===0,'one genuine fitting spent by the first-service order');
    await seen('first-service-completed')
    await trigger('owxw_contract',3,'Triggered [owxw_contract]');
    await stage(4,3,3,2);
    check(await current('owrh_uses3')===10&&fitting()===0,'replaying completed order changes neither wear nor part');
    if(residualProof) {
      check(noOperatorItems&&BOT==='QAMoltres','exact natural residual case only')
      const ledger=async()=>Promise.all(['owrh_uses3','owrp_3_black','owrp_3_art','owrp_rank3','owzp_lv','owzp_xp','owzp_pt'].map(current));
      const composedItem=(model,q)=>inventory('copper_ingot',model)
        .find(i=>dataOf(i,'origins_craft')?.quality?.value===q)
      const directlyHeld=(i,model,q)=>i&&matches(i,'copper_ingot',model)&&
        dataOf(i,'origins_craft')?.key?.value==='cistern_fitting'&&dataOf(i,'origins_craft')?.quality?.value===q
      const originalPick=()=>inventory('wooden_pickaxe',423232)[0]
      const snap=async()=>[await ledger(),[grade(1),grade(2),grade(3)],rivet(),fitting(),Boolean(directlyHeld(bot.inventory.slots[45],423244,2))];
      const same=(a,b,msg)=>check(JSON.stringify(a)===JSON.stringify(b),msg);
      const start=await ledger()
      check(start.join(',')==='10,1,1,2,3,3,2'&&ore()===1&&grade(1)===1,'true first service left one Q1 Copper and wear ten');
      async function q2s(wear,stockCount) {
        await at(HOME)
        check(await current('owrh_uses3')===wear&&ore()===stockCount+3&&grade(2)===3&&grade(3)===0,
          'three genuinely gathered Q2 Copper, no operator stock or Q3 substitution');
        const before=await ledger()
        await trigger('owrp_input',42,'Blackglass Rivet Q2 crafted.')
        await waitUntil(()=>rivet()===1&&Boolean(composedItem(423243,2))&&grade(2)===1,'two Q2 debited under original Rivet guard');
        check(grade(1)===stockCount,'retained every clean Q1 Copper reserve');
        await seen('q2-rivet-paid',{authenticQ2Rivet:true})
        await trigger('owrp_input',52,'Cistern Fitting Q2 crafted.')
        await waitUntil(()=>fitting()===1&&Boolean(composedItem(423244,2))&&rivet()===0&&grade(2)===0,
          'the exact paid Q2 Rivet and third authentic Q2 Copper produced one Q2 Fitting');
        const after=await ledger()
        same(after,[before[0],before[1]+1,before[2]+1,before[3]+2,...before.slice(4)],
          'only genuine paid orders changed practice; wear and combat remain unchanged');
        check(grade(1)===stockCount&&ore()===stockCount,'the original Rivet reserve was not spent by mixed-grade shortcuts');
        await bot.equip(composedItem(423244,2),'off-hand')
        await waitUntil(()=>directlyHeld(bot.inventory.slots[45],423244,2),'native exact Q2 Fitting in offhand');
        await seen('q2-fitting-paid-and-equipped',{authenticQ2Fitting:true})
      }
      for(let i=0;i<3;i++) await mine({...DEPOSITS[i],grade:2},i+2,residualPlan.firstPaidCuts[i]);
      await q2s(1,1)
      const wearOne=await snap()
      // The actual marker must be ready; a cooldown refusal cannot masquerade as unusable wear.
      const site=DEPOSITS[0],holder='#'+site.id
      await at(site.feet)
      await waitUntil(async()=>await score(holder,'owxb_due')===0,'naturally ready node for residual wear refusal',75000)
      const attempted=await waitUntil(()=>Object.values(bot.entities).find(e=>e.name==='interaction'&&dist(e.position,marker(site))<.21),'exact ready mining marker')
      await bot.lookAt(attempted.position.offset(0,.58,0),true)
      bot.attack(attempted)
      await sleep(500)
      check(await score(holder,'owxb_due')===0&&await score(holder,'owxb_owner')===0&&await score(holder,'owxb_hits')===0,
        'one-use residual cannot begin an actual Blackglass cut');
      same(await snap(),wearOne,'failed mining preserves native ore and wear')
      await at(HOME)
      await trigger('owrp_input',93,'Hold that exact grade in your offhand.')
      same(await snap(),wearOne,'wrong-grade request cannot spend matching-model Q2 stock')
      await bot.unequip('hand')
      await waitUntil(()=>!bot.heldItem,'empty unqualified native main hand')
      await trigger('owrp_input',92,'Hold the matching tool in your main hand.')
      same(await snap(),wearOne,'no eligible worn tool leaves stock and wear unchanged')
      await seen('residual-denials-observed',{cannotMine:true,wrongGrade:true,wrongWearer:true})
      await bot.equip(originalPick(),'hand')
      await waitUntil(()=>bot.heldItem&&matches(bot.heldItem,'wooden_pickaxe',423232),'re-equip actual issued pick')
      await trigger('owrp_input',92,'One Cistern Fitting Q2 spent. Your Ashford Pick is back to 12 uses.')
      await want('owrh_uses3',12)
      await waitUntil(()=>fitting()===0,'confirmed one genuine Q2 debit')
      same((await ledger()).slice(1),wearOne[0].slice(1),'recovery never grants class or profession rank')
      check(ore()===1&&grade(1)===1&&rivet()===0,'stuck-wear recovery did not grant or touch reserved raw stock');
      await seen('paid-residual-repair-observed',{priorUses:1,restoredUses:12})
      for(let i=0;i<3;i++) await mine({...DEPOSITS[i],grade:2},i+2,residualPlan.secondPaidCuts[i]);
      await q2s(3,1)
      const wearThree=await snap()
      await trigger('owrp_input',92,'Wait until the tool has at least 12 uses of wear. No item spent.')
      same(await snap(),wearThree,'premature Q2 repair at exactly three uses preserves the fitting, stock and practice')
      await seen('three-use-early-denial-observed')
      await mine({...DEPOSITS[0],grade:2},2,0)
      await at(HOME)
      await trigger('owrp_input',92,'Used one prepared item.')
      await want('owrh_uses3',12)
      await waitUntil(()=>fitting()===0,'original paid zero-wear Q2 service unchanged')
      check(ore()===2&&grade(1)===1&&grade(2)===1&&rivet()===0,'only one final legitimate mined Copper added')
      await seen('canonical-zero-repair-observed',{priorUses:0,restoredUses:12})
      return {paidFirstService:true,postServiceWear:10,renewedAuthenticHarvests:7,realQ2FittingsPaid:2,
        provenResidualWear:1,negativeWrongGrade:true,negativeWrongWearer:true,negativeAtThree:true,
        rawQ1ReservePreserved:true,oneCutAllowedAtThree:true,originalZeroPath:true,restoredTo:12,
        noOperatorInventoryOrWearMutation:true,operatorWaypointPlacement:true}
    }
    if(equipProof) {
      const shield=()=>inventory('shield',423279);
      const ledger=async()=>Promise.all(['owrh_uses3','owrp_3_art','owrp_3_black','owrp_rank3','owzp_lv','owzp_xp','owzp_pt'].map(current));
      check(ore()===1,'one real Copper from the paid first circuit remains');
      for(let i=0;i<DEPOSITS.length;i++){
        const site=DEPOSITS[i];
        await at(site.feet);
        await waitUntil(async()=>{
          const due=await score('#'+site.id,'owxb_due');
          return due===0 || (due!==null&&(await score('#global','owxb_now'))>=due);
        },'natural Blackglass renewal',75000);
        await mine(site,i+2,10-3*(i+1));
        if(i===1){
          await at(HOME);
          const before=await ledger();
          await trigger('owcb_order',1,'Need four genuine Copper');
          check(ore()===3&&shield().length===0&&JSON.stringify(await ledger())===JSON.stringify(before),'reserve refusal mutation-free');
        }
      }
      await at(HOME);
      const before=await ledger();
      const isFiller=i=>i.name==='cobblestone'&&!i.componentMap?.has('custom_data')&&!i.componentMap?.has('custom_model_data');
      check(!bot.inventory.items().some(i=>i.name==='cobblestone'),'fixture starts without cobblestone');
      for(const [group,size] of [['hotbar',9],['inventory',27]]) for(let i=0;i<size;i++)
        command(`execute unless items entity ${BOT} ${group}.${i} * run item replace entity ${BOT} ${group}.${i} with minecraft:cobblestone 64`);
      await waitUntil(()=>bot.inventory.slots.slice(9,45).every(Boolean),'full inventory with inert capacity filler');
      check(ore()===4&&shield().length===0,'filler did not insert any stock/gear');
      await trigger('owcb_order',1,'Open a normal inventory slot. Nothing spent.');
      check(ore()===4&&shield().length===0&&JSON.stringify(await ledger())===JSON.stringify(before),'capacity refusal preserves stock, wear and progression');
      check(isFiller(bot.inventory.slots[35]),'designated last inventory slot contains plain filler only');
      command(`item replace entity ${BOT} inventory.26 with minecraft:air`);
      await waitUntil(()=>!bot.inventory.slots[35]&&bot.inventory.slots.slice(9,45).filter(Boolean).length===35,'exactly one normal slot free');
      check(ore()===4&&shield().length===0,'no refused-request replay when slot opens');
      await trigger('owcb_order',1,'Cistern Buckler forged.');
      await waitUntil(()=>bot.inventory.slots[35]?.componentMap?.get('custom_model_data')?.data===423279
        &&ore()===3&&shield().length===1,'one Buckler delivered to the only free slot; repair reserve retained');
      command(`clear ${BOT} minecraft:cobblestone`);
      await waitUntil(()=>!bot.inventory.items().some(i=>i.name==='cobblestone'),'all inert capacity filler removed');
      check(ore()===3&&shield().length===1,'filler cleanup preserved authentic copper and shield');
      const item=shield()[0];
      const id=dataOf(item,'origins_equipment');
      check(id?.key?.value==='cistern_buckler'&&id?.realm?.value===3&&id?.signature?.value===0,'genuine non-signature Moltres shield identity');
      await trigger('owcb_order',1,'A Cistern Buckler was already made');
      check(shield().length===1&&ore()===3&&JSON.stringify(await ledger())===JSON.stringify(before),'repeat leaves inventory and progression unchanged');
      await bot.equip(item,'off-hand');
      await waitUntil(()=>bot.inventory.slots[45]?.componentMap?.get('custom_model_data')?.data===423279,'native shield occupied normal offhand slot');
      check(dataOf(bot.inventory.slots[45],'origins_equipment')?.key?.value==='cistern_buckler','offhand carries same authentic identity');
      let vanillaBlocking;
      if(process.env.ORIGINS_BUCKLER_PROJECTILE_PROOF==='1') {
        // Disposable Vanilla-only witness; the server's ordinary damage and
        // shield statistic are independent of ORIGINS score/custom data.
        const marker='qa_buckler_arrow';
        const witness='qacb_blocked';
        const settle=async()=>{
          await at(HOME);
          const p=bot.entity.position;
          await bot.lookAt(p.offset(4,1.62,0),true);
          check([1,2].every(dx=>bot.blockAt(p.offset(dx,1,0))?.name==='air'),'clear east-facing disposable projectile lane');
        };
        const fire=()=>{
          const p=bot.entity.position;
          command(`summon minecraft:arrow ${p.x+2.5} ${p.y+1.15} ${p.z} {Motion:[-1.1d,0.0d,0.0d],damage:3.0d,pickup:0b,Tags:["${marker}"]}`);
        };
        const knownItem=()=>bot.inventory.slots[45]?.componentMap?.get('custom_model_data')?.data===423279
          &&dataOf(bot.inventory.slots[45],'origins_equipment')?.key?.value==='cistern_buckler';
        check(typeof consoleLine==='function'&&typeof logIndex==='function','native console witness available');
        const selector='minecraft:shield[custom_model_data=423279,custom_data~{origins_equipment:{key:"cistern_buckler",realm:3,tier:1,signature:0b}}]';
        async function nativeLine(cmd,match,label){
          const from=logIndex();
          command(cmd);
          return consoleLine(from,match,label);
        }
        const nativeHealth=async()=>{
          const l=await nativeLine(`data get entity ${BOT} Health`,x=>x.includes(BOT+' has the following entity data: '),'native read-only health');
          const scalar=Number(l.match(/data: ([-0-9.]+)f?$/)?.[1]);
          check(Number.isFinite(scalar),'native health parsed');return scalar;
        };
        const exactOffhand=async name=>{
          const label='QA_BUCKLER_'+name;
          // Native predicate ignores the wear component only: item id,
          // exact model and every private identity token are mandatory.
          const from=logIndex();
          command(`execute if items entity ${BOT} weapon.offhand ${selector} run say ${label}`);
          try {await consoleLine(from,x=>x.endsWith(label),label,2000);return true;}
          catch{return false;}
        };
        const damage=async()=>{
          const line=await nativeLine(`data get entity ${BOT} Inventory[{Slot:-106b}].components."minecraft:damage"`,
            x=>x.includes(BOT+' has the following entity data: ')||x.includes('Found no elements matching'), 'native shield durability field');
          return line.includes('Found no elements')?0:Number(line.match(/data: (\d+)$/)?.[1]);
        };
        const observed={fixture:'two identical scripted unowned Vanilla arrows from east; no PvP',
          naturalRegeneration:false,noHealthEdits:true,consumer:'actual paid Cistern Buckler profile'};
        const record=(k,v)=>{observed[k]=v;console.log('BUCKLER_V2_WITNESS '+JSON.stringify({[k]:v}));return v;};
        const previousRule=await nativeLine('gamerule naturalRegeneration',l=>l.includes('naturalRegeneration is currently set to:'),'previous regeneration rule');
        const restore=previousRule.trim().endsWith('true')?'true':'false';
        await nativeLine('gamerule naturalRegeneration false',l=>l.includes('naturalRegeneration is now set to: false'),'disposable regeneration OFF');
        command(`scoreboard objectives add ${witness} minecraft.custom:minecraft.damage_blocked_by_shield`);
        try {
          await settle();
          check(record('baselineExactOffhand',await exactOffhand('BASELINE')),'baseline native shield identity');
          const baselineBefore=record('baselineHealthBefore',await nativeHealth());
          check(baselineBefore>=12,'safe ordinary native health');
          record('nativeBlockedStatBefore',(await current(witness))??0);
          fire();
          const baseAfter=await waitUntil(async()=>{const h=await nativeHealth();return h<baselineBefore?{h}:false;},
            'identical unblocked arrow impacts ordinary native health');
          record('baselineHealthAfter',baseAfter.h);
          check(record('passiveBlockedStatAfter',(await current(witness))??0)===observed.nativeBlockedStatBefore,'passive shield does not block');
          command(`kill @e[type=minecraft:arrow,tag=${marker}]`);
          await sleep(1800);
          await settle();
          const activeBefore=record('blockingHealthBefore',await nativeHealth());
          check(record('blockingExactBefore',await exactOffhand('ACTIVE_BEFORE')),'same native shield before raise');
          record('blockingDurabilityBefore',await damage());
          bot.activateItem(true);
          await sleep(500);
          fire();
          let timeout;
          try {
            await waitUntil(async()=>((await current(witness))??0)>observed.nativeBlockedStatBefore,
              'Vanilla native shield statistic increased on the raised Buckler',4000);
          } catch(e){timeout=String(e);}
          await sleep(350);
          record('blockingHealthAfter',await nativeHealth());
          record('nativeBlockedStatAfter',(await current(witness))??0);
          record('blockingExactAfter',await exactOffhand('ACTIVE_AFTER'));
          record('blockingDurabilityAfter',await damage());
          record('clientIdentityAfter',knownItem());
          if(timeout) record('witnessTimeout',timeout);
          check(observed.nativeBlockedStatAfter>observed.nativeBlockedStatBefore,'Vanilla shield blocking recorded');
          check(observed.blockingHealthAfter===activeBefore,'raised shield preserved native health');
          check(observed.blockingExactAfter,'same exact native shield identity after real wear');
          vanillaBlocking=observed;
        } finally {
          bot.deactivateItem();
          command(`kill @e[type=minecraft:arrow,tag=${marker}]`);
          command(`scoreboard objectives remove ${witness}`);
          command('gamerule naturalRegeneration '+restore);
        }
      }
      let maintenance;
      if(maintenanceProof) {
        check(vanillaBlocking?.blockingDurabilityAfter===5,'real selected Buckler wear from existing projectile witness');
        const N='origins_private_buckler_maintenance:operator/';
        const bitem=()=>bot.inventory.slots[45];
        const actualWear=async()=>{
          const from=logIndex();
          command(`data get entity ${BOT} Inventory[{Slot:-106b}].components."minecraft:damage"`);
          const l=await consoleLine(from,line=>line.includes(BOT+' has the following entity data: ')||line.includes('Found no elements matching'),'native shield active wear');
          return l.includes('Found no elements')?0:Number(l.match(/data: (\d+)$/)?.[1]);
        };
        async function meal(copy,accepted=true) {
          if(accepted) await want('owbm_order',0);
          const from=logIndex(), messages=[];
          const push=x=>messages.push(String(x));bot.on('messagestr',push);
          try{
            bot.chat('/trigger owbm_order set 1');
            await waitUntil(()=>messages.some(l=>l.includes(copy)),copy);
            if(accepted) await consoleLine(from,l=>l.includes(BOT+': Triggered [owbm_order]'),'real native accepted bench input');
          }finally{bot.off('messagestr',push);}
        }
        async function repairPick(from, to) {
          check(ore()===3&&await current('owrh_uses3')===from,'exact retained three Copper and worn pick');
          await trigger('owrp_input',41,'Blackglass Rivet Q1 crafted.');
          await waitUntil(()=>ore()===1&&rivet()===1,'two real Copper paid');
          await trigger('owrp_input',51,'Cistern Fitting Q1 crafted.');
          await waitUntil(()=>ore()===0&&fitting()===1,'third real Copper paid');
          await bot.equip(inventory('copper_ingot',423244)[0],'off-hand');
          await trigger('owrp_input',91,'Used one prepared item.');
          await want('owrh_uses3',to);
          await waitUntil(()=>fitting()===0,'prepared part really consumed');
          await bot.equip(shield()[0],'off-hand');
          await waitUntil(()=>matches(bitem(),'shield',423279),'same genuine shield restored to offhand');
        }
        let countQ1=0;
        async function mineFirstGrade(n) {
          const site=DEPOSITS[n%DEPOSITS.length];
          await at(site.feet);
          await waitUntil(async()=>await score('#'+site.id,'owxb_due')===0 ||
            (await score('#global','owxb_now'))>=await score('#'+site.id,'owxb_due'),'natural single source regrowth',75000);
          const priorGrade=grade(1),priorOre=ore(),priorWear=await current('owrh_uses3');
          await mine({...site,grade:1},priorOre+1,priorWear-3);
          check(grade(1)===priorGrade+1,'new ore is genuinely Q1');
          countQ1++;
        }
        await at(HOME); check(await score('#armed','owbm_gate')===0,'bench OFF on load');
        await meal('You cannot trigger this objective yet',false);
        const original=[await actualWear(),ore(),await ledger()];
        await enable(N+'arm');
        await meal('Need four genuine Q1 Copper');
        check(JSON.stringify([await actualWear(),ore(),await ledger()])===JSON.stringify(original),'reserve refusal preserves worn shield, stock and ranks');
        await repairPick(1,11);
        // All seven additional partial hits and payouts are normal actual client actions.
        // Existing vetted source cycles naturally; no changed grade, material or clock by console.
        for(let n=0;n<3;n++) await mineFirstGrade(n);
        await at(HOME);await repairPick(2,12);
        for(let n=0;n<4;n++) await mineFirstGrade(n);
        await at(HOME);check(grade(1)===4&&await actualWear()===5,'only authentic funded still-worn shield reaches bench');
        const before=await ledger();
        await meal('five native wear repaired');
        await waitUntil(()=>grade(1)===3&&matches(bitem(),'shield',423279),'1 paid and 3 repair Copper retained');
        check(await actualWear()===0&&JSON.stringify(await ledger())===JSON.stringify(before),'exact damage result and no progression from bench');
        await meal('needs at least five native wear');
        check(await actualWear()===0&&grade(1)===3,'healthy-shield replay costs nothing');
        await repairPick(0,10);
        check(await actualWear()===0&&ore()===0,'same buckler remains naturally repaired after ordinary pick reserve use');
        await enable(N+'disarm');
        check(await score('#armed','owbm_gate')===0,'maintenance OFF after exercise');
        maintenance={wornNativeDamage:5,repairedNativeDamage:0,spentQ1Copper:1,retainedQ1Copper:3,
          realRegrownQ1Count:countQ1,retainedPickRepairUsed:true,retainedRepairRestoredUses:10,
          offAndShortStockRefused:true,healthyReplayFree:true,benchProgressionUnchanged:true,
          nativeRollbackExercised:false,authenticInventoryOnly:true};
      }
      return {...(maintenance?{maintenance}:{}),...(vanillaBlocking?{vanillaBlocking}:{}),paidFirstService:true,naturalCopperAfterService:3,deniedWithThree:true,copperBefore:4,copperAfter:3,
        outputCount:1,repeatDenied:true,progressionUnchanged:true,offhandSlot:45,shieldModel:423279,
        fullInventoryRefused:true,fullInventoryMutationFree:true,oneFreeSlotDelivery:true,plainCobblestoneFillerOnly:true,fillerRemoved:true,
        genuineOffhandIdentity:true,signature:false,affinityOverride:false,fixtureWaypointPlacement:true,
        operatorItemOrProgressionGrants:false,wearAfter:await current('owrh_uses3')};
    }
    if(reserveProof) {
      const ledger=async()=>Object.fromEntries(await Promise.all(
        ['owrh_uses3','owrp_3_art','owrp_3_black','owrp_rank3','owzp_lv','owzp_xp','owzp_pt']
          .map(async k=>[k,await current(k)])));
      async function park(site,q) {
        await at(site);
        const known=new Set(Object.keys(bot.entities));
        const stack=inventory('raw_copper',423233).find(i=>dataOf(i,'origins_realm_harvest')?.quality?.value===q);
        check(stack?.count===1,'park exactly one entirely genuine copper stack');
        const before=ore();
        await bot.lookAt(bot.entity.position.offset(1,0,0),true);
        await bot.tossStack(stack);
        await waitUntil(()=>ore()===before-1,'native player toss removed one Copper');
        const drop=await waitUntil(()=>Object.values(bot.entities).find(e=>e.name==='item'&&!known.has(String(e.id))),
          'observe the new real dropped item entity');
        return drop.position.clone();
      }
      // The initial wear-to-zero circuit necessarily earns a fourth unit.
      // Park it away from all tested nodes and keep it out of the ledger.
      await park(CONTRACT_POINTS.margin,1);
      check(ore()===0,'first-service surplus isolated without operator item mutation');
      for(let i=0;i<DEPOSITS.length;i++){
        const site=DEPOSITS[i];
        await at(site.feet);
        await waitUntil(async()=>{
          const due=await score('#'+site.id,'owxb_due');
          return due===0||(due!==null&&(await score('#global','owxb_now'))>=due);
        },'natural Blackglass renewal',75000);
        await mine(site,i+1,10-3*(i+1));
      }
      check(ore()===3&&grade(2)===1,'three genuine units from naturally worn pick');
      const located=await park(CONTRACT_POINTS.approach,2);
      await at(HOME);
      check(ore()===2&&grade(1)===2&&rivet()===0&&fitting()===0,'two Copper and no rescue Fitting at the court');
      const before=await ledger();
      check(before.owrh_uses3===1,'wear ledger truly 1');
      await trigger('owrp_input',41,'Carry your Ashford Pick and keep a Blackglass Copper');
      const stopped=await ledger();
      check(JSON.stringify(before)===JSON.stringify(stopped)&&ore()===2&&rivet()===0&&fitting()===0,
        'refusal preserves stock, wear, practice, rank and combat progression');
      await at(CONTRACT_POINTS.approach);
      const drop=await waitUntil(()=>Object.values(bot.entities).find(e=>e.name==='item'&&e.position.distanceTo(located)<6),'the parked native stack');
      const point=drop.position;
      command(`tp ${BOT} ${point.x} ${point.y} ${point.z}`);
      await waitUntil(()=>ore()===3&&grade(2)===1,'native pickup returned the same distinctive Q2 Copper');
      await at(HOME);
      await trigger('owrp_input',41,'Blackglass Rivet Q1 crafted.');
      await waitUntil(()=>ore()===1&&grade(2)===1&&rivet()===1,'same order leaves authentic Q2 Copper for service');
      await trigger('owrp_input',51,'Cistern Fitting Q1 crafted.');
      await waitUntil(()=>ore()===0&&rivet()===0&&fitting()===1,'crafting debits real inputs');
      await bot.equip(inventory('copper_ingot',423244)[0],'off-hand');
      await trigger('owrp_input',91,'Used one prepared item.');
      await want('owrh_uses3',11);
      await waitUntil(()=>fitting()===0,'maintaining pick spent the one genuine Q1 Fitting');
      const after=await ledger();
      check(after.owrp_3_black===before.owrp_3_black+1&&after.owrp_3_art===before.owrp_3_art+1
        &&after.owrp_rank3===before.owrp_rank3+2&&after.owzp_xp===before.owzp_xp
        &&after.owzp_lv===before.owzp_lv&&after.owzp_pt===before.owzp_pt,'only paid orders moved profession progression');
      return {paidFirstService:true,harvestsAfterService:3,realPickAtDeniedWear:1,
        refused:{before,after:stopped,stockBefore:2,stockAfter:2},
        recoveredParkedNativeCopper:true,retainedQ2AfterRivet:true,postRepair:after,
        exactPartConsumed:1,operatorWaypointPlacement:true,operatorItemOrProgressionGrants:false};
    }
    if(mixedProof) {
      const crafted=q=>inventory('copper_ingot',423243).filter(i=>i.componentMap.get('custom_data').data?.value?.origins_craft?.value?.quality?.value===q).reduce((n,i)=>n+i.count,0);
      const mastery=await mixedOrder({current,grade,crafted,check,trigger:(code,msg)=>trigger('owrp_input',code,msg),
        artisan:'owrp_3_black',other:'owrp_3_art',rank:'owrp_rank3',code:42,
        name:'Blackglass Rivet',material:'Blackglass Copper',wear:'owrh_uses3',home:()=>at(HOME),
        gather:async(g,i)=>{
          const site=DEPOSITS[i], holder='#'+site.id;
          await at(site.feet);
          await waitUntil(async()=>{
            const due=await score(holder,'owxb_due');
            return due===0 || (due!==null && (await score('#global','owxb_now'))>=due);
          },'natural Blackglass regrowth',75000);
          await mine({...site,grade:g},2+i,10-3*(i+1));
        }});
      return {paidService:true, mastery};
    }
    return {contractAccepted:true,approachAwarded:true,marginAwarded:true,paidService:true,
      fabricatedProgression:false,replayedServiceDenied:true,level:3,xp:3,talentPoints:2,
      remainingPickUses:10,partConsumed:1,operatorWaypointPlacement:true,routeWalked:false,
      unissuedToolDenied};
  }

  await trigger('owrp_input',91,'Used one prepared item.');
  await want('owrh_uses3',10);
  await waitUntil(()=>!bot.inventory.slots[45]&&fitting()===0,'valid maintenance consumes exactly the one fitting');
  await trigger('owrp_input',91,'Hold that exact grade in your offhand.');
  check(await current('owrh_uses3')===10&&fitting()===0,'second repair cannot restore wear without a fitting');
  // Run the existing reconnect check from its declared home checkpoint.
  await at(HOME);
  return {depositsMined:3,harvests:4,copperEarned:{q1:3,q2:1},rivetCrafted:1,fittingCrafted:1,
    cheapestEligibleConsumed:true,mixedGradeFitting:true,blacksmithPractice:1,artisanPractice:1,
    workshopRank:2,remainingPickUses:10,fullInventoryPreservesIngredients:true,
    earlyRepairDenied:true,naturallyWornPickRepaired:true,replayedRepairDenied:true,unqualifiedQ2Denied:true,insufficientStockDenied:true,
    classXpUnchanged:true,operatorWaypointPlacement:true,realWalkingVerified:false};
}
