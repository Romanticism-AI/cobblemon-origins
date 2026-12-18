// Private water wayfinding: client packets only, not rendered visuals or fishing.
const ns='origins_meltwater_marker:';
const banks=[[-1286.5,105,-439.5],[-1288.5,105,-440.5]];
const origins=[[-1286.5,104.72,-440.5],[-1287.5,104.72,-441.5]];
const dist=(p,q)=>Math.hypot(p.x-q[0],p.y-q[1],p.z-q[2]);
const hint='Watch for a sharp dip; these gentle bubbles mark the water.';
const inventory=b=>JSON.stringify(b.inventory.items().map(({name,count})=>[name,count]).sort());

export async function frostpineSurfaceMarker({banker,visitor,command,score,check,waitUntil,consoleLine,logIndex}) {
  check([banker,visitor].every(b=>b.game.gameMode==='adventure'&&!b.inventory.items().length),'fresh ordinary adventure clients');
  check(await score(banker.username,'owz_realm')===1&&await score(visitor.username,'owz_realm')===2,
    'ordinary Articuno and Zapdos profiles adopted through native entry');
  async function witness(cmd,match,label) {
    const from=logIndex();
    command(cmd);
    return consoleLine(from,match,label,5000);
  }
  const call=(name,n)=>witness('function '+name,l=>l.endsWith('Function '+name+' returned '+n),'native '+name+' returned '+n);
  const wet=()=>call('origins_meltwater_fixture:verify/wet',1);
  const clock=async()=>Number((await witness('time query gametime',l=>/The time is \d+/.test(l),'native game tick'))
    .match(/The time is (\d+)/)[1]);
  async function span(ticks) {
    const start=await clock();
    await waitUntil(async()=>await clock()>=start+ticks,'observed '+ticks+' real game ticks',9000);
  }
  let handProbe=0;
  async function equip(b,item) {
    const stack=await waitUntil(()=>b.inventory.items().find(i=>i.name===item),'ordinary fixture '+item);
    await b.equip(stack,'hand');
    const hotbarStart=b.inventory.hotbarStart;
    check(Number.isInteger(hotbarStart),'native player hotbar is available');
    for(let attempt=0;attempt<4;attempt++) {
      // Mineflayer can optimistically update heldItem before Vanilla sees the
      // selection, and setQuickBarSlot short-circuits if it already agrees locally.
      // Reassert the actual slot with the same ordinary client packet, never by
      // replacing inventory or changing server/player state with an operator command.
      const slot=await waitUntil(()=>{
        for(let i=0;i<9;i++) if(b.inventory.slots[hotbarStart+i]?.name===item) return {index:i};
        return null;
      },'real hotbar stack '+item);
      b.setQuickBarSlot(slot.index);
      b._client.write('held_item_slot',{slotId:slot.index});
      await waitUntil(()=>b.heldItem?.name===item,'real main-hand '+item);
      const stamp='MARKER_HAND_'+b.username+'_'+(++handProbe);
      const condition='items entity '+b.username+' weapon.mainhand minecraft:'+item;
      // Sample the actual server hand after a native tick. Each attempt has
      // distinct markers so a response for paper cannot confirm the rod.
      await span(1);
      const from=logIndex();
      command('execute if '+condition+' run say '+stamp+'_YES');
      command('execute unless '+condition+' run say '+stamp+'_NO');
      const line=await consoleLine(from,l=>l.endsWith(stamp+'_YES')||l.endsWith(stamp+'_NO'),
        'server main-hand probe '+item,5000);
      if(line.endsWith(stamp+'_YES')) return;
    }
    throw new Error('Vanilla did not confirm main-hand '+item+' after four client selections');
  }
  for(const [i,b] of [banker,visitor].entries()) {
    command('give '+b.username+' minecraft:fishing_rod 1'); // disclosed ordinary fixture gear; no casts
    if(i===0) command('give '+b.username+' minecraft:paper 1');
    await equip(b,'fishing_rod');
    command('tp '+b.username+' '+banks[i].join(' '));
    await waitUntil(()=>b.entity.onGround&&dist(b.entity.position,banks[i])<.25,'actual reviewed dry bank');
  }
  const sides=[banker,visitor].map(b=>{
    const cues=[0,0],hints=[],payout=[];
    const particle=p=>{
      if(p.name!=='bubble_column_up'||p.count!==2) return;
      const i=origins.findIndex(o=>dist(p.position,o)<.03);
      if(i>=0) cues[i]++;
    };
    const action=p=>{const raw=JSON.stringify(p);if(raw.includes(hint)) hints.push(raw);};
    const spawn=p=>{
      if([b.registry.entitiesByName.item.id,b.registry.entitiesByName.fishing_bobber.id,b.registry.entitiesByName.experience_orb.id].includes(p.type)
           &&Math.hypot(p.x-banks[0][0],p.z-banks[0][2])<9) payout.push(p.type);
    };
    const orb=p=>{if(Math.hypot(p.x-banks[0][0],p.z-banks[0][2])<9) payout.push('orb');};
    b.on('particle',particle);b._client.on('action_bar',action);b._client.on('spawn_entity',spawn);
    b._client.on('spawn_entity_experience_orb',orb);
    return {cues,hints,payout,release:()=>{
      b.off('particle',particle); b._client.off('action_bar',action);b._client.off('spawn_entity',spawn);
      b._client.off('spawn_entity_experience_orb',orb);
    }};
  });
  const [a,z]=sides;
  const before=await Promise.all([banker,visitor].map(async b=>[inventory(b),b.experience.points,await score(b.username,'owzp_xp')]));
  const gate=()=>score('#armed','owmm_gate');
  try {
    await wet();
    check(await gate()===0,'marker defaults off with wet fixture loaded');
    await span(35);
    check(a.cues.every(n=>n===0)&&!a.hints.length,'OFF sends neither cue nor hint with a real rod on eligible bank');
    await equip(banker,'paper');
    await call(ns+'operator/arm',1);
    check(await gate()===1,'explicit operator arm on exact wet fixture');
    await span(40);
    check(a.cues.every(n=>n>0)&&a.hints.length===0,'both exact cue origins deliver two gentle bubbles, but paper gets no hint');
    check(z.cues.every(n=>n===0)&&z.hints.length===0,'wrong realm rod at approved second bank receives neither cue nor hint');
    await equip(banker,'fishing_rod');
    await waitUntil(()=>a.hints.length===1,'actual bank action-bar hint after equipping rod',2500);
    await span(30);
    check(a.hints.length===1,'one hint while standing on bank; no repetitive action bar');
    await wet();
    await call(ns+'operator/disarm',1);
    check(await gate()===0,'operator disarm');
    await span(5); // settle already in-flight packets before observing silence
    const last=a.cues.slice();
    await span(35);
    check(a.cues.every((n,i)=>n===last[i])&&a.hints.length===1,'disarmed sends no new cue/hint despite same rod and water');
    await wet();
    const after=await Promise.all([banker,visitor].map(async b=>[inventory(b),b.experience.points,await score(b.username,'owzp_xp')]));
    check(after.every((state,i)=>JSON.stringify(state)===JSON.stringify(before[i])&&!sides[i].payout.length),
      'no items, XP, spawn or bobber activity observed; fixture gear stays unchanged');
    return {cuePacket:{name:'bubble_column_up',count:2,origins,observed:a.cues},realMainHandRodHint:a.hints.length,
      paperHintDenied:true,zapdosRodCueAndHintDenied:true,defaultOffSilence:true,disarmedSilence:true,
      exactWaterVerifiedBeforeDuringAndAfter:true,fixtureGear:'ordinary rods and paper; never activated',
      noBobberItemsOrXp:true,renderedClientVerified:false};
  } finally {sides.forEach(s=>s.release());}
}
