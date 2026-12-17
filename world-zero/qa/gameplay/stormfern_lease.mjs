// Two ordinary loopback clients, exact shelf node; all wear and fiber earned.
const shelf=[923.5,70,568.5];
const marker=[923.5,70,568.17];
const node='#sf_shelf';
const prefix='owxsf_';
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const distance=(p,[x,y,z])=> p?Math.hypot(p.x-x,p.y-y,p.z-z):Infinity;
const authentic=(i,name,model)=>i?.name===name&&i.componentMap?.get('custom_model_data')?.data===model
  &&i.componentMap?.has('custom_data');
const fibers=b=>b.inventory.items().filter(i=>authentic(i,'string',423231)).reduce((n,i)=>n+i.count,0);

export async function stormfernLease({first,second,command,score,check,waitUntil,deferredWear=false}) {
  const read=(b,obj)=>score(b.username,obj);
  const site=n=>score(node,prefix+n);
  const until=(f,label,ms)=>waitUntil(f,label,ms);
  const wear=(b,n)=>until(async()=>await read(b,'owrh_uses2')===n,b.username+' actual shears wear '+n);
  const actualNode=b=>Object.values(b.entities).find(e=>e.name==='interaction'&&distance(e.position,marker)<.16);
  const clock=()=>score('#now',prefix+'time');
  async function at(b,xyz) {
    command('tp '+b.username+' '+xyz.join(' ')); // disclosed positioning, not walking
    await until(()=>distance(b.entity.position,xyz)<.3&&b.entity.onGround,'actual grounded work stance');
    await sleep(450);
  }
  async function hit(b) {
    const e=await until(()=>actualNode(b),b.username+' sees the exact same surveyed node');
    check(distance(b.entity.position,shelf)<.75,'genuine shelf stance');
    await b.lookAt(e.position.offset(0,.58,0),true);
    b.attack(e);
  }
  const ids=[];
  for(const b of [first,second]) {
    check(b.game.gameMode==='adventure'&&await read(b,'owz_realm')===2&&!b.inventory.items().length,
      'fresh unprivileged Zapdos profile, no source items issued by console');
    b.chat('/trigger owxt_tool set 1');
    await wear(b,12);
    const issued=await until(()=>b.inventory.items().find(i=>authentic(i,'shears',423230)),'real issued Stormkeeper Shears');
    await b.equip(issued,'hand');
    await until(()=>authentic(b.heldItem,'shears',423230),'authentic issue equipped');
    ids.push(await read(b,'owrh_id'));
  }
  check(ids.every(i=>i>0)&&ids[0]!==ids[1],'distinct genuine worker IDs');
  await at(first,[shelf[0]-.34,shelf[1],shelf[2]]);
  await at(second,[shelf[0]+.34,shelf[1],shelf[2]]);
  await until(()=>actualNode(first)?.id&&actualNode(first)?.id===actualNode(second)?.id,'both connected clients see one exact shelf marker');
  check(await site('owner')===0&&await site('ready')===0,'no stock depleted or held');
  await hit(first);
  await until(async()=>await site('hits')===1,'first native partial cut');
  await wear(first,deferredWear?12:11);
  const firstHitAt=await site('last');
  await until(async()=>await clock()>=firstHitAt+9,'natural visible quality window');
  await hit(first);
  await until(async()=>await site('hits')===2,'second native partial cut');
  await wear(first,deferredWear?12:10);
  check(await site('owner')===ids[0]&&await site('hits')===2&&await site('quality')===2&&!fibers(first),'two actual timed cuts reserve the node and earn partial Q2 without material');
  const expires=await site('until');
  const observed=await clock();
  check(expires>observed&&expires-observed<=100,'finite approved 100-tick lease already running');
  const rejections=[];
  const listen=p=>rejections.push(JSON.stringify(p));
  second._client.on('action_bar',listen);
  try {
    await hit(second);
    await until(()=>rejections.some(p=>p.includes('Claimed by another worker')),'native blocked competitor notice',2200);
  } finally {second._client.off('action_bar',listen);}
  check(await read(second,'owrh_uses2')===12&&await site('owner')===ids[0]&&await site('hits')===2
    &&await site('until')===expires&&!fibers(second),'blocked competitor cannot pay wear, inherit cuts or extend the owner lease');
  await at(first,[672.5,79,290.5]); // owner abandons, second keeps chunk loaded naturally
  await until(async()=>await site('owner')===0,'natural expiry while worker absent',8500);
  check(await clock()>=expires&&await site('until')===0&&await site('hits')===0&&await site('quality')===1&&await site('ready')===0,
    'expiry forgets partial cuts/quality but never starts depletion');
  check(await read(first,'owrh_uses2')===(deferredWear?12:10)&&!fibers(first),'expiry costs no extra wear and has no retroactive payout/refund');
  const actualExpiryTicks=[expires];
  if(deferredWear) {
    // Reproduce the exact legacy softlock sequence (ten accepted cuts with
    // no payout) through normal gameplay, not cloned or scored reservations.
    for(let cycle=1;cycle<5;cycle++) {
      await at(first,[shelf[0]-.34,shelf[1],shelf[2]]);
      for(let cut=1;cut<=2;cut++) {
        await hit(first);
        await until(async()=>await site('hits')===cut,'repeated genuine abandoned cut');
        await wear(first,12);
        if(cut===1) await sleep(440);
      }
      const deadline=await site('until');
      actualExpiryTicks.push(deadline);
      check(await site('owner')===ids[0]&&!fibers(first),'same owner actually claimed and left without stock');
      await at(first,[672.5,79,290.5]);
      await until(async()=>await site('owner')===0,'repeated natural expiry with rival keeping node loaded',8500);
      check(await clock()>=deadline&&await site('hits')===0&&await site('ready')===0
        &&await read(first,'owrh_uses2')===12&&!fibers(first),'five interruptions cannot reduce working reserve');
    }
  }
  for (const [i,value] of (deferredWear?[12,12,9]:[11,10,9]).entries()) {
    await hit(second);
    await wear(second,value);
    if (i<2) {
      await until(async()=>await site('hits')===i+1,'new worker partial strike actually accepted');
      check(await site('hits')===i+1&&await site('owner')===ids[1]&&!fibers(second),
        'new worker must complete all three fresh strikes');
      await sleep(440);
    }
  }
  await until(()=>fibers(second)===1,'exclusive legitimate Stormfern fiber');
  check(await site('owner')===0&&await site('ready')>await clock()&&!fibers(first),'only completed new harvest starts natural depletion');
  for(const b of [first,second]) {
    check(await read(b,'owzp_xp')===0&&(await read(b,'owrp_rank2')??0)===0,
      'harvesting alone cannot fabricate class XP or workshop rank');
  }
  return {firstWorkerRealHits:2,abandonedQualityBeforeExpiry:2,abandonedLeaseUntil:expires,observedAt:observed,blockedSecondNoWear:true,
    noExtensionFromBlockedHit:true,naturalExpiryNoExtraWear:true,abandonedCutsAndQualityReset:true,
    freshWorkerRealHits:3,exclusiveActualFiber:1,actualDepletionAfterCompletion:true,classXpAndWorkshopRankUnchanged:true,
    ...(deferredWear?{abandonedReservations:actualExpiryTicks.length,actualExpiryTicks,abandonedAcceptedCuts:10,abandoningWorkerWearSpent:0,successfulWorkerWearSpent:3}:{}),
    noClockInjection:true,operatorPositioningOnly:true};
}
