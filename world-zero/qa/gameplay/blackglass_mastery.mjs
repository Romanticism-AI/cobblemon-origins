// Actual Moltres profession loop on the private loopback Java 1.21.1 fixture.
// Console prepares approved hosts before login and positions an unprivileged
// player at verified feet. It never grants items, XP, skill ranks, or wear.
const BOT = 'QAMoltres';
const HOME = [-896,104,673];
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

export async function blackglassMastery({bot,command,score,check,waitUntil}) {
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
  const fitting=()=>count('copper_ingot',423244);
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
  for(let j=0;j<DEPOSITS.length;j++) {
    const site=DEPOSITS[j],point=marker(site),holder='#'+site.id;
    await at(site.feet);
    const node=()=>Object.values(bot.entities).find(e=>e.name==='interaction'&&dist(e.position,point)<.21);
    await waitUntil(()=>Boolean(node()),`authored Blackglass interaction at ${site.id}`);
    async function strike() {
      const entity=node();
      check(Boolean(entity),'real ore marker remains available');
      await bot.lookAt(entity.position.offset(0,.58,0),true);
      bot.attack(entity);
    }
    await strike();
    await waitUntil(async ()=>(await score(holder,'owxb_hits'))===1,'first real mining strike recorded');
    const accepted=await score(holder,'owxb_last');
    if(site.grade===2) {
      // Read the authoritative server clock and deliberately hit inside the
      // eight-to-fourteen-tick quality window on the middle strike only.
      await waitUntil(async ()=>(await score('#global','owxb_now'))-accepted>=9,'Blackglass Q2 timing window');
    } else await sleep(1500);
    await strike();
    await waitUntil(async ()=>(await score(holder,'owxb_hits'))===2,'second real mining strike recorded');
    check(await score(holder,'owxb_quality')===site.grade,`earned expected grade Q${site.grade} on exact node`);
    await sleep(1500);
    await strike();
    await want('owrh_uses3',12-3*(j+1));
    await waitUntil(()=>ore()===j+1,`one genuine Blackglass Copper from deposit ${j+1}`);
  }
  check(grade(1)===2&&grade(2)===1&&grade(3)===0,'actual harvest yielded two Q1 and one Q2 tagged copper');
  await at(HOME);
  const xp=await current('owzp_xp'),lv=await current('owzp_lv');
  await trigger('owrp_input',42,'Practice Blacksmith here before crafting Q2.');
  check(ore()===3&&rivet()===0&&await current('owrp_3_black')===0,'unqualified Q2 order preserves real copper and mastery');
  await trigger('owrp_input',41,'Blackglass Rivet Q1 crafted.');
  await waitUntil(()=>grade(1)===0&&grade(2)===1&&ore()===1&&rivet()===1,'cheapest two Q1 copper consumed; genuine Q2 retained');
  await want('owrp_3_black',1);
  await want('owrp_rank3',1);
  await trigger('owrp_input',41,'Need 2 authentic Blackglass Copper Q1 or better.');
  check(ore()===1&&rivet()===1&&await current('owrp_3_black')===1,'insufficient-stock response preserves inventory and practice');
  await trigger('owrp_input',51,'Cistern Fitting Q1 crafted.');
  await waitUntil(()=>ore()===0&&rivet()===0&&fitting()===1,'real mixed Q2 copper and Q1 rivet produce one Cistern Fitting');
  await want('owrp_3_art',1);
  await want('owrp_rank3',2);
  check(await current('owrp_3_black')===1&&await current('owrh_uses3')===3,'Artisan did not advance Blacksmith or repair the pick');
  check(await current('owzp_xp')===xp&&await current('owzp_lv')===lv,'crafts did not mint class XP or levels');
  return {depositsMined:3,copperEarned:{q1:2,q2:1},rivetCrafted:1,fittingCrafted:1,
    cheapestEligibleConsumed:true,mixedGradeFitting:true,blacksmithPractice:1,artisanPractice:1,
    workshopRank:2,remainingPickUses:3,unqualifiedQ2Denied:true,insufficientStockDenied:true,
    classXpUnchanged:true,operatorWaypointPlacement:true,realWalkingVerified:false};
}
