// Opt-in native scenario on the disposable Articuno QA character. Console
// teleports position the bot at reviewed checkpoints; no path traversal,
// reward/XP injection, or Minecraft/Cobblemon account behavior is proved.
// The first tree uses inert inventory filler solely to test delivery capacity.
const HOME = [-1176, 116, -502];
const APPROACH = [-1285, 108, -473];
const MARGIN = [-1285, 105, -436];
// Feet/host witnesses in origins-canonical-frostpine-evidence.json.
const TREES = [
  {feet: [-1253,107,-434], host: [-1252,107,-434]},
  {feet: [-1294,102,-421], host: [-1294,102,-420]},
  {feet: [-1251,101,-377], host: [-1250,101,-377]},
];
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
function markerPosition({feet:[x,y,z],host:[hx,,hz]}) {
  return [x+.5+.31*(hx-x),y,z+.5+.31*(hz-z)];
}
const distance = (p,[x,y,z]) => p ? Math.hypot(p.x-x,p.y-y,p.z-z) : Infinity;

export async function professionTalent({bot,command,score,check,enable,waitUntil,
                                        classId=3,capacityControl=true,talentControl=true,username='QAArticuno',waitForRegrowth=false,workbenchControl=false,afterGather=null,deferredWear=false,abandonControl=false,privatePriestLineage=false,privateRogueLineage=false,privateWarriorLineage=false}) {
  check(['QAArticuno','QAWhiteout2'].includes(username) && bot.username === username, 'only run on the designated disposable QA player');
  const current = objective => score(username,objective);
  const wantScore = async (objective,n) => waitUntil(async () => (await current(objective)) === n, `${objective}=${n}`);
  const count = name => bot.inventory.items().filter(i => i.name === name).reduce((n,i) => n+i.count,0);
  const item = name => bot.inventory.items().find(i => i.name === name);
  async function at([x,y,z]) {
    await command(`tp ${username} ${x+.5} ${y} ${z+.5}`);
    await waitUntil(() => distance(bot.entity.position,[x+.5,y,z+.5]) < .65, `reachable feet ${x} ${y} ${z}`);
    await sleep(350); // client chunks/ground and server tick-gated triggers.
  }
  async function runTrigger(objective,value,observed,negative=false) {
    const messages=[];
    const collect = msg => messages.push(String(msg));
    bot.on('messagestr',collect);
    try {
      bot.chat(`/trigger ${objective} set ${value}`);
      if (negative) {
        // An unchanged ledger on its own is insufficient: prove vanilla
        // accepted this trigger, not merely that cooldown disabled the input.
        await waitUntil(() => messages.some(m => m.includes('Triggered')&&m.includes(objective)),
                        `server accepted negative control ${objective}=${value}`);
      }
      if (observed) await waitUntil(() => messages.some(m => m.includes(observed)),observed);
    } finally { bot.off('messagestr',collect); }
  }
  async function on() {
    for (const fun of [
      'origins_canonical_tool_issue:operator/arm',
      'origins_canonical_frostpine:operator/arm',
      'origins_canonical_repair_kit:operator/arm',
      'origins_canonical_contract:operator/arm_onboarding',
      ...(talentControl ? ['origins_canonical_talents:operator/arm'] : [])
    ]) await enable(fun);
    await command('scoreboard players set #articuno owxw_gate 1');
    await waitUntil(async () => (await score('#articuno','owxw_gate')) === 1,'Articuno service gate armed');
  }

  check(await current('owz_realm') === 1,'correct canonical home');
  const privateRoles=[[privatePriestLineage,5],[privateRogueLineage,2],[privateWarriorLineage,1]].filter(([enabled])=>enabled)
  check(privateRoles.length<=1 && (privateRoles.length ? classId===privateRoles[0][1] &&
    !capacityControl && !talentControl && waitForRegrowth && !workbenchControl && !deferredWear && !abandonControl :
    [3,4].includes(classId)) && await current('owzp_class')===classId,'expected exact adopted class and paid lineage options')
  check(await current('owzp_lv') === 1,'fresh progression, no injected XP');
  check(await current('owzp_xp') === 0 && await current('owzp_pt') === 0,'fresh XP and points');
  check(!count('wooden_axe')&&!count('stick')&&!count('paper'),'fresh inventory; resources must be earned');
  await on();
  await at(HOME);
  await runTrigger('owxt_tool',1);
  await wantScore('owze_dur',12);
  await waitUntil(() => count('wooden_axe') === 1,'one issued Stillwing axe in client inventory');
  await bot.equip(item('wooden_axe'),'hand');
  await waitUntil(() => bot.heldItem?.name === 'wooden_axe','equipped tool');
  await runTrigger('owxw_contract',2);
  await wantScore('owxw_r1',1);

  for (let n=0;n<TREES.length;n++) {
    const tree=TREES[n], target=markerPosition(tree);
    await at(tree.feet);
    const lookup = () => Object.values(bot.entities).find(e => e.name==='interaction'&&distance(e.position,target)<.22);
    await waitUntil(() => Boolean(lookup()),`actual interaction entity at tree ${n+1}`);
    if (waitForRegrowth) {
      const source=['shoulder','kettle','outwash'][n];
      await waitUntil(async()=>await score('#ft_'+source,'owxft_due')===0,'natural Frostpine renewal: '+source,65000);
    }
    if (n===0 && abandonControl) {
      check(deferredWear,'abandonment test requires payout-only wear')
      const node=lookup(), holder='#ft_shoulder'
      await bot.lookAt(node.position.offset(0,.58,0),true)
      bot.attack(node)
      await waitUntil(async()=>await score(holder,'owxft_hits')===1,'native claim began')
      check(await current('owze_dur')===12 && count('stick')===0,'partial claim charged nothing')
      await waitUntil(async()=>await score(holder,'owxft_owner')===0,'lease elapsed on real ticks',18000)
      check(await score(holder,'owxft_hits')===0 && await score(holder,'owxft_due')===0 &&
            await current('owze_dur')===12 && count('stick')===0,'abandonment costs no wear and starts no cooldown')
    }
    if (n===0 && capacityControl) {
      check(count('cobblestone')===0,'test filler absent before capacity setup');
      for (const [group,size] of [['hotbar',9],['inventory',27]]) {
        for (let slot=0;slot<size;slot++) {
          await command(`execute unless items entity ${username} ${group}.${slot} * run item replace entity ${username} ${group}.${slot} with minecraft:cobblestone 64`);
        }
      }
      await waitUntil(()=>bot.inventory.slots.slice(9,45).every(Boolean) && count('cobblestone')===35*64,
                      'every normal inventory slot occupied by axe or inert filler');
      check(bot.inventory.slots[35]?.name==='cobblestone','retry slot holds only filler');
    }
    for (let strike=1;strike<=3;strike++) {
      const node=lookup();
      check(Boolean(node),'real target remained visible');
      await bot.lookAt(node.position.offset(0,.58,0),true);
      bot.attack(node);
      if (deferredWear && strike<3) {
        const holder='#ft_'+['shoulder','kettle','outwash'][n];
        await waitUntil(async()=>await score(holder,'owxft_hits')===strike,'native partial cut actually accepted without tool fee');
      }
      if (n===0 && strike===2 && capacityControl) {
        await wantScore('owze_dur',deferredWear?12:10);
        await sleep(420);
        const messages=[];
        const collect=msg=>messages.push(String(msg));
        bot.on('messagestr',collect);
        try {
          bot.attack(node);
          await waitUntil(()=>messages.some(m=>m.includes('Free one inventory slot for timber; no wear spent.')),
                          'native inventory-full denial',4000);
          check(await current('owze_dur')===(deferredWear?12:10) && count('stick')===0,'full inventory charges no final wear and delivers no timber');
          check(await score('#ft_shoulder','owxft_due')===0 && await score('#ft_shoulder','owxft_hits')===2,
                'capacity denial did not consume the node or its first two strikes');
          await command(`item replace entity ${username} inventory.26 with minecraft:air`);
          await waitUntil(()=>bot.inventory.slots[35]===null,'one filler slot freed');
        } finally { bot.off('messagestr',collect); }
        continue;
      }
      await wantScore('owze_dur',12-3*n-(deferredWear&&strike<3?0:strike));
      await sleep(420); // at least six game ticks after the prior accepted hit.
    }
    await waitUntil(() => count('stick') === n+1,`one earned Frostpine Timber from tree ${n+1}`);
    if (n===0 && capacityControl) {
      check(bot.inventory.slots[35]?.name==='stick','retry delivered timber into the only free slot');
      await command(`clear ${username} minecraft:cobblestone`);
      await waitUntil(()=>count('cobblestone')===0,'only marked fixture filler removed');
      const node=lookup();
      await bot.lookAt(node.position.offset(0,.58,0),true);
      bot.attack(node);
      await sleep(450);
      check(await current('owze_dur')===9 && count('stick')===1,'depleted trace yields no extra wear or wood');
    }
    if(afterGather) await afterGather(n+1);
  }
  await wantScore('owze_dur',3);
  await at(HOME);
  let workbench=null;
  const actualKit=i=>i?.name==='paper'&&i.componentMap?.get('custom_model_data')?.data===423212&&i.componentMap?.get('custom_data')?.data?.value?.stillwing?.value?.kit?.value===1;
  if(workbenchControl) {
    // Inputs came from the three real Frostpine trees. Fill only empty slots
    // with inert cobblestone; this creates no valid material or output.
    check(count('stick')===3&&count('paper')===0&&count('cobblestone')===0,'three harvested inputs, no kit before crafting');
    const timberSlots=()=>bot.inventory.slots.slice(9,45).flatMap((i,n)=>i?.name==='stick'?[[n,i.count]]:[]);
    const stock=JSON.stringify(timberSlots());
    for(const [group,size] of [['hotbar',9],['inventory',27]]) {
      for(let slot=0;slot<size;slot++) {
        command(`execute unless items entity ${username} ${group}.${slot} * run item replace entity ${username} ${group}.${slot} with minecraft:cobblestone 64`);
      }
    }
    await waitUntil(()=>bot.inventory.slots.slice(9,45).every(Boolean),'full Stillwing output inventory');
    const spare=bot.inventory.slots.findIndex((i,n)=>n>=9&&n<36&&i?.name==='cobblestone');
    check(spare>=9,'free only a known inert filler slot');
    const before=[await current('owze_dur'),await current('owzp_xp'),await current('owzp_pt'),await current('owxw_r1')];
    await runTrigger('owxk_input',2,'No timber was spent.');
    check(JSON.stringify(timberSlots())===stock&&count('paper')===0,'full workbench preserves all three exact harvested inputs');
    command(`item replace entity ${username} inventory.${spare-9} with minecraft:air`);
    await waitUntil(()=>!bot.inventory.slots[spare],'one inert filler removed');
    await sleep(400);
    check(JSON.stringify(timberSlots())===stock&&count('paper')===0,'free space does not silently replay the denied request');
    await runTrigger('owxk_input',2,'Both Timber units were consumed.');
    await waitUntil(()=>actualKit(bot.inventory.slots[spare]),'genuine model 423212 kit delivered to only free slot');
    check(count('stick')===1&&count('paper')===1,'craft charged exactly two timber, yielded one kit');
    command(`clear ${username} minecraft:cobblestone`);
    await waitUntil(()=>!count('cobblestone'),'only inert filler removed');
    await runTrigger('owxk_input',2,'Bring two genuine Frostpine Timber.');
    check(count('stick')===1&&count('paper')===1,'replayed craft with one timber changes no materials');
    const after=[await current('owze_dur'),await current('owzp_xp'),await current('owzp_pt'),await current('owxw_r1')];
    check(JSON.stringify(before)===JSON.stringify(after),'workbench attempts do not mint contract progress, wear, class XP or talent');
    workbench={fullOutputPreservedThreeTimbers:true,slotReleaseDoesNotReplay:true,retryConsumesExactlyTwo:true,
      onlyFreeSlotReceivedModel423212:true,shortStockReplayDenied:true,workbenchClassLedgerUnchanged:true};
  } else await runTrigger('owxk_input',2);
  await waitUntil(() => count('stick')===1 && count('paper')===1,'two genuine timbers converted to exactly one repair kit');
  await at(APPROACH);
  await wantScore('owxw_r1',2);
  await wantScore('owzp_lv',2);
  check(await current('owzp_xp')===1 && await current('owzp_pt')===1,'approach earned exact level and one talent point');
  if (talentControl) {
    await runTrigger('owtal_tree',41,null,true); // Level 4 is still locked.
    await sleep(250);
    check(await current('owzp_t4')===0 && await current('owzp_pt')===1,'future-node request does not mutate ledger');
    await runTrigger('owtal_tree',21);
    await wantScore('owzp_t2',1);
    await wantScore('owzp_pt',0);
    await sleep(250);
    await runTrigger('owtal_tree',22,null,true);
    await sleep(250);
    check(await current('owzp_t2')===1 && await current('owzp_pt')===0,'accepted replay cannot replace A or overdraw points');

  }

  await at(MARGIN);
  await wantScore('owxw_r1',3);
  await wantScore('owzp_xp',2);
  check(await current('owzp_lv')===2 && await current('owzp_pt')===(talentControl ? 0 : 1),'second milestone does not fabricate a talent point');
  await at(HOME);
  if(workbenchControl) {
    command(`give ${username} minecraft:paper 1`); // ordinary wrong-item input, never a genuine kit.
    const plain=await waitUntil(()=>bot.inventory.items().find(i=>i.name==='paper'&&!actualKit(i)),'plain unmarked rejected control');
    await bot.equip(plain,'off-hand');
    await runTrigger('owxw_contract',3,'Hold one genuine Stillwing Repair Kit');
    check(await current('owxw_r1')===3&&await current('owzp_xp')===2&&await current('owze_dur')===3
      && bot.inventory.slots[45]?.name==='paper'&&!actualKit(bot.inventory.slots[45])
      && bot.inventory.items().some(actualKit),'wrong offhand paper debits nothing and pays no XP/wear');
    workbench.plainOffhandDenied=true;
    await bot.equip(bot.inventory.items().find(actualKit),'off-hand');
    // Once swapped back, remove the ordinary control via its exact vanilla
    // predicates, never a model-bearing legitimate kit.
    command(`clear ${username} minecraft:paper[!minecraft:custom_model_data] 1`);
    await waitUntil(()=>!bot.inventory.items().some(i=>i.name==='paper'&&!actualKit(i)),'removed only the plain control');
  } else await bot.equip(item('paper'),'off-hand');
  await runTrigger('owxw_contract',3);
  await wantScore('owxw_r1',4);
  await wantScore('owze_dur',12);
  await wantScore('owzp_lv',3);
  await wantScore('owzp_xp',3);
  await wantScore('owzp_pt',talentControl ? 1 : 2);
  await waitUntil(() => !count('paper'),'paid repair kit was consumed');
  await sleep(250);
  await runTrigger('owxw_contract',3,null,true);
  await sleep(250);
  check(await current('owxw_xp_step')===3 && await current('owzp_xp')===3,
        'accepted service replay after payment does not award extra XP');
  check(count('stick')===1 && !count('paper'),'only the legitimate unspent timber remains');
  return {treesHarvested:3,timberEarned:3,timberUnspent:1,paidService:true,
          level:3,xp:3,remainingTalentPoints:talentControl ? 1 : 2,talentL2:talentControl ? 'A' : null,
          ...(workbench ? {workbench} : {}),
          ...(abandonControl ? {nativeLeaseExpiryWear:0,expiredClaimYield:0} : {}),
          ...(deferredWear ? {partialAndFullSlotDenialWear:0,paidWearPerSuccessfulTimber:3} : {}),
          fullInventory:capacityControl ? {inertFiller:true,rejectedByServer:true,blockedWear:0,blockedTimber:0,
                         nodeUnspent:true,retryTimber:1,retryWear:deferredWear?3:1} : null,
          operatorWaypointPlacement:true,realWalkingVerified:false};
}
