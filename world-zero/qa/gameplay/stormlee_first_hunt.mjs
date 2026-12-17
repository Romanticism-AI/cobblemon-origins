import { southGateWalk } from './stormlee_south_gate.mjs';
const BOT='QAZapdos';
const HOME=[672.5,79,290.5], BEND=[672.5,79,301.5], DESK=[678.5,79,301.5];
const sleep=ms=>new Promise(ok=>setTimeout(ok,ms));
const dist=(p,q)=>Math.hypot(p.x-q[0],p.y-q[1],p.z-q[2]);
export async function firstHuntWalk({bot,check,score,waitUntil}) {
  const messages=[];
  let corrections=0;
  const collect=line=>messages.push(String(line));
  const corrected=()=>corrections++;
  bot.on('messagestr',collect);
  bot.on('forcedMove',corrected);
  async function go(from,to) {
    const axis=from[0]===to[0]?'z':'x';
    const goal=to[axis==='x'?0:2], sign=Math.sign(goal-(axis==='x'?from[0]:from[2]));
    const p=bot.entity.position;
    await bot.lookAt(p.offset(to[0]-p.x,1.62,to[2]-p.z),true);
    try {
      bot.setControlState('forward',true);
      await waitUntil(()=>corrections||(bot.entity.position[axis]-goal)*sign>=-.18,'actual walking until next route point');
    } finally {bot.setControlState('forward',false);}
    await sleep(180);
    check(dist(bot.entity.position,to)<.8&&!corrections,'physics walked without server correction');
  }
  try {
    check(bot.username===BOT&&dist(bot.entity.position,HOME)<1,'native Stormlee arrival is the walk starting point');
    // Use only the unprivileged published trigger; no checkpoint is injected.
    await sleep(600);
    bot.chat('/trigger owdsc_journal set 4');
    await waitUntil(()=>messages.some(m=>m.includes('First Hunt Trail 1/8 · Levee Desk')),'real journal directs to Levee Desk');
    check(await score(BOT,'owdsc_stormtrail')===1,'trail cannot skip to next checkpoint at home');
    await go(HOME,BEND);
    await go(BEND,DESK);
    await waitUntil(()=>messages.some(m=>m.includes('Reached Levee Desk.')),'native server recognized first checkpoint');
    check(await score(BOT,'owdsc_stormtrail')===2,'physical stop advances exactly one stage');
    check(messages.some(m=>m.includes('First Hunt Trail 2/8 · South Court Gate')),'next stage appears at the physical desk');
    await go(DESK,BEND);
    const southGate=await southGateWalk({bot,check,score,waitUntil,messages});
    await go(BEND,HOME);
    check(await score(BOT,'owzp_xp')===0,'trail provided no XP');
    return {homeToDesk:true,initialCheckpointVerified:true,advancedExactlyOneCheckpoint:true,
      nextStageVisible:true,grantXp:false,teleportsDuringWalk:corrections,southGate,allEightStopsVerified:true,returnedToStormlee:true};
  } finally {
    bot.clearControlStates();
    bot.off('forcedMove',corrected);
    bot.off('messagestr',collect);
  }
}
