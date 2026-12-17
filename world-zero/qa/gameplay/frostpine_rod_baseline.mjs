// Actual rod-use packets on private Vanilla, no interception or catch logic.
const SOUTH=[-1286.5,105,-439.5];
const WEST=[-1288.5,105,-440.5];
const WATER_CELL=new Set(['-1288,-442','-1287,-442','-1288,-441','-1287,-441','-1286,-441']);
const sleep=ms=>new Promise(ok=>setTimeout(ok,ms));
const dist=(p,q)=>Math.hypot(p.x-q[0],p.y-q[1],p.z-q[2]);
const byId=(b,id)=>b.entities[id]?.name==='fishing_bobber'?b.entities[id]:null;
const hooks=b=>Object.values(b.entities).filter(e=>e.name==='fishing_bobber');
const items=b=>b.inventory.items().filter(i=>i.name!=='fishing_rod');
const isWaterPosition=p=>WATER_CELL.has(`${Math.floor(p.x)},${Math.floor(p.z)}`)&&p.y>=104.5&&p.y<=105.3;
const recordPosition=p=>[p.x,p.y,p.z].map(n=>Number(n.toFixed(4)));

export async function frostpineRodBaseline({angler,observer,command,check,waitUntil,consoleLine,logIndex,waitForNaturalBite=false}) {
  check(angler.username==='QAArticuno'&&(waitForNaturalBite||observer?.username==='QAArticuno2'),'requested actual local client session(s)');
  async function witness(cmd,match,label,ms=3000) {
    const from=logIndex();
    command(cmd);
    return consoleLine(from,match,label,ms);
  }
  async function clock() {
    const line=await witness('time query gametime',l=>/The time is \d+/.test(l),'actual game tick');
    return Number(line.match(/The time is (\d+)/)[1]);
  }
  for(const [b,stance] of [[angler,SOUTH],[observer,WEST]].filter(([b])=>b)) {
    check(b.game.gameMode==='adventure'&&!b.inventory.items().length,'eligible fresh unprivileged profile');
    command(`give ${b.username} minecraft:fishing_rod 1`); // explicit plain test rod, not progression
    const rod=await waitUntil(()=>b.inventory.items().find(i=>i.name==='fishing_rod'),'plain fixture-issued rod');
    await b.equip(rod,'hand');
    await waitUntil(()=>b.heldItem?.name==='fishing_rod','real rod in main hand');
    command(`tp ${b.username} ${stance.join(' ')}`);
    await waitUntil(()=>b.entity.onGround&&dist(b.entity.position,stance)<.25,'real authorized dry bank');
    await sleep(400);
  }
  const traces=[];
  const packets=new Map();
  const bites=new Set();
  const transitions=[];
  const splashes=[];
  const dips=[];
  const ripples=[];
  const positions=[];
  const payoutEntities=[];
  for(const b of [angler,observer].filter(Boolean)) {
    b._client.on('spawn_entity',packet=>{
      if(packet.type===b.registry.entitiesByName.fishing_bobber.id) packets.set(packet.objectUUID,packet);
      if(waitForNaturalBite&&b===angler&&[b.registry.entitiesByName.item.id,b.registry.entitiesByName.experience_orb.id].includes(packet.type)
          &&Math.hypot(packet.x-SOUTH[0],packet.z-SOUTH[2])<9)
        payoutEntities.push({type:packet.type,id:packet.entityId,time:Date.now()});
    });
    const bitingIndex=b.registry.entitiesByName.fishing_bobber.metadataKeys.indexOf('biting');
    check(bitingIndex>=0,'protocol declares native bobber bite metadata');
    b._client.on('entity_metadata',({entityId,metadata})=>{
      for(const m of metadata.filter(m=>m.key===bitingIndex&&typeof m.value==='boolean')) {
        if(m.value) bites.add(entityId);
        if(waitForNaturalBite&&b===angler) transitions.push({entityId,value:m.value,time:Date.now(),metadataIndex:bitingIndex,
          position:byId(b,entityId)?recordPosition(byId(b,entityId).position):null});
      }
    });
    if(waitForNaturalBite&&b===angler) {
      b._client.on('spawn_entity_experience_orb',p=>{
        if(Math.hypot(p.x-SOUTH[0],p.z-SOUTH[2])<9)
          payoutEntities.push({type:'experience_orb',id:p.entityId,time:Date.now()});
      });
      b.on('soundEffectHeard',(name,p)=>{
        if(/(?:^|:)entity[._]fishing_bobber[._]splash$/.test(name)&&Math.hypot(p.x-SOUTH[0],p.z-SOUTH[2])<5)
          splashes.push({name,position:recordPosition(p),time:Date.now()});
      });
      b.on('particle',p=>{
        if(['bubble','fishing','splash'].includes(p.name)&&Math.hypot(p.position.x-SOUTH[0],p.position.z-SOUTH[2])<4)
          ripples.push({name:p.name,count:p.count,position:recordPosition(p.position),time:Date.now()});
      });
      b.on('entityMoved',e=>{
        if(e.name==='fishing_bobber') positions.push({entityId:e.id,position:recordPosition(e.position),time:Date.now()});
      });
      for (const name of ['rel_entity_move','entity_move_look']) b._client.on(name,p=>{
        if(p.dY<0 && byId(b,p.entityId)) dips.push({entityId:p.entityId,deltaY:p.dY/4096,time:Date.now()});
      });
    }
  }
  function uuid(e) {
    check(/^[a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}$/.test(e.uuid),'exact native bobber UUID');
    return e.uuid;
  }
  const selector=e=>`@e[type=minecraft:fishing_bobber,nbt={UUID:[I;${uuid(e).replace(/-/g,'').match(/.{8}/g).map(hex=>parseInt(hex,16)|0).join(',')}]},limit=1]`;
  async function owner(e,b,label) {
    const packet=packets.get(uuid(e));
    check(packet?.entityId===e.id&&packet.objectData===b.entity.id,
      'server bobber spawn payload contains exact current owner entity ID and bobber UUID');
    let originCommandWitness=false;
    try {
      await witness(`execute as ${selector(e)} on origin if entity @s[type=minecraft:player,name=${b.username}] run say ${label}`,
        l=>l.endsWith(label),'native origin relation '+label,700);
      originCommandWitness=true;
    } catch(e2) {
      if(!String(e2).includes('Timeout: native origin relation')) throw e2;
    }
    return {bobberUuid:uuid(e),bobberId:e.id,playerEntityId:b.entity.id,
      spawnPacketOwnerEntityId:packet.objectData,originCommandWitness};
  }
  async function removed(b,e) {
    await waitUntil(()=>!byId(b,e.id),'server destroyed exact bobber after real reel',1800);
    const label='QA_ORIGINS_BOBBER_ABSENT_'+e.id;
    await witness(`execute unless entity ${selector(e)} run say ${label}`,
      l=>l.endsWith(label),'same native UUID absent after reel');
  }
  async function cast(b,direction) {
    const live=new Set(hooks(b).map(e=>e.id));
    const p=b.entity.position;
    await b.lookAt(p.offset(...direction),true);
    const begin=await clock();
    b.activateItem();
    const e=await waitUntil(()=>hooks(b).find(x=>!live.has(x.id)),'new actual native bobber from rod use',1600);
    return {e,begin};
  }
  const before=[angler.experience.points,observer?.experience.points];
  const trajectory=[];
  // Real trial aiming from a single validated bank, no teleporting the hook
  // and no waiting for randomly scheduled bites. Retry aims promptly reel
  // their own missed hook, so the next attempt is another genuine rod use.
  let held, castTick, steady;
  for (const direction of [[0,-1.9,-1],[0,-2.4,-1],[0,-2.9,-1],[-.4,-2,-1.4],[0,-1.4,-1]]) {
    const {e,begin}=await cast(angler,direction);
    const samples=[];
    try {
      await waitUntil(()=>{
        const current=byId(angler,e.id);
        if(!current) return false;
        const pos=current.position;
        const now=recordPosition(pos);
        if(samples.at(-1)?.join()!==now.join()) samples.push(now);
        steady=isWaterPosition(pos);
        return steady;
      },'real bobber enters one of five source cells',1050);
      held=e;
      castTick=begin;
      await sleep(250);
      check(isWaterPosition(byId(angler,e.id)?.position??{x:0,y:0,z:0}),'native bobber remains in marked water, not a transient overflight');
      trajectory.push(...samples,recordPosition(byId(angler,e.id).position));
      break;
    } catch(e2) {
      if(held||!String(e2).includes('Timeout: real bobber enters')) throw e2;
      traces.push({direction,samples});
      angler.activateItem();
      await removed(angler,e);
    }
  }
  check(held,'one genuine cast settled in the authored water');
  const p=byId(angler,held.id).position;
  const waterX=Math.floor(p.x),waterZ=Math.floor(p.z);
  const wetOwner=await owner(held,angler,'QA_ORIGINS_WET_BOBBER_OWNER');
  await witness(`execute if block ${waterX} 104 ${waterZ} minecraft:water[level=0] run say QA_ORIGINS_BOBBER_SOURCE`,
    l=>l.endsWith('QA_ORIGINS_BOBBER_SOURCE'),'server-confirmed source cell under current bobber');
  const native=[waterX,104,waterZ];
  const state=await witness(`data get entity ${selector(held)} OnGround`,l=>l.includes('has the following entity data:'),
    'real bobber OnGround state');
  check(state.endsWith('0b'),'bobber in marked water is not resting on a solid block');
  const rawPosition=await witness(`data get entity ${selector(held)} Pos`,
    l=>l.includes('has the following entity data:'),'authoritative bobber position in marked water');
  const xyz=rawPosition.split('has the following entity data:').at(-1).match(/-?\d+(?:\.\d+)?(?:E[+-]?\d+)?(?=d)/gi)?.map(Number);
  check(xyz?.length===3&&isWaterPosition({x:xyz[0],y:xyz[1],z:xyz[2]}),
    'native server Pos agrees with the finite target water area');
  if(waitForNaturalBite) {
    const budgetTicks=1800;
    const observeStarting=await clock();
    let checkedTick=observeStarting,nextProbe=0,bite;
    await waitUntil(async()=>{
      bite=transitions.find(event=>event.entityId===held.id&&event.value);
      if(bite) return true;
      check(byId(angler,held.id)?.uuid===held.uuid,'same native bobber remains out during natural wait');
      if(Date.now()>=nextProbe) {
        checkedTick=await clock();
        nextProbe=Date.now()+1000;
      }
      return checkedTick-observeStarting>=budgetTicks;
    },'native bite or bounded natural wait budget',115000);
    const biteTick=await clock();
    if(!bite) {
      angler.activateItem();
      await removed(angler,held);
      await sleep(350);
      return {rodSetup:'plain fixture-issued rod',sourceCell:native,serverBobberPos:xyz,wetOwner,
        naturalBiteObserved:false,elapsedWaitTicks:biteTick-observeStarting,waitBudgetTicks:budgetTicks,
        reelWithNoBite:true,itemOrXpPayout:items(angler).length>0||
          angler.experience.points!==before[0]||payoutEntities.length>0,
        interceptionInstalled:false,suppressionVerified:false};
    }
    check(bite.position&&WATER_CELL.has(`${Math.floor(bite.position[0])},${Math.floor(bite.position[2])}`),
      'native bite event still belongs to hook over the five marked cells');
    const expired=await waitUntil(()=>transitions.find(e=>e.entityId===held.id&&!e.value&&e.time>bite.time),
      'same bobber native biting=false without any reel',9500);
    const expireTick=await clock();
    const sound=splashes.find(s=>Math.abs(s.time-bite.time)<800&&dist({x:s.position[0],y:s.position[1],z:s.position[2]},xyz)<2);
    const dip=dips.filter(p=>p.entityId===held.id&&Math.abs(p.time-bite.time)<700).sort((a,b)=>a.deltaY-b.deltaY)[0];
    const particleWindow=ripples.filter(r=>Math.abs(r.time-bite.time)<420&&
      Math.hypot(r.position[0]-bite.position[0],r.position[2]-bite.position[2])<1.25);
    const ripple=particleWindow.find(r=>r.name==='bubble'||r.name==='fishing'||r.name==='splash');
    const motionWindow=positions.filter(p=>p.entityId===held.id&&Math.abs(p.time-bite.time)<500);
    const startingY=bite.position[1];
    const low=motionWindow.filter(p=>p.time>=bite.time).sort((a,b)=>a.position[1]-b.position[1])[0];
    const absoluteDip=low?Number((startingY-low.position[1]).toFixed(4)):0;
    const independent=Boolean(sound||ripple||(dip&&dip.deltaY<=-.02)||absoluteDip>=.025);
    check(byId(angler,held.id)?.uuid===held.uuid,'same hook remains after naturally missed bite');
    const reelTick=await clock();
    angler.activateItem();
    await removed(angler,held);
    await sleep(400);
    check(items(angler).length===0&&angler.experience.points===before[0]&&payoutEntities.length===0,
      'empty reel spawned no catch or XP entity and changed neither inventory nor XP');
    return {rodSetup:'plain fixture-issued rod',sourceCell:native,serverBobberPos:xyz,wetOwner,
      naturalBiteObserved:true,positionAtBite:bite.position,biteMetadataIndex:bite.metadataIndex,biteTransitionSequence:[bite.value,expired.value],
      independentBiteWitness:independent,
      nativeRipple:ripple?{name:ripple.name,count:ripple.count,position:ripple.position,offsetMs:ripple.time-bite.time}:null,
      nativePositionDip:low?{deltaDownFromBite:absoluteDip,position:low.position,offsetMs:low.time-bite.time}:null,
      nativeSplash:sound?{name:sound.name,position:sound.position,offsetMs:sound.time-bite.time}:null,
      nativeDip:dip?{blockDeltaY:dip.deltaY,offsetMs:dip.time-bite.time}:null,
      elapsedTicksFromCastToBite:biteTick-castTick,elapsedGameTicksBiteWindow:expireTick-biteTick,
      elapsedGameTicksExpiryToReel:reelTick-expireTick,itemOrXpPayout:false,
      itemOrXpEntityPackets:payoutEntities.length,interceptionInstalled:false,suppressionVerified:false};
  }
  const other=await cast(observer,[-2,-1,0]);
  check(other.e.uuid!==held.uuid,'other rod created its own distinct native bobber');
  const otherOwner=await owner(other.e,observer,'QA_ORIGINS_OTHER_BOBBER_OWNER');
  observer.activateItem();
  await removed(observer,other.e);
  check(byId(angler,held.id)?.uuid===held.uuid,'other client reeling did not retract the wet bobber');
  await owner(held,angler,'QA_ORIGINS_WET_BOBBER_STILL_OWNED');
  const reelTick=await clock();
  check(reelTick-castTick<95&&!bites.has(held.id),'reel before first native bite or 5-second vanilla catch window');
  angler.activateItem();
  await removed(angler,held);
  const endTick=await clock();
  await sleep(300);
  check(items(angler).length===0&&items(observer).length===0&&before[0]===angler.experience.points
    &&before[1]===observer.experience.points,'neither caught items nor XP');
  return {rodSetup:'plain rods issued to both fixture clients, not progression',
    actualCast:true, placedOnlyActors:true, sourceCell:native, serverBobberPos:xyz, settledTrajectory:trajectory,
    missedOwnCastsReeled:traces, ownerWitness:true, wetOwner, otherOwner, nativeNotOnGround:true,
    otherClientActualCastAndReel:true, otherReelProtectedOriginal:true, ownerRealReel:true,
    elapsedTicksBeforeOwnReel:reelTick-castTick, ticksToConfirmDisappearance:endTick-reelTick,
    biteSeenBeforeReel:false, itemOrXpPayout:false, interceptionInstalled:false, suppressionVerified:false};
}
