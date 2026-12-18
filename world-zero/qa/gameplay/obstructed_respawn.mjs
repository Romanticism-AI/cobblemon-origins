// Negative runtime scenario on the disposable, loopback-only Vanilla fixture.
// Console prepares the fall and temporarily obstructs reviewed air, never
// rewrites realm, class, spawnpoint, health, or the pending death score.
const profiles=Object.freeze({
  QAArticuno:{home:'Stillwing Sanctuary',position:[-1175.5,116,-501.5],realm:1,role:3,label:'ARTICUNO'},
  QAZapdos:{home:'Stormlee Sanctuary',position:[672.5,79,290.5],realm:2,role:2,label:'ZAPDOS'},
  QAMoltres:{home:'Emberwell Sanctuary',position:[-895.5,104,673.5],realm:3,role:4,label:'MOLTRES'},
});
export const knownObstructedHomes=Object.freeze(Object.values(profiles).map(p=>p.home));
const ARCHIVE=[-89.5,76,-100.5];
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const near=(p,[x,y,z])=>p&&Math.hypot(p.x-x,p.y-y,p.z-z)<1;

export async function obstructedRespawn({bot,command,score,check,waitUntil,witness,allRealms=false}) {
  const BOT=bot.username;
  const p=Object.hasOwn(profiles,BOT)?profiles[BOT]:null;
  check(p&&(allRealms||BOT==='QAZapdos')&&bot.game.gameMode==='adventure','only the designated runner and fixture profiles');
  const {position:SANCTUARY,home,realm,role,label:realmLabel}=p;
  const CELLS=[0,1].map(h=>[Math.floor(SANCTUARY[0]),SANCTUARY[1]+h,Math.floor(SANCTUARY[2])].join(' '));
  check(near(bot.entity?.position,SANCTUARY),'profile at exact fixture coordinates for '+home);
  const current=obj=>score(BOT,obj);
  const matchBlocks=(block,label)=>witness(
    `execute in minecraft:overworld ${CELLS.map(cell=>`if block ${cell} minecraft:${block}`).join(' ')}`,
    'QA_OBSTRUCTED_'+realmLabel+'_'+label
  );
  const unchanged=async()=>{
    check(await current('owz_realm')===realm,'original realm binding preserved');
    check(await current('owzp_class')===role,'original class preserved');
    check(await current('owpa_slot1')===1,'first skill slot stayed unlocked');
  };
  await unchanged();
  await matchBlocks('air','PREFLIGHT');
  command(`tp ${BOT} ${ARCHIVE.join(' ')}`);
  await waitUntil(()=>near(bot.entity?.position,ARCHIVE),'player safely away from pad before obstruction');
  let deaths=0,respawns=0,homeWhileBlocked=false,fallSeen=false,obstructionAttempted=false;
  const move=()=>{
    const p=bot.entity?.position;
    if(p&&p.y>130&&Math.hypot(p.x-ARCHIVE[0],p.z-ARCHIVE[2])<1)fallSeen=true;
    if(obstructionAttempted&&deaths&&Object.values(profiles).some(h=>near(p,h.position)))homeWhileBlocked=true;
  };
  const die=()=>{deaths++};
  const spawn=()=>{if(deaths)respawns++};
  bot.on('move',move);
  bot.on('death',die);
  bot.on('spawn',spawn);
  try {
    try {
      obstructionAttempted=true;
      command(`fill ${CELLS.join(' ')} minecraft:stone replace minecraft:air`);
      await matchBlocks('stone','BLOCKS_PRESENT');
      command(`tp ${BOT} ${ARCHIVE[0]} 150 ${ARCHIVE[2]}`);
      await waitUntil(()=>fallSeen,'controlled fall observed away from home');
      await waitUntil(()=>deaths===1&&respawns===1&&bot.health>0,'native death and safe fallback spawn');
      await waitUntil(()=>near(bot.entity?.position,ARCHIVE),'blocked home falls back to Threshold Archive');
      for(let tick=0;tick<3;tick++) {
        check(await current('owca_death')===1,'pending death marker was retained while home was unsafe');
        check(!homeWhileBlocked&&near(bot.entity?.position,ARCHIVE),'no successful home teleport through blocked pad');
        await sleep(180);
      }
      await unchanged();
    } finally {
      if(obstructionAttempted) {
        obstructionAttempted=false;
        command(`fill ${CELLS.join(' ')} minecraft:air replace minecraft:stone`);
        await matchBlocks('air','ROLLBACK');
      }
    }
    await waitUntil(()=>near(bot.entity?.position,SANCTUARY)&&bot.health>0,
      'restoring air automatically returned the living player to '+home);
    await waitUntil(async()=>(await current('owca_death'))===0,'death marker cleared only after safe return');
    await waitUntil(async()=>(await current('owz_entry_safe'))===0,'recovery protection expired normally');
    await unchanged();
    check(deaths===1&&respawns===1,'safe delayed return did not kill or respawn the player again');
    check(!homeWhileBlocked,'never observed a home position during the obstruction');
  } finally {
    bot.off('move',move);
    bot.off('death',die);
    bot.off('spawn',spawn);
  }
  return {home,realm,role, controlledObstruction:true, nativeDeath:true,
    safeArchiveFallback:true, retainedDeathMarker:true, originalBindingPreserved:true,
    blocksRestored:true, automaticHomeReturn:true, markerClearedAfterReturn:true,
    additionalDeaths:0, protectionExpiredNaturally:true};
}
