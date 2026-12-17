// No fishing, player grants or native creature actions in this water-only QA.
const O='origins_meltwater_fixture:';
const USER='QAArticuno';
const CHUNK='-1288 -440'; // all approved witnesses share this one chunk
const POINTS=[[-1288.5,105,-448.5],[-1288.5,105,-440.5],
  [-1288.5,105,-439.5],[-1286.5,105,-439.5]];
const water=[[-1288,104,-442],[-1287,104,-442],[-1288,104,-441],[-1287,104,-441],[-1286,104,-441]];
const near=(p,[x,y,z],d=.5)=>Math.hypot(p.x-x,p.y-y,p.z-z)<d;
const sleep=ms=>new Promise(ok=>setTimeout(ok,ms));

export async function prepareFrostpineWetFixture({command,score,check,waitUntil,logIndex,consoleLine}) {
  async function observe(cmd,expects,label) {
    const from=logIndex();
    command(cmd);
    return consoleLine(from,expects,label,15000);
  }
  const call=(name,n)=>observe('function '+O+name,
    line=>line.includes(`Function ${O}${name} returned ${n}`),`native ${name} result ${n}`);
  const query=()=>observe('forceload query '+CHUNK,line=>line.includes('not marked for force loading'),
    'no retained fixture loading ticket');
  const clock=async()=>Number((await observe('time query gametime',line=>/The time is \d+/.test(line),
    'native world game time')).match(/The time is (\d+)/)[1]);
  const gate=()=>score('#armed','owmw_wet_gate');
  check(await gate()===0,'fixture is OFF after loading');
  await query();
  command('forceload add '+CHUNK);
  let final;
  try {
    for(let i=0;i<12;i++) {
      const from=logIndex();
      command('function '+O+'guard/fresh');
      const result=await consoleLine(from,line=>line.includes(`Function ${O}guard/fresh returned `),'exact substrate/load witness');
      if(result.endsWith(' returned 1')) break;
      if(i===11) throw Error('Reviewed dry Frostpine witnesses never became available');
      await sleep(250);
    }
    await call('operator/place',0);
    await call('guard/fresh',1);
    await call('operator/arm',1);
    check(await gate()===1,'no-player explicit operator arm');
    await call('operator/place',1);
    check(await gate()===0,'one-time fixture opt-in consumed');
    await call('verify/wet',1);
    const start=await clock();
    await waitUntil(async()=>await clock()>=start+70,'source water rests over real game ticks',16000);
    await call('verify/wet',1);
    await observe('reload',line=>/Loaded \d+ recipes/.test(line),'native datapack reload');
    check(await gate()===0,'fixture stays OFF on reload');
    await call('verify/wet',1);
    await call('operator/place',0);
    await call('verify/wet',1);
    final={exactSourceCells:water,baselineDryVerified:true,offPlacementDenied:true,noPlayerOptIn:true,
      nativeRestTicksAtLeast:70,exactRimFloorAndHeadroomPreserved:true,persistedAcrossReload:true,
      reapplyDenied:true,temporaryChunkTicketReleased:true};
  } finally {
    command('forceload remove '+CHUNK);
    await query();
  }
  return final;
}

export async function frostpineWetDryApproach({bot,command,check,waitUntil,logIndex,consoleLine}) {
  check(bot.username===USER&&bot.game.gameMode==='adventure','actual private unprivileged Articuno actor');
  command(`tp ${USER} ${POINTS[0].join(' ')}`);
  await waitUntil(()=>near(bot.entity.position,POINTS[0],.4)&&bot.entity.onGround,'placed only once on existing Hollow path');
  // Start recording only after the disclosed setup teleport and its
  // delayed chunk/position correction have settled on the real floor.
  await waitUntil(()=>['tuff','andesite'].includes(bot.blockAt(bot.entity.position.offset(0,-1,0))?.name),
    'client confirms the dry launch chunk');
  let stableSince=Date.now();
  await waitUntil(()=>{
    if(!near(bot.entity.position,POINTS[0],.35)||!bot.entity.onGround) stableSince=Date.now();
    return Date.now()-stableSince>600;
  },'setup position stable before dry walking');
  let forced=0, offRoute=false, ticks=0;
  const forcedMove=()=>forced++;
  const phases=[];
  bot.on('forcedMove',forcedMove);
  async function serverAt(p,idx) {
    const [x,y,z]=p;
    const from=logIndex();
    command(`execute if entity @a[name=${USER},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.65] run say MWP_DRY_BANK_${idx}`);
    await consoleLine(from,line=>line.endsWith('MWP_DRY_BANK_'+idx),'native arrival at dry approach turn '+idx);
  }
  try {
    // Eleven dry movement columns from the established west shoulder to both
    // approved banks. The earlier 39/42-step source path stays offline only.
    for(let i=1;i<POINTS.length;i++) {
      const from=POINTS[i-1],to=POINTS[i];
      const k=from[0]===to[0]?'z':'x',across=k==='z'?'x':'z',j=k==='z'?2:0,a=across==='x'?0:2;
      const sign=Math.sign(to[j]-from[j]);
      const min=Math.min(to[j],from[j]), max=Math.max(to[j],from[j]);
      const tick=()=>{
        const p=bot.entity.position;
        ticks++;
        if(Math.abs(p.y-105)>.15||Math.abs(p[across]-from[a])>.53||p[k]<min-.5||p[k]>max+.5) offRoute=true;
      };
      await bot.lookAt(bot.entity.position.offset(to[0]-bot.entity.position.x,1.62,to[2]-bot.entity.position.z),true);
      bot.on('physicsTick',tick);
      try {
        bot.setControlState('forward',true);
        await waitUntil(()=>forced||offRoute||((bot.entity.position[k]-to[j])*sign>=-.12&&bot.entity.onGround),
          'walked bank segment '+i,14000);
        bot.setControlState('forward',false);
        await sleep(200); // natural braking, no later teleport or correction
      } finally {
        bot.off('physicsTick',tick);
        bot.setControlState('forward',false);
      }
      check(!offRoute&&!forced&&bot.entity.onGround,'dry grounded movement with no forced corrections');
      await serverAt(to,i);
      phases.push({target:to,steps:Math.abs(to[j]-from[j])});
    }
    const from=logIndex();
    command('function '+O+'verify/wet');
    await consoleLine(from,line=>line.includes(`Function ${O}verify/wet returned 1`),
      'native water and dry boundaries intact with an ordinary player at the bank');
    return {phases,physicsTicks:ticks,forcedMoves:forced,noWaterEntry:true,
      originalFootingPlacedOnce:true,waterVerifiedWithClientPresent:true};
  } finally {bot.off('forcedMove',forcedMove);}
}
