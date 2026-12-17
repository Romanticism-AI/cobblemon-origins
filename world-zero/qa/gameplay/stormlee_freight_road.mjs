import { upperFreightWalk } from './stormlee_upper_freight.mjs';
// Continue the published Stormlee journal without changing its stage manually.
const X=672.5, USER='QAZapdos';
const yAt=z=>z<322?76:z<330?75:z<332?76:z<333?77:78;
const floorAt=z=>z===320||z>=335?'andesite':z<=330?'clay':'tuff';
const pause=ms=>new Promise(ok=>setTimeout(ok,ms));

export async function freightRoadWalk({bot,check,score,waitUntil,messages}) {
  let corrections=0, outside=false, ticking=0, direction=1;
  const columns=new Set(), grounded=new Set();
  const p=()=>bot.entity.position;
  const exact=()=>Array.from({length:17},(_,i)=>320+i).every(z=>{
    const v=p(), y=yAt(z);
    const at=h=>bot.blockAt(v.offset(672-v.x,h-v.y,z-v.z))?.name;
    return at(y-1)===floorAt(z)&&at(y)==='air'&&at(y+1)==='air';
  });
  const correction=()=>corrections++;
  const physics=()=>{
    const v=p();
    if(Math.abs(v.x-X)>.36||v.y<74.98||v.y>79.4||v.z<319.65||v.z>337.15) outside=true;
    if(direction===1) {
      ++ticking;
      const z=Math.floor(v.z);
      if(z>=320&&z<=336) {
        columns.add(z);
        if(bot.entity.onGround&&Math.abs(v.y-yAt(z))<.08) grounded.add(z);
      }
    }
  };
  const stable=(y,z,t=.34)=>bot.entity.onGround&&Math.abs(p().y-y)<.08&&
    Math.abs(p().x-X)<.34&&Math.abs(p().z-(z+.5))<=t;
  async function go(z,{jump=false}={}) {
    const target=z+.5, v=p(), sign=Math.sign(target-v.z);
    check(sign===direction,'continued in the intended direction across the freight stitch');
    await bot.lookAt(v.offset(X-v.x,1.62,target-v.z),true);
    const button=()=>bot.setControlState('jump',false);
    if(jump) bot.once('physicsTick',button);
    try {
      bot.setControlState('forward',true);
      if(jump) bot.setControlState('jump',true);
      await waitUntil(()=>outside||corrections||(p().z-target)*sign>=-.16,
        'native Stormlee road stride toward z='+z,12000);
    } finally {
      bot.off('physicsTick',button);
      bot.setControlState('forward',false);
      bot.setControlState('jump',false);
    }
    await pause(200);
    await waitUntil(()=>outside||corrections||stable(yAt(z),z,.44),
      'settled on authored Stormlee landing at z='+z,2800);
    check(!outside&&!corrections&&stable(yAt(z),z,.44),'physical landing on Stormlee road at z='+z);
  }

  check(bot.username===USER&&bot.game.gameMode==='adventure'&&stable(76,320,.63),
    'Freight Road leg starts from the walked South Court Gate');
  check(await score(USER,'owdsc_stormtrail')===3,'server expects the third journal stop');
  await waitUntil(exact,'loaded exact clay valley, tuff risers and Freight Road andesite');
  bot.on('forcedMove',correction);
  bot.on('physicsTick',physics);
  try {
    await go(329);
    await go(330,{jump:true});
    await go(331);
    await go(332,{jump:true});
    await go(333,{jump:true});
    await go(336);
    await waitUntil(()=>messages.some(m=>m.includes('Reached Freight Road.')),
      'journal recognized the physical Freight Road checkpoint');
    check(await score(USER,'owdsc_stormtrail')===4,'Freight Road advanced exactly one stage');
    check(messages.some(m=>m.includes('First Hunt Trail 4/8 · Upper Freight Bend')),
      'Upper Freight Bend only appeared as the next prompt');
    check(columns.size===17&&[320,323,329,330,331,332,333,336].every(z=>grounded.has(z))&&exact(),
      'crossed all seventeen route columns with foot contact on the consecutive native tuff steps');
    bot.off('physicsTick',physics);
    const upperFreight=await upperFreightWalk({bot,check,score,waitUntil,messages});
    bot.on('physicsTick',physics);
    direction=-1;
    await go(322);
    await go(321,{jump:true});
    await go(320);
    check(await score(USER,'owdsc_stormtrail')===5&&await score(USER,'owzp_xp')===0,
      'return did not advance from Freight Road or grant XP');
    check(!outside&&!corrections,'the server applied no correction during the full road traverse and retreat');
    return {gateToFreight:true,rampSpan:16,stageBefore:3,stageAfter:4,nextPrompt:'Upper Freight Bend',
      physicsTicks:ticking,columnsCrossed:columns.size,groundedColumns:[...grounded],
      outboundJumpCount:3,returnJumpCount:1,returnedToGate:true,grantXp:false,
      teleportsOrCorrections:corrections,upperFreight};
  } finally {
    bot.off('forcedMove',correction);
    bot.off('physicsTick',physics);
    bot.clearControlStates();
  }
}
