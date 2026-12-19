// Strictly an isolated Vanilla fixture: a NoAI husk is the generated mock
// specimen. No Cobblemon, damage permission, real wildlife or live world.
const USER='QAArticuno';
const FEET=[38.5,81,76.5];
const WALL='39 81 75 39 83 77';
const SIGHT_STAMP='QA_WILD_MOCK_CHAMBER_READY';
const WARNING='Wildlife warning · step back from this animal.';
const sleep=ms=>new Promise(ok=>setTimeout(ok,ms));

export async function wildlifeWarningMock({bot,command,score,check,waitUntil,consoleLine,logIndex}) {
  check(bot.username===USER && bot.game.gameMode==='adventure','normal unprivileged local test player');
  check(await score(USER,'owz_realm')===1,'ordinary Stillwing arrival');
  check(await score('#private','owzw_on')===0 && await score('#private','owzw_harm')===0,'mock gates load OFF');
  const progress=()=>score(USER,'owzw_warn');
  const prov=()=>score(USER,'owzw_prov');
  const scenarioTick=()=>score('#private','owzw_seen');
  const HP=bot.health;
  const messages=[];
  const listen=m=>{if(m===WARNING)messages.push(m);};
  bot.on('messagestr',listen);
  try {
    command('forceload add 35 72 45 80'); // Only ephemeral fixture chunks.
    let nextProbe=0;
    const from=logIndex();
    await waitUntil(async ()=>{
      if(Date.now()>=nextProbe) {
        command('execute if loaded 35 80 72 if loaded 45 84 80 run say '+SIGHT_STAMP);
        nextProbe=Date.now()+300;
        try { await consoleLine(from,line=>line.endsWith(SIGHT_STAMP),SIGHT_STAMP,250); return true; } catch(e) {
          if(!String(e).includes('Timeout: '+SIGHT_STAMP)) throw e;
        }
      }
      return false;
    },'test chamber chunks loaded');
    command('fill 35 80 72 45 80 80 minecraft:stone');
    command('fill 35 81 72 45 84 80 minecraft:air');
    command(`tp ${USER} ${FEET.join(' ')}`);
    await waitUntil(()=>FEET.every((n,i)=>Math.abs(n-bot.entity.position[['x','y','z'][i]])<.25)&&bot.entity.onGround,
      'client grounded in chamber');
    command('scoreboard objectives add owz_state dummy'); // mock installation contract only
    command('scoreboard players set #build owz_state 2');
    command(`tag ${USER} add owzw.opt_in`);
    command('scoreboard players set #private owzw_on 1');
    const mock=await waitUntil(()=>Object.values(bot.entities).find(e=>e.name==='husk'&&
      Math.hypot(e.position.x-40.5,e.position.y-81,e.position.z-76.5)<.35),'real inert mock husk at authored pad');
    await waitUntil(async()=>await progress()===0,'unprovoked defensive specimen has no warning');
    check(messages.length===0,'nearby defensive specimen gave no unprovoked warning');

    // The placement and bow are disclosed fixture inputs; the ordinary
    // player draws and releases one live arrow at the distant mock victim.
    const far='@e[type=minecraft:husk,tag=qa.owzw_far,limit=1]';
    command('summon minecraft:husk 44.5 81 79.5 {Tags:["owzw.local","qa.owzw_far"],NoAI:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty"}');
    const validStart=logIndex();
    await waitUntil(async()=>{
      command('execute if entity @e[type=minecraft:husk,tag=qa.owzw_far,tag=owzw.valid] run say QA_WILD_DISTANT_VICTIM_VALID');
      try{return await consoleLine(validStart,l=>l.endsWith('[Server] QA_WILD_DISTANT_VICTIM_VALID'),'far specimen is genuinely eligible',300)}
      catch(err){if(err.message.includes('Timeout:'))return false;throw err}
    },'both original distant and near valid mock targets');
    const farBot=await waitUntil(()=>Object.values(bot.entities).find(e=>e.name==='husk'&&Math.abs(e.position.x-44.5)<.35),
      'live native distant target loaded');
    check(farBot.position.distanceTo(bot.entity.position)>4,'actual struck victim must be outside the association radius');
    command('give '+USER+' minecraft:bow 1');
    command('give '+USER+' minecraft:arrow 1');
    const bow=await waitUntil(()=>bot.inventory.items().find(i=>i.name==='bow'),'fixture bow present');
    await waitUntil(()=>bot.inventory.items().some(i=>i.name==='arrow'),'one fixture arrow present');
    await bot.equip(bow,'hand');
    await bot.lookAt(farBot.position.offset(0,1.35,0),true);
    await sleep(250);
    bot.activateItem();
    await sleep(1150);
    bot.deactivateItem();
    let farDelta;
    await waitUntil(async()=>{
      const from=logIndex();
      command('data get entity '+far+' Health');
      try{
        const l=await consoleLine(from,l=>/Husk has the following entity data: [\d.]+f$/.test(l),'distant victim health',600);
        const v=Number(l.match(/([\d.]+)f$/)[1]);
        if(v>0&&v<20){farDelta=20-v;return true}
      }catch(err){if(!err.message.includes('Timeout:'))throw err}
      return false;
    },'ordinary arrow actually damaged the distant actor',4500);
    const afterFar=await scenarioTick();
    await waitUntil(async()=> (await scenarioTick())-afterFar>=12,'native ticks after verified distant hit');
    check((await prov()??0)===0&&await progress()===0&&messages.length===0,
      'actual distant hit never selected or warned on the different nearby animal');
    command('kill '+far);
    command('clear '+USER+' minecraft:bow');
    command('clear '+USER+' minecraft:arrow');
    await waitUntil(()=>!bot.inventory.items().some(i=>i.name==='bow'||i.name==='arrow'),'temporary test bow and arrow absent');

    await bot.lookAt(mock.position.offset(0,1,0),true);
    bot.attack(mock); // one real native direct provocation, no damage to player
    await waitUntil(()=>messages.length===1,'actual first warning on clear line of sight');
    await waitUntil(async()=> (await progress())>=5,'warning has accrued across several live ticks');
    check((await prov())>=75,'defensive provocation is still active');
    command(`fill ${WALL} minecraft:stone`);
    await waitUntil(async()=>await progress()===0,'solid intervening wall resets active warning');
    const blockedStart=await scenarioTick();
    await waitUntil(async()=> (await scenarioTick())-blockedStart>=45,'behind wall across the entire original warning interval');
    check(await progress()===0&&messages.length===1&&(await prov())>0,
      'wall prevents warning accumulation for this same still-provoked player');

    command(`fill ${WALL} minecraft:air`);
    await waitUntil(()=>messages.length===2,'real fresh warning after line of sight returns');
    const restarted=await progress();
    check(restarted>0&&restarted<15,'fresh lead-in starts from zero, not retained warning time');
    check((await prov())>0,'warning reacquired without a second attack');
    // Ordinary Vanilla death, not removal or a replacement summon. The earlier
    // warning remains attached only to the already-paired living specimen.
    const dies=await scenarioTick();
    command('damage @e[type=minecraft:husk,tag=owzw.local,tag=owzw.valid,x=40.5,y=81,z=76.5,distance=..1,limit=1] 100 minecraft:generic_kill');
    await waitUntil(async()=>await progress()===0 && await prov()===0,
      'warning and provocation clear when the paired animal dies');
    await waitUntil(async()=> (await scenarioTick())-dies>=45,'no old warning or pressure after native death');
    check(await progress()===0 && messages.length===2 && bot.health===HP,
      'no replacement or corpse reacquired the old provocation');
    check(await score('#private','owzw_harm')===0&&bot.health===HP,'damage opt-in stayed off and client never lost health');
    return {unprovokedSilent:true,ordinaryDistantArrowHealthDelta:farDelta,distantArrowDidNotProvokeNearby:true,clearWarning:true,wallReset:true,noNewWarningBehindWall:true,
      blockedForTicks:45,uninterruptedDefensiveProvocation:true,reexposureFreshWarning:true,
      deathClearsPairedWarning:true,harmGateOff:true,simulatedSpecies:false,vanillaMockHusk:true};
  } finally {
    bot.off('messagestr',listen);
    command('scoreboard players set #private owzw_on 0');
    command(`tag ${USER} remove owzw.opt_in`);
    command('forceload remove 35 72 45 80');
  }
}
