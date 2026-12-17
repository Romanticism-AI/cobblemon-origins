const NS='origins_stormcut', INPUT='owhl_use';
const LOW=[2044.5,138,-974.5], TOP=[2044.5,140,-975.5], RIDGE=[2044.5,142,-979.5];
const RUNGS=[[2044,138,-975],[2044,139,-975]];
const SEAM=[2044,141,-975];
const USER='QAZapdos';
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const xyz=p=>[p.x,p.y,p.z];
const near=(p,q,d)=>p&&Math.hypot(p.x-q[0],p.y-q[1],p.z-q[2])<=d;
const tracked=['owz_realm','owpa_home','owzp_class','owzp_lv','owzp_xp','owzp_pt','owsuv_step',
  'owxw_r2','owrh_uses2','ocs_nonce','ocs_stage'];
export async function stormcutHandline({bot,command,score,check,enable,waitUntil,confirmStance}) {
  const pos=()=>bot.entity.position;
  const block=([x,y,z])=>bot.blockAt(pos().offset(x-pos().x,y-pos().y,z-pos().z));
  const slots=()=>JSON.stringify(bot.inventory.items().map(it=>[it.slot,it.name,it.count]));
  const state=async()=>{
    const result={};
    for(const k of tracked) result[k]=await score(USER,k);
    return result;
  };
  const before=await state(), inventory=slots();
  const rung=(name)=>RUNGS.every(point=>block(point)?.name===name);
  const owned=()=>score('#owned','owhl_ctl');
  const direct=()=>waitUntil(()=>block([2044,137,-975])?.name==='tuff'&&block([2044,138,-976])?.name==='andesite'&&
    block([2044,139,-976])?.name==='tuff'&&block([2044,141,-980])?.name==='polished_tuff',
    'exact native chunks loaded: lower catch, face, upper landing and existing ridge',16000);
  check(bot.username===USER&&bot.game.gameMode==='adventure'&&before.owzp_lv===6&&before.owzp_xp===15&&
    before.owsuv_step===3&&before.owxw_r2===4,'canonical service and actual survey earned Level 6; no injected prerequisite');
  check(await score('#armed','owhl_ctl')===0&&await owned()===0&&await score('#armed','ocs_ctl')===0,
    'initial private and combat authority OFF');
  async function setup(at) {
    let changed=Date.now();
    const correction=()=>changed=Date.now();
    bot.on('forcedMove',correction);
    try {
      command(`tp ${USER} ${at.join(' ')}`);
      await waitUntil(()=>near(pos(),at,.25)&&bot.entity.onGround&&Date.now()-changed>420,'settled fixture stance',25000);
      await confirmStance(USER,at);
    } finally {bot.off('forcedMove',correction)}
  }
  async function use(expect,enabled=true) {
    const inbox=[];
    const collect=m=>inbox.push(String(m));
    bot.on('messagestr',collect);
    try {
      bot.chat('/trigger '+INPUT+' set 1');
      await waitUntil(()=>inbox.some(l=>enabled?/Triggered.*owhl_use/.test(l):/cannot trigger this objective yet/i.test(l)),
        'native unfold trigger allowed='+enabled,4000);
      if(expect) await waitUntil(()=>inbox.some(l=>l.includes(expect)),'native handline '+expect,4500);
    } finally {bot.off('messagestr',collect)}
  }
  const look=async north=>{
    const p=pos();
    await bot.lookAt(p.offset(2044.5-p.x,1.62,north?-4:4),true);
  };
  await setup(RIDGE);
  await direct();
  check(rung('air'),'default original two air blocks');
  await use(null,false);
  await enable(NS+':operator/arm');
  await waitUntil(async()=>await score(USER,INPUT)===0,'native trigger enabled at nearby nonlanding position');
  await use('Stand on the tuff landing');
  check(await owned()===0&&rung('air'),'nearby wrong-foot position cannot unfold');
  await setup(LOW);
  await direct();
  // One explicit reversible negative-control obstruction; the actual two rung
  // cells remain air. This is removed before physical climbing is measured.
  command('execute in minecraft:overworld if block '+SEAM.join(' ')+' minecraft:air run setblock '+SEAM.join(' ')+' minecraft:stone keep');
  await waitUntil(()=>block(SEAM)?.name==='stone','setup-only cap mismatch');
  try {
    await use('cannot be opened safely');
    check(await owned()===0&&rung('air')&&block(SEAM)?.name==='stone','cannot unfold or overwrite changed safety geometry');
  } finally {
    command('execute in minecraft:overworld if block '+SEAM.join(' ')+' minecraft:stone run setblock '+SEAM.join(' ')+' minecraft:air replace');
    await waitUntil(()=>block(SEAM)?.name==='air','fault-probe cap restored');
  }

  let forced=0, ascent, descent, leave;
  const correction=()=>forced++;
  bot.on('forcedMove',correction);
  async function steer(label,limit,run,tick) {
    bot.on('physicsTick',tick);
    try {
      bot.setControlState('forward',true);
      await waitUntil(()=>forced||run(),label,limit);
    } catch (error) {
      throw Error(label+' at '+JSON.stringify({feet:xyz(pos()),velocity:xyz(bot.entity.velocity),ground:bot.entity.onGround,rungs:RUNGS.map(p=>block(p)?.name)})+': '+error.message);
    } finally {
      bot.setControlState('forward',false);
      bot.setControlState('sneak',false);
      bot.setControlState('jump',false);
      bot.off('physicsTick',tick);
    }
    check(!forced,label+' no forced position update');
  }
  try {
    await look(true);
    bot.setControlState('forward',true);
    try {await wait(850)} finally {bot.setControlState('forward',false)}
    await wait(200);
    check(!forced&&Math.abs(pos().y-138)<.055&&bot.entity.onGround,
      'without ladder ordinary walking cannot surmount the exact two-block wall');

    await use('Stormcut Handline unfolded');
    await waitUntil(()=>rung('ladder'),'both visible native climbable blocks',6000);
    for(const point of RUNGS) check(block(point).getProperties().facing==='south'&&
      block(point).getProperties().waterlogged===false,'exact native ladder state and attachment');
    check(await owned()===1,'only these two rungs owned by the private layer');

    await look(true);
    const start=xyz(pos()), up=[];
    let over=false;
    try { await steer('ordinary native upward handline movement',9000,
      ()=>over||(pos().y>=139.97&&pos().z<=-975.54&&bot.entity.onGround),()=>{
        const p=pos(), under=block(xyz(p))?.name;
        up.push({ y:Number(p.y.toFixed(3)), z:Number(p.z.toFixed(3)), ladder:under==='ladder' });
        // Vanilla also accepts the ordinary climb/jump control on a ladder.
        // It is never held on the floor, where it would be an unrelated leap.
        bot.setControlState('jump',under==='ladder'&&p.y<139.98&&!bot.entity.onGround);
        if(Math.abs(p.x-2044.5)>.32||p.y>140.32||p.y<137.95) over=true;
      }); } catch(error) {
      throw Error(error.message+' initial ladder trace '+JSON.stringify(up.slice(0,26))+' last trace '+JSON.stringify(up.slice(-12)));
    }
    await wait(240);
    check(!over&&near(pos(),TOP,.42)&&bot.entity.onGround&&up.some(q=>q.ladder&&q.y>139),
      'real ladder physics traversed to upper landing: '+JSON.stringify({start,last:xyz(pos()),up}));
    await confirmStance(USER,TOP);
    ascent={start,end:xyz(pos()),ticks:up.length,verticalRise:2,realRungContact:true};

    await enable(NS+':operator/disarm');
    await wait(450);
    check(await score('#armed','owhl_ctl')===0&&await owned()===1&&rung('ladder'),
      'explicit disarm while occupied leaves rungs until climber clears radius');

    await look(false);
    const high=xyz(pos()), down=[];
    // Walk over the upper lip onto the real ladder, then release the ordinary
    // move key while the ladder slows the drop to the natural lower catch.
    await steer('ordinary step onto descent',7500,
      ()=>pos().z>=-974.68,()=>{
        const p=pos(),k=block(xyz(p))?.name;
        down.push({y:p.y,z:p.z,ladder:k==='ladder',velocity:bot.entity.velocity.y});
      });
    const watcher=()=>{
      const p=pos();
      down.push({y:p.y,z:p.z,ladder:block(xyz(p))?.name==='ladder',velocity:bot.entity.velocity.y});
    };
    bot.on('physicsTick',watcher);
    try {
      await waitUntil(()=>forced||(Math.abs(pos().y-138)<.06&&bot.entity.onGround),
        'ordinary ladder descent caught by native lower bench',7000);
    } finally {bot.off('physicsTick',watcher)}
    check(!forced&&near(pos(),LOW,.47)&&down.some(q=>q.ladder&&q.y<139.93&&q.y>138.18),
      'native descent contacted a real rung on the way to lower bench: '+JSON.stringify({high,last:xyz(pos()),down}));
    check(await owned()===1&&rung('ladder'),'deferred retraction still protects lower climber');
    await confirmStance(USER,LOW);
    descent={start:high,end:xyz(pos()),ticks:down.length,realRungContact:true};

    await look(false);
    const exit=[];
    await steer('walked safely clear of the local handline radius',10000,
      ()=>pos().z>=-971.65&&bot.entity.onGround,()=>{
        const p=pos(),f=block([p.x,p.y-1,p.z])?.name;
        exit.push({feet:xyz(p),floor:f,grounded:bot.entity.onGround});
      });
    await waitUntil(()=>rung('air'),'owned ladder retracted after safety envelope cleared',5000);
    check(exit.some(l=>l.grounded&&l.feet[1]>=137)&&exit.some(l=>l.grounded&&l.feet[1]<=135)&&
      exit.every(l=>l.feet[1]>=133.9),'natural dry retreat from lower catch rather than a fall');
    await direct();
    check(await owned()===0&&await score('#armed','owhl_ctl')===0&&await score('#armed','ocs_ctl')===0&&
      JSON.stringify(await state())===JSON.stringify(before)&&inventory===slots(),'settled reset, exact unchanged original anchors, no progression/authority');
    leave={feet:xyz(pos()),ticks:exit.length,changedOriginalCells:0};
  } finally {
    bot.clearControlStates();
    bot.off('forcedMove',correction);
    await enable(NS+':operator/disarm');
  }
  return {earnedLevel6:true,initiallyOff:true,wrongStanceDenied:true,invalidShapeNoWrites:true,
    originalWallStopsWalking:true,nativeLadderPhysics:true,ascent,descent,deferredRetractionWhileOccupied:true,
    retractedWhileClear:true,leave,physicalCorrections:forced,noProgressNoReward:true,
    setupPositions:[RIDGE,LOW],negativeProbeRestored:true,dungeonGateUntouched:true};
}
