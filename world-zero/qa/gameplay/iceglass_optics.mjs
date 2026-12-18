// Native private opt-in puzzle only. Operator TP arranges starting stances,
// not access, scores, ray hits, player actions, or puzzle results.
const BOT='QAArticuno';
const HOME=[-1176,116,-502];
const SURVEY=[
  {feet:[-1794,84,-1091],level:4,xp:6},
  {feet:[-1783,82,-1076],level:5,xp:10},
  {feet:[-1770,81,-1057],level:6,xp:15},
];
// Exact Iceglass anchors from the generated Starter-Placement-Manifest.
const DEEP_SURVEY=[
  {feet:[-1450,123,-1902],level:7,xp:21},
  {feet:[-1450,123,-1885],level:8,xp:28},
  {feet:[-1431,125,-1872],level:9,xp:36},
  {feet:[-1445,122,-1919],level:10,xp:45},
];
const ICE={
  ground:{feet:[-1448,123,-1902],target:[-1447,124,-1902]},
  west:{feet:[-1456,123,-1890],target:[-1457,124,-1890]},
  east:{feet:[-1444,123,-1890],target:[-1443,124,-1890]},
  rail:{feet:[-1430,125,-1870],target:[-1431,126,-1869]},
};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));

export async function iceglassOptics({bot,command,score,check,enable,waitUntil,confirmStance}) {
  check(bot.username===BOT,'only the disposable Articuno QA actor');
  const read=k=>score(BOT,k);
  const before=await read('owzp_pt');
  check(await read('owzp_lv')===3 && await read('owzp_xp')===3,'earned first service level');
  check(await read('owxw_r1')===4 && await read('owxw_xp_step')===3,'canonical service real receipt');
  const want=(objective,n)=>waitUntil(async()=>(await read(objective))===n,`${objective}=${n}`);
  async function at([x,y,z]) {
    await command(`tp ${BOT} ${x+.5} ${y} ${z+.5}`);
    await waitUntil(()=> {
      const p=bot.entity?.position;
      return p && bot.entity.onGround && Math.hypot(p.x-x-.5,p.y-y,p.z-z-.5)<.35;
    },`physical feet ${x} ${y} ${z}`);
    await confirmStance(BOT,[x+.5,y,z+.5]);
    await sleep(450);
  }
  let lastAim;
  const readinessRestages=[];
  async function aim(target) {
    lastAim=target;
    const p=bot.entity.position;
    if(!target) await bot.lookAt(p.offset(0,8,0),true);
    else {
      const [x,y,z]=target;
      await bot.lookAt(p.offset(x+.5-p.x,y+.5-p.y,z+.5-p.z),true);
    }
    await sleep(120);
  }
  async function use(n,regex,label,site) {
    // The server only exposes the native trigger once the entire geometry
    // is loaded and this exact physical stance is eligible. A client-side
    // teleport acknowledgment or a fixed delay is not that witness.
    try {
      const feet=Object.values(ICE)[site-1].feet;
      const ready=async()=>{
        const p=bot.entity.position;
        return bot.entity.onGround&&Math.hypot(p.x-feet[0]-.5,p.y-feet[1],p.z-feet[2]-.5)<.35&&
          await read('owio_site')===site&&await read('owio_use')===0;
      };
      try {
        await waitUntil(ready,'native Iceglass stance and trigger ready: '+label,6500);
      } catch (first) {
        if (!String(first.message).startsWith('Timeout: native Iceglass stance')) throw first;
        // Fresh setup only before input. A stale site score is not proof the
        // player still occupies the native stance; never replay a sent input.
        readinessRestages.push({ label, site });
        await at(feet);
        await aim(lastAim);
        await waitUntil(ready,'native Iceglass stance and trigger ready after recenter: '+label,12500);
      }
    } catch (e) {
      const p=bot.entity.position;
      const diagnostics={feet:[p.x,p.y,p.z],onGround:bot.entity.onGround,gameMode:bot.game.gameMode};
      for(const k of ['owio_site','owio_use','owio_cd','owz_realm','owz_entry_safe','owzp_lv']) diagnostics[k]=await read(k);
      diagnostics.gate=await score('#private','owio_gate');
      diagnostics.arrival=await score('#armed','owca_gate');
      command('execute in minecraft:overworld if function origins_iceglass_optics:geometry/ready run say QA_ICEGLASS_GEOMETRY_READY');
      await sleep(400);
      throw Error(e.message+' '+JSON.stringify(diagnostics));
    }
    const lines=[];
    const observe=msg=>lines.push(String(msg));
    bot.on('messagestr',observe);
    try {
      bot.chat(`/trigger owio_use set ${n}`);
      const m=await waitUntil(()=>lines.map(msg=>msg.match(regex)).find(Boolean),label);
      await want('owio_cd',0);
      await sleep(160); // next eligible tick enables the trigger again
      return m;
    } finally {bot.off('messagestr',observe);}
  }

  await enable('origins_canonical_survey:operator/arm');
  try {
    for(const stop of SURVEY) {
      await at(stop.feet);
      await want('owzp_lv',stop.level);
      await want('owzp_xp',stop.xp);
    }
    check(await read('owsuv_step')===3 && await read('owzp_pt')===before+3,
          'three physically grounded route milestones earned three levels and points');
  } finally { await enable('origins_canonical_survey:operator/disarm'); }

  let west,east,correct;
  await command('scoreboard players set #private owio_gate 1');
  await waitUntil(async()=>await score('#private','owio_gate')===1,'private Iceglass gate');
  try {
    await at(ICE.ground.feet);
    await aim(null);
    await use(1,/Aim at the engraved block/,'mis-aim rejected by native ray',1);
    check(await read('owio_ok')===0,'look-away ray fails');
    await aim(ICE.ground.target);
    await use(1,/Observation started/,'ground lens opens exercise',1);
    await want('owio_stage',1);
    await at(ICE.west.feet);
    await aim(ICE.west.target);
    west=(await use(1,/West Lens: reading (I{1,2})\./,'actual west reading',2))[1];
    await want('owio_wr',1);
    await at(ICE.east.feet);
    await aim(ICE.east.target);
    east=(await use(1,/East Lens: reading (I{1,2})\./,'actual east reading',3))[1];
    await want('owio_er',1);
    await at(ICE.rail.feet);
    await aim(ICE.rail.target);
    correct=west===east?2:3;
    await use(5-correct,/That line does not match your readings/,'wrong alignment rejected by native optics',4);
    check(await read('owio_stage')===1 && await read('owio_wr')===1 && await read('owio_er')===1,
          'wrong answer preserves attempt and both legitimate readings');
    await use(correct,/Iceglass Relay aligned/,'correct alignment confirmed by real client message',4);
    await want('owio_stage',2);
    check(await read('owio_wr')===0 && await read('owio_er')===0,'confirmed optics consumed observations');
    check(await read('owzp_lv')===6 && await read('owzp_xp')===15 && await read('owzp_pt')===before+3,
          'optics alignment did not pay XP or talent points');
  } finally {
    await command('scoreboard players set #private owio_gate 0');
    await at(HOME);
  }
  // Re-arm only the reviewed survey module. Destination placement is
  // disclosed; the real grounded floor check, ledger and XP are native.
  const advanced=[];
  await enable('origins_canonical_survey:operator/arm');
  try {
    await at(DEEP_SURVEY[3].feet);
    await sleep(700); // at least one native survey cycle at normal server speed
    check(await read('owsuv_step')===3 && await read('owzp_lv')===6 && await read('owzp_xp')===15,
          'visiting the return station early cannot skip the ordered survey');
    for (const [index,stop] of DEEP_SURVEY.entries()) {
      await at(stop.feet);
      await want('owzp_lv',stop.level);
      await want('owzp_xp',stop.xp);
      check(await read('owsuv_step')===index+4 && await read('owzp_pt')===before+4+index,
            'each physical survey station awards exactly one distinct stage');
      advanced.push({step:index+4,level:stop.level,xp:stop.xp});
    }
    await at(DEEP_SURVEY[0].feet);
    await sleep(700);
    check(await read('owzp_lv')===10 && await read('owzp_xp')===45 && await read('owzp_pt')===before+7
          && await read('owsuv_step')===7,'completed survey does not pay again on revisit');
  } finally {
    await enable('origins_canonical_survey:operator/disarm');
    await at(HOME);
  }
  return {readinessRestages,earnedLevel:6,xp:15,realMoraineSurveyMilestones:3,targetRayNegative:true,
          west,east,alignment:correct===2?'parallel':'crossed',wrongAlignmentRetainedReads:true,
          realIceglassOpticsStage:2,operatorWaypointPlacement:true,returnWalkVerified:false,
          guardianVictory:false,dungeonClear:false,progressionPayout:false,
          expedition:{advanced,reorderedStationDenied:true,completedRevisitDenied:true,
                      level:10,xp:45,unspentTalentPoints:before+7,classXpGrantedByOptics:false,
                      operatorWaypointPlacement:true,guardianVictory:false,walkBetweenStationsVerified:false}};
}
