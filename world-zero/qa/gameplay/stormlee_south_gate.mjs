import { freightRoadWalk } from './stormlee_freight_road.mjs';
// Continue the real journal at Levee Desk; the first leg established stage 2.
const GATE=[672.5,76,320.5];
const BEND=[672.5,79,301.5];
const USER='QAZapdos';
const center=672.5;
const near=(p,a,t)=>p&&Math.hypot(p.x-a[0],p.y-a[1],p.z-a[2])<=t;
const yFor=z=>z<309?79:z<313?78:z<317?77:76;
const pause=ms=>new Promise(ok=>setTimeout(ok,ms));

export async function southGateWalk({bot,check,score,waitUntil,messages}) {
  check(bot.username===USER&&bot.game.gameMode==='adventure'&&near(bot.entity.position,BEND,.75),
    'walked back from the real Levee Desk to the center of Stormlee Court');
  check(await score(USER,'owdsc_stormtrail')===2,'gate checkpoint is still unvisited');
  const exactRamp=()=>Array.from({length:20},(_,i)=>301+i).every(z=>{
    const y=yFor(z),p=bot.entity.position;
    const block=h=>bot.blockAt(p.offset(672-p.x,h-p.y,z-p.z))?.name;
    return block(y-1)==='andesite'&&block(y)==='air'&&block(y+1)==='air';
  });
  await waitUntil(exactRamp,'authored Stormlee grade and dry headroom loaded');
  const heights=new Set(), ramp=new Set(), jumps=new Set();
  let ticks=0,forced=0,leftLane=false,ascending=false;
  const correction=()=>forced++;
  const physics=()=>{
    const p=bot.entity.position;
    if (Math.abs(p.x-center)>.32||p.y<75.99||p.y>80.3||p.z<300.7||p.z>321.5) {
      leftLane=true;
      return;
    }
    const z=Math.floor(p.z);
    if (!ascending) {
      ticks++;
      ramp.add(z);
      if (bot.entity.onGround&&Math.abs(p.y-yFor(z))<.08) heights.add(yFor(z));
      return;
    }
    // Only jump from the lower side of each of the three actual risers.
    const riser=[317,313,309].find(r=>!jumps.has(r)&&p.z>r-.31&&p.z<r+.62);
    if (riser!==undefined&&bot.entity.onGround&&Math.abs(p.y-yFor(riser))<.08) {
      jumps.add(riser);
      bot.setControlState('jump',true);
    } else {
      bot.setControlState('jump',false);
    }
  };
  async function go(goal,dir) {
    const p=bot.entity.position;
    await bot.lookAt(p.offset(goal[0]-p.x,1.62,goal[2]-p.z),true);
    try {
      bot.setControlState('forward',true);
      await waitUntil(()=>leftLane||forced||
        (dir*(bot.entity.position.z-goal[2])>=-.17&&bot.entity.onGround),
      'physical Stormlee '+(dir===1?'Gate descent':'return up the court'),16000);
    } finally {
      bot.setControlState('forward',false);
      bot.setControlState('jump',false);
    }
    await pause(180);
    check(!leftLane&&!forced&&near(bot.entity.position,goal,.62),'reached actual physical stop without correction');
  }

  bot.on('forcedMove',correction);
  bot.on('physicsTick',physics);
  try {
    await go(GATE,1);
    await waitUntil(()=>messages.some(m=>m.includes('Reached South Court Gate.')),
      'server recognized physical South Court Gate checkpoint');
    check(await score(USER,'owdsc_stormtrail')===3,'the walked gate advances exactly one trail stage');
    check(messages.some(m=>m.includes('First Hunt Trail 3/8 · Freight Road')),'journal shows Freight Road next, not as reached');
    check(ticks>=70&&[79,78,77,76].every(y=>heights.has(y))&&
      Array.from({length:20},(_,i)=>301+i).every(z=>ramp.has(z)),
    'traversed each ramp column and grounded on four different heights without jumping on descent');
    bot.off('physicsTick',physics);
    const freightRoad=await freightRoadWalk({bot,check,score,waitUntil,messages});
    bot.on('physicsTick',physics);
    ascending=true;
    await go(BEND,-1);
    check(jumps.size===3,'return climbed the same three grade changes with normal client jumps');
    check(await score(USER,'owdsc_stormtrail')===5,'return did not advance beyond Upper Freight Bend');
    check(await score(USER,'owzp_xp')===0,'gate and return granted no XP');
    check(!forced&&!leftLane,'no forced displacement before final confirmation');
    return { deskToGate:true,advancedExactlyOneCheckpoint:true,freightRoadPromptVisible:true,
      rampSpan:19,verticalDescent:3,descentTicks:ticks,descentGroundHeights:[...heights],
      traversedRampColumns:ramp.size,returnedUpSameRamp:true,returnJumpCount:jumps.size,
      grantXp:false,teleportsDuringWalk:forced,freightRoad };
  } finally {
    bot.off('physicsTick',physics);
    bot.off('forcedMove',correction);
    bot.clearControlStates();
  }
}
