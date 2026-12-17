// Canonical L6 Anvil witnesses, not the local Blackglass lab. Each coordinate is
// standing feet on the authored path. Nine exterior drops precede one on the entrance side
// and one in the cross gallery; the independent gallery has one walk-jump riser.
const FEET=[
  [-1187,111,2083],
  [-1199,111,2083],
  [-1200,110,2083],
  [-1202,110,2083],
  [-1202,109,2082],
  [-1202,108,2081],
  [-1203,107,2081],
  [-1203,106,2080],
  [-1203,105,2079],
  [-1204,104,2079],
  [-1204,103,2078],
  [-1204,102,2077],
  [-1204,102,2076],
  [-1204,102,2075],
  [-1204,102,2071],
  [-1205,102,2071],
  [-1205,102,2070],
  [-1206,102,2070],
  [-1206,102,2069],
  [-1207,101,2069],
  [-1207,101,2068],
  [-1208,101,2068],
  [-1208,101,2053],
  [-1192,101,2053],
  [-1192,100,2054],
  [-1186,100,2054],
  [-1186,100,2055],
  [-1181,100,2055],
  [-1181,100,2056],
  [-1179,100,2056],
  [-1179,100,2057],
  [-1178,100,2057],
  [-1178,100,2059],
  [-1177,100,2059],
  [-1177,101,2062],
  [-1176,101,2062],
  [-1175,101,2062],
  [-1175,101,2064],
  [-1174,101,2064],
  [-1174,101,2067],
  [-1173,101,2067],
  [-1173,101,2069],
  [-1174,101,2069],
  [-1174,101,2070],
  [-1175,101,2070],
  [-1175,101,2071],
  [-1175,101,2072],
  [-1175,101,2075],
  [-1177,101,2075],
  [-1177,101,2076],
  [-1178,101,2076],
  [-1178,101,2077],
];
const WITNESSES={
  '-1187,111,2083':['ORIGINAL_WEST_APPROACH','polished_tuff'],
  '-1204,102,2076':['OLDER_WEST_ROAD_JOIN','blackstone'],
  '-1204,102,2075':['DISTINCT_WEST_MOUTH','smooth_basalt'],
  '-1208,101,2053':['ROOFED_ANCHOR_GALLERY','andesite'],
  '-1179,100,2056':['EAST_RETURN_GALLERY','tuff'],
  '-1175,101,2071':['DISTINCT_EAST_MOUTH','tuff'],
  '-1175,101,2072':['OLDER_EAST_ROAD_JOIN','blackstone'],
  '-1178,101,2077':['ORIGINAL_EAST_ROAD','blackstone'],
};
const USER='QAMoltres';
const arr=p=>[p.x,p.y,p.z];
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const center=([x,y,z])=>[x+.5,y,z+.5];
const badFloor=new Set(['magma_block','lava','water','fire','soul_fire','campfire','soul_campfire','powder_snow']);

const BEARING_STOPS={
  '-1208,101,2065':{name:'WEST_BEARING_CLAMP',before:'-1208,101,2053',floor:'smooth_basalt',
    feet:[-1208,101,2065],target:[-1208,105,2052]},
  '-1197,101,2053':{name:'EAST_BEARING_CLAMP',before:'-1192,101,2053',floor:'tuff',
    feet:[-1197,101,2053],target:[-1202,105,2053]},
};
const BEARING_FEET=FEET.flatMap(pt=>{
  const cue=Object.values(BEARING_STOPS).find(row=>row.before===pt.join(','));
  return cue?[cue.feet,pt]:[pt];
});

