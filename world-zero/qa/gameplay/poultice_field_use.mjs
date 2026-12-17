// Native field use of the one genuinely crafted protected-order Q1 Poultice.
// The plain paper negative control is an isolated fixture item, not medicine.
const HOME=[672.5,79,290.5];
const DESK=[678.5,79,301.5]; // named and previously walked Stormlee Levee Desk
const USER='QAZapdos';
const near=(p,[x,y,z])=>Math.hypot(p.x-x,p.y-y,p.z-z)<.4;
const match=(i, name, model)=>i?.name===name&&i.componentMap?.get('custom_model_data')?.data===model
    &&i.componentMap?.has('custom_data');
const genuine=i=>match(i,'paper',423242);
const plain=i=>i?.name==='paper'&&!i.componentMap?.has('custom_data')&&!i.componentMap?.has('custom_model_data');
const offhand=b=>b.inventory.slots[45];
const total=(b,predicate)=>[...b.inventory.items(),offhand(b)].filter(predicate).reduce((n,i)=>n+i.count,0);
export const genuinePoulticeCount=b=>total(b,genuine);
const snapshot=async score=>Promise.all(['owzp_lv','owzp_xp','owzp_pt','owrp_2_alch','owrp_rank2','owrh_uses2'].map(o=>score(USER,o)));

export async function poulticeFieldUse({bot,command,score,check,waitUntil,logIndex,consoleLine}) {
  check(bot.username===USER&&bot.game.gameMode==='adventure','authentic local unprivileged Zapdos actor');
  check(genuinePoulticeCount(bot)===1,'the prior safe workshop really delivered exactly one Q1 Poultice');
  const speed=bot.registry.effectsByName.Speed?.id;
  check(Number.isInteger(speed),'protocol registry recognizes native Speed');
  const gained=[]; const removed=[];
  const receive=p=>{if(p.entityId===bot.entity.id&&p.effectId===speed)gained.push(p);};
  const expire=p=>{if(p.entityId===bot.entity.id&&p.effectId===speed)removed.push(p);};
  bot._client.on('entity_effect',receive);
  bot._client.on('remove_entity_effect',expire);
  const initial=await snapshot(score);
  async function at(p) {
    command(`tp ${USER} ${p.join(' ')}`);
    await waitUntil(()=>near(bot.entity.position,p)&&bot.entity.onGround,'actual dry field stance');
  }
  async function trigger(code,text) {
    const msgs=[];
    const listener=m=>msgs.push(String(m));
    bot.on('messagestr',listener);
    try {
      bot.chat(`/trigger owrp_input set ${code}`);
      await waitUntil(()=>msgs.some(m=>m.includes(text)),`actual workshop response to ${code}: ${text}`);
    } finally {bot.off('messagestr',listener);}
  }
  async function clock() {
    const from=logIndex();
    command('time query gametime');
    const line=await consoleLine(from,l=>/The time is \d+/.test(l),'normal world gametime');
    return Number(line.match(/The time is (\d+)/)[1]);
  }
  try {
    await at(DESK);
    // Narrow wrong-item negative fixture only. No positive alchemy supply or
    // effect injected; a real prior career crafted the sole genuine item.
    command(`give ${USER} minecraft:paper 1`);
    const negative=await waitUntil(()=>bot.inventory.items().find(plain),'plain paper fixture control');
    await bot.equip(negative,'off-hand');
    await waitUntil(()=>plain(offhand(bot)),'plain unmarked paper in offhand');
    await trigger(81,'Hold that exact grade in your offhand.');
    check(total(bot,plain)===1&&genuinePoulticeCount(bot)===1&&gained.length===0,'plain control not consumed and no free buff');
    // Avoid the client library's occupied-offhand swap: prove the plain
    // negative control is back in inventory before equipping the real item.
    await bot.unequip('off-hand');
    await waitUntil(()=>!offhand(bot)&&bot.inventory.items().some(plain),'plain-paper control back in inventory');
    await bot.equip(bot.inventory.items().find(genuine),'off-hand');
    await waitUntil(()=>genuine(offhand(bot)),'genuinely crafted Q1 Poultice in offhand');
    await trigger(82,'Hold that exact grade in your offhand.');
    check(genuinePoulticeCount(bot)===1&&gained.length===0,'wrong-grade request spends no genuine Q1 item and gives no speed');
    await trigger(8,'[Use Reedlock Poultice Q1]');
    const before=await clock();
    await trigger(81,'Used one prepared item.');
    await waitUntil(()=>gained.length===1&&genuinePoulticeCount(bot)===0,'actual Speed packet and one consumed item');
    check(gained[0].amplifier===0&&gained[0].duration===60,'Q1 emits native Speed I with exactly 60 ticks');
    await waitUntil(()=>total(bot,plain)===1,'wrong paper control remains unaffected');
    await trigger(81,'Hold that exact grade in your offhand.');
    check(gained.length===1&&removed.length===0,'replay while initial buff active did not refresh it or create another effect');
    await waitUntil(()=>removed.length===1,'real native Speed expires naturally',7500);
    const elapsed=await clock()-before;
    check(elapsed>=59&&elapsed<85&&gained.length===1,'expiry occurs in expected game-time window without any clock writes');
    await trigger(81,'Hold that exact grade in your offhand.');
    check(gained.length===1&&genuinePoulticeCount(bot)===0,'no item means no effect after expiry either');
    check(JSON.stringify(await snapshot(score))===JSON.stringify(initial),'no XP, talent, profession or wear changes from item use');
    await at(HOME);
    return {venue:'Levee Desk',fieldUseOutsideCraftRadius:true,
      ordinaryNegativePaperFixture:true,plainPaperDenied:true,wrongGradeDenied:true,
      genuinePaidItemConsumed:1,vanillaEffect:'minecraft:speed',amplifier:gained[0].amplifier,
      packetDurationTicks:gained[0].duration,naturalExpiryObserved:true,elapsedGameTicksIncludingProbe:elapsed,
      noItemReplayWhileActiveDenied:true,noItemReplayAfterExpiryDenied:true,
      additionalActiveSpeedWithSecondGenuineItemTested:false,freeXp:false,operatorActorPlacement:true};
  } finally {
    bot._client.off('entity_effect',receive);
    bot._client.off('remove_entity_effect',expire);
  }
}
