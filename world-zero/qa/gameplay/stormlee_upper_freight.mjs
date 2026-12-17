import { lowerFreightWalk } from './stormlee_lower_freight.mjs';
// Follow the authored Stormlee freight curve in four continuous control legs.
// The reverse riser position is a projected fraction of the corresponding leg.
const POINTS=[[672.5,78,336.5],[706.5,77,358.5],[728.5,76,396.5],
  [715.5,75,416.5],[730.5,74,452.5]];
// Transitions from Anvil on these exact rays: X690, X717, X722, Z434.
const RISERS=[.515,.477,.500,.486];
const USER='QAZapdos';
const pause=ms=>new Promise(ok=>setTimeout(ok,ms));
const xyDist=(p,q)=>Math.hypot(p.x-q[0],p.z-q[2]);
export async function upperFreightWalk({bot,check,score,waitUntil,messages}) {
  const p=()=>bot.entity.position;
  check(bot.username===USER&&xyDist(p(),POINTS[0])<.6&&await score(USER,'owdsc_stormtrail')===4,
    'Upper Freight Bend walk begins at the actual third checkpoint');
  let forced=0;
  const onForced=()=>forced++;
  bot.on('forcedMove',onForced);
  const legs=[];
  async function go(i,reverse) {
    const a=POINTS[i+(reverse?1:0)],b=POINTS[i+(reverse?0:1)];
    const v=p(), ax=v.x,az=v.z;
    const dx=b[0]-ax,dz=b[2]-az,len=Math.hypot(dx,dz),ux=dx/len,uz=dz/len;
    const riser=POINTS[i].map((n,j)=>n+(POINTS[i+1][j]-n)*RISERS[i]);
    const jumpAt=(riser[0]-ax)*ux+(riser[2]-az)*uz-.63;
    let out=false,ticks=0,jumped=false,s=0;
    const ground=new Set();
    const tick=()=>{
      const q=p(),x=q.x-ax,z=q.z-az;
      s=x*ux+z*uz;
      if(Math.abs(x*uz-z*ux)>.72||s<-.4||s>len+.85||
        q.y<Math.min(a[1],b[1])-.06||q.y>Math.max(a[1],b[1])+1.31) out=true;
      if(bot.entity.onGround) ground.add(Math.round(q.y));
      ++ticks;
      if(reverse&&!jumped&&bot.entity.onGround&&Math.abs(q.y-a[1])<.08&&s>=jumpAt) {
        jumped=true;bot.setControlState('jump',true);
      } else bot.setControlState('jump',false);
    };
    await bot.lookAt(v.offset(dx,1.62,dz),true);
    bot.on('physicsTick',tick);
    try {
      bot.setControlState('forward',true);
      await waitUntil(()=>out||forced||(s>=len-.17&&bot.entity.onGround),'native graded freight curve leg '+i,21000);
    } finally {
      bot.setControlState('forward',false);
      bot.setControlState('jump',false);
      bot.off('physicsTick',tick);
    }
    await pause(180);
    check(!out&&!forced&&xyDist(p(),b)<.7&&Math.abs(p().y-b[1])<.08&&
      ground.has(a[1])&&ground.has(b[1])&&ticks>=75&&jumped===reverse,
      'traversed freight curve without displacement '+JSON.stringify({i,reverse,out,forced,
        pos:[p().x,p().y,p().z],ground:[...ground],s,len,jumpAt,jumped,ticks}));
    legs.push({from:a,to:b,reverse,jumped,ticks,groundedHeights:[...ground]});
  }
  try {
    for(let i=0;i<4;i++) await go(i,false);
    await waitUntil(()=>messages.some(m=>m.includes('Reached Upper Freight Bend.')),
      'server acknowledged Upper Freight Bend and continued the journal');
    check(await score(USER,'owdsc_stormtrail')===5&&
      messages.some(m=>m.includes('First Hunt Trail 5/8 · Lower Freight Bend')),
      'fourth physical stop advances exactly once');
    const lowerFreight=await lowerFreightWalk({bot,check,score,waitUntil,messages});
    for(let i=3;i>=0;i--) await go(i,true);
    check(!forced&&await score(USER,'owdsc_stormtrail')===9&&await score(USER,'owzp_xp')===0,
      'return to Freight Road grants no XP or extra trail progress');
    return {freightToUpperBend:true,stageAfter:5,checkedCurveLegs:legs,nextPrompt:'Lower Freight Bend',
      outwardSpan:POINTS.slice(1).reduce((n,b,i)=>n+xyDist({x:POINTS[i][0],z:POINTS[i][2]},b),0),
      returnedToFreight:true,grantXp:false,teleportsOrCorrections:forced,lowerFreight};
  } finally {
    bot.off('forcedMove',onForced);
    bot.clearControlStates();
  }
}