export async function blackglassHoistWalk({bot,command,score,check,waitUntil,withBearing=false}) {
  const feet=withBearing?BEARING_FEET:FEET;
  const bearingCues={};
  const p=()=>bot.entity.position;
  const cell=(x,y,z)=>bot.blockAt(p().offset(x-p().x,y-p().y,z-p().z));
  const near=(q,t=.36)=>Math.hypot(p().x-q[0],p().y-q[1],p().z-q[2])<=t;
  const criteria=async()=>({
    faction:await score(USER,'owz_realm'),level:await score(USER,'owzp_lv'),
    xp:await score(USER,'owzp_xp'),roomAuthority:await score('#armed','ocs_ctl'),
    expeditionStage:await score(USER,'owsuv_step'),
  });
  check(bot.username===USER&&bot.game.gameMode==='adventure','unprivileged Moltres Adventure client');
  const before=await criteria();
  check(before.faction===3&&before.level===1&&before.roomAuthority===0,
    'no grant of level, completion or room authority for the physical walk');
  let forced=0,settled=Date.now();
  const tp=()=>settled=Date.now();
  const corrected=()=>forced++;
  const witnesses={},segments=[];
  let sight;
  async function confirm([label,expectedFloor],raw) {
    const [x,y,z]=center(raw);
    let seen=false;
    const marker='QA_BLACKGLASS_'+label;
    const hear=line=>{if (String(line)===marker) seen=true;};
    bot.on('messagestr',hear);
    try {
      command(`execute if entity @a[name=${USER},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.5,nbt={OnGround:1b}] run tellraw ${USER} {"text":"${marker}"}`);
      await waitUntil(()=>seen,'server confirmed physically grounded '+label,6500);
      const floor=cell(raw[0],raw[1]-1,raw[2]);
      check(floor?.name===expectedFloor&&floor.boundingBox==='block'&&!badFloor.has(floor.name)&&cell(...raw)?.name==='air'&&
        cell(raw[0],raw[1]+1,raw[2])?.name==='air','exact dry floor and two-block clearance '+label);
      witnesses[label]={expectedFeet:raw,actualFeet:arr(p()),floor:floor.name,groundedOnServer:true};
    } finally {bot.off('messagestr',hear);}
  }
  async function view() {
    const roof=[-1208,106,2053],calcite=[-1208,100,2050],wells=[[-1210,2050],[-1210,2051]];
    check(cell(...roof)?.name==='basalt'&&wells.every(([x,z])=>
      [105,106,107,108,109,110,111,112].every(y=>cell(x,y,z)?.name==='air')),
      'native basalt roof, two genuine shaft columns and daylight above Anchor Gallery');
    const match=b=>b?.name==='calcite'&&arr(b.position).every((n,i)=>n===calcite[i]);
    check(match(cell(...calcite)),'native calcite strip at foot of gallery shaft');
    await bot.lookAt(p().offset(calcite[0]+.5-p().x,calcite[1]+.98-p().y,calcite[2]+.5-p().z),true);
    await waitUntil(()=>match(bot.blockAtCursor(10)),'player-eye first hit on calcite strip',1800);
    await bot.lookAt(p().offset(.0,5,2),true);
    check(!match(bot.blockAtCursor(10)),'looking away does not report the calcite cue');
    sight={basaltCeiling:roof,openShafts:wells,calciteStrip:calcite,firstHit:true,lookAwayRejected:true};
  }
  async function bearingEye({name,target,feet}) {
    const match=b=>b?.name==='copper_block'&&arr(b.position).every((n,i)=>n===target[i]);
    check(match(cell(...target)),'exact placed copper bearing clamp '+name);
    const [x,y,z]=target;
    let forwardCone;
    if(name==='WEST_BEARING_CLAMP') {
      // The corridor is due north. Keep the ordinary head level; query one ray
      // above the crosshair *inside* a normal walking view rather than turning the bot up.
      await bot.lookAt(p().offset(0,bot.entity.eyeHeight,-8),true);
      const eye=p().offset(0,bot.entity.eyeHeight,0);
      const ray=eye.offset(x+.5-eye.x,y+.04-eye.y,z+.5-eye.z).minus(eye).normalize();
      const pitch=Math.asin(ray.y)*180/Math.PI;
      const yawError=Math.abs(Math.atan2(ray.x,-ray.z))*180/Math.PI;
      const headPitch=Math.abs(bot.entity.pitch)*180/Math.PI;
      check(headPitch<.3&&pitch>0&&pitch<=12&&yawError<2&&match(bot.world.raycast(eye,ray,19)),
        'visible first hit within a level forward-facing walking view');
      check(!match(bot.world.raycast(eye,eye.offset(0,0,-1).minus(eye),19)),
        'copper is a reveal above the crosshair, not a road sign');
      forwardCone={ordinaryNorthFacing:true,headPitchDegrees:headPitch,rayAboveCenterDegrees:pitch,
        rayOffAxisDegrees:yawError,forwardConeFirstHitCopper:true,notOnLevelCrosshair:true};
    }
    await bot.lookAt(p().offset(x+.5-p().x,y+.04-p().y,z+.5-p().z),true);
    await waitUntil(()=>match(bot.blockAtCursor(19)),'first eye hit on bearing clamp '+name,2200);
    await bot.lookAt(p().offset(p().x-x-.5,bot.entity.eyeHeight+.25,p().z-z-.5),true);
    const eye=p().offset(0,bot.entity.eyeHeight,0);
    const {yaw,pitch}=bot.entity;
    const away=eye.offset(-Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),-Math.cos(yaw)*Math.cos(pitch)).minus(eye);
    check(!match(bot.world.raycast(eye,away,19)),'real rotated ray rejects '+name);
    bearingCues[name]={target,expectedFeet:feet,actualFeet:arr(p()),firstHitCopper:true,lookAwayRejected:true,...(forwardCone?{forwardCone}:{})};
  }
  async function go(i) {
    const a=center(feet[i]),b=center(feet[i+1]);
    check(bot.entity.onGround&&near(a,.39),'grounded start for Blackglass leg '+i);
    const {x:ax,z:az}=p();
    const dx=b[0]-ax,dz=b[2]-az,len=Math.hypot(dx,dz),ux=dx/len,uz=dz/len;
    const rise=b[1]-a[1];
    let progress=0,done=false,invalid=null,jumped=false,ticks=0;
    const physics=()=>{
      const pos=p(),x=pos.x-ax,z=pos.z-az;
      progress=x*ux+z*uz;
      ticks++;
      const cross=Math.abs(x*uz-z*ux);
      if(cross>.5||progress<-.3||progress>len+.55||pos.y<Math.min(a[1],b[1])-.08||
          pos.y>Math.max(a[1],b[1])+(rise>0?.34:.08)||bot.entity.isInWater)
        invalid??={position:arr(pos),progress,cross};
      if(ticks%3===0&&progress<len-.25) void bot.look(Math.atan2(pos.x-b[0],pos.z-b[2]),0,true);
      // Pulse the normal forward key on each short downward tread. Holding it
      // while falling would coast over the intended landing into the next turn.
      if(rise<0) {
        const v=bot.entity.velocity;
        bot.setControlState('forward',progress<len-.14&&v.x*ux+v.z*uz<.04);
      }
      if(rise>0&&!jumped&&progress>=.04&&bot.entity.onGround&&Math.abs(pos.y-a[1])<.05) {
        jumped=true;
        bot.setControlState('jump',true);
      } else bot.setControlState('jump',false);
      if((progress>=len-.20&&bot.entity.onGround&&Math.abs(pos.y-b[1])<.05)||invalid||forced) {
        done=true;
        bot.setControlState('forward',false);
      }
    };
    await bot.lookAt(p().offset(dx,bot.entity.eyeHeight,dz),true);
    bot.on('physicsTick',physics);
    try {
      bot.setControlState('forward',rise>=0);
      await waitUntil(()=>done||forced,'native Blackglass physical leg '+i,8500);
    } catch(error) {
      throw Error(error.message+' '+JSON.stringify({from:a,to:b,actual:arr(p()),progress,len,rise,jumped,ticks}),{cause:error});
    } finally {
      bot.off('physicsTick',physics);
      bot.clearControlStates();
    }
    await sleep(160);
    const data={from:feet[i],to:feet[i+1],actualFeet:arr(p()),physicsTicks:ticks,normalJump:jumped};
    check(near(b,.37)&&bot.entity.onGround&&!invalid&&!forced&&jumped===(rise>0),
      'native Blackglass leg '+i+' not settled '+JSON.stringify({...data,invalid,forced}));
    segments.push(data);
  }
  const start=center(FEET[0]);
  bot.on('forcedMove',tp);
  try {
    command(`tp ${USER} ${start.join(' ')}`);
    await waitUntil(()=>near(start,.2)&&bot.entity.onGround&&Date.now()-settled>=950,
      'one settled fixture placement on the original west approach',20000);
  } finally {bot.off('forcedMove',tp);}
  bot.on('forcedMove',corrected);
  try {
    for(let i=0;i<feet.length;i++) {
      if(i) await go(i-1);
      const here=feet[i];
      const witness=WITNESSES[here.join(',')];
      if(witness) await confirm(witness,here);
      if(witness?.[0]==='ROOFED_ANCHOR_GALLERY') await view();
      const cue=withBearing&&BEARING_STOPS[here.join(',')];
      if(cue) {
        await confirm([cue.name,cue.floor],here);
        await bearingEye(cue);
      }
    }
    const after=await criteria();
    check(!forced&&JSON.stringify(before)===JSON.stringify(after),'ordinary approach and separate return granted no progress or authority');
    check(segments.filter(s=>s.normalJump).length===1,'one legitimate jump at the east return stair');
    if(withBearing) {
      check(Object.keys(bearingCues).length===2&&segments.length===53&&
        segments.reduce((n,s)=>n+Math.hypot(s.to[0]-s.from[0],s.to[2]-s.from[2]),0)===115,
        'same canonical 115-block route, split only at the two real ground witnesses');
    }
    return {...(withBearing?{bearingCues,same115BlockRoute:true,originalWellsObserved:true}:{}),scope:'Blackglass Hoist L6 physical approach, Anchor Gallery, independent dry eastern egress; no boss or admission',
      setupPlacement:FEET[0],separateEastMouth:true,reachedOlderEastRoad:true,
      roomAuthorityStayedOff:true,noLevelXpOrExpeditionProgress:true,teleportsOrCorrectionsDuringWalk:forced,
      totalHorizontalSpan:segments.reduce((n,s)=>n+Math.hypot(s.to[0]-s.from[0],s.to[2]-s.from[2]),0),
      witnesses,sight,segments};
  } finally {
    bot.off('forcedMove',corrected);
    bot.clearControlStates();
  }
}
