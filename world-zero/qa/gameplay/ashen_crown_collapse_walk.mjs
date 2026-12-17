// Original old summit, first canonical chamber and independent rim exit.
// Geometry-steering knots do not grant access or an objective.
const FEET=[
  [90,158,2150], [93,158,2150], [94,159,2150], [95,159,2150],
  [96,160,2150], [97,161,2150], [98,162,2150], [100,162,2150],
  [104,162,2150], [105,161,2150], [106,161,2150], [106,161,2144],
  [107,161,2144], [115,161,2144], [115,161,2143], [116,161,2143],
  [116,161,2141], [117,161,2141], [117,161,2139], [118,161,2139],
  [118,161,2137], [119,161,2137], [119,161,2135], [120,161,2135],
  [120,161,2134], [121,162,2134], [121,162,2133], [122,162,2133],
  [122,162,2132], [123,162,2132], [123,162,2131], [126,162,2131],
  [126,162,2130], [128,162,2130], [128,162,2129], [131,162,2129],
  [131,162,2128], [132,162,2128], [132,162,2142], [131,162,2142],
  [131,162,2145], [131,163,2146], [131,163,2148], [130,163,2148],
  [130,163,2156], [131,163,2156], [131,163,2160], [131,164,2161],
  [131,164,2166], [132,164,2166], [132,164,2171], [130,164,2171],
  [130,164,2170], [126,164,2170], [126,164,2169], [122,164,2169],
  [122,164,2168], [119,164,2168], [119,164,2167], [117,164,2167],
  [117,164,2166], [115,164,2166], [115,165,2165], [114,165,2165],
  [114,165,2164], [112,165,2164], [112,165,2163], [110,165,2163],
  [110,165,2162], [108,165,2162], [108,165,2161], [106,165,2161],
  [106,165,2160], [105,165,2160], [104,165,2160], [104,165,2158],
  [104,164,2157], [104,164,2155], [104,163,2154], [104,163,2153],
  [104,162,2152], [104,162,2150], [100,162,2150], [98,162,2150],
  [97,161,2150], [96,160,2150], [95,159,2150], [94,159,2150],
  [93,158,2150], [90,158,2150]
];
const WITNESSES={
  "90,158,2150": [
    "ORIGINAL_WAYPOINT",
    "andesite"
  ],
  "100,162,2150": [
    "CREST_SPALL",
    "basalt"
  ],
  "106,161,2144": [
    "OLDER_FRONT_ROAD",
    "basalt"
  ],
  "107,161,2144": [
    "FRONT_MOUTH",
    "tuff"
  ],
  "132,162,2128": [
    "CROWN_SURVEY",
    "polished_andesite"
  ],
  "132,164,2171": [
    "PROTECTED_RIM_JUNCTION",
    "tuff"
  ],
  "105,165,2160": [
    "RIM_RETURN_MOUTH",
    "tuff"
  ],
  "104,165,2160": [
    "OLDER_RIM_ROAD",
    "obsidian"
  ]
};
const USER='QAMoltres';
const xyz=p=>[p.x,p.y,p.z];
const center=([x,y,z])=>[x+.5,y,z+.5];
const sleep=ms=>new Promise(ok=>setTimeout(ok,ms));

export async function ashenCrownCollapseWalk({bot,command,score,check,waitUntil}) {
  const p=()=>bot.entity.position;
  const cell=(x,y,z)=>bot.blockAt(p().offset(x-p().x,y-p().y,z-p().z));
  const near=(q,t=.42)=>Math.hypot(p().x-q[0],p().y-q[1],p().z-q[2])<t;
  const read=async()=>({
    realm:await score(USER,'owz_realm'),level:await score(USER,'owzp_lv'),xp:await score(USER,'owzp_xp'),
    survey:await score('#survey','owsuv_gate'),rooms:await score('#armed','ocs_ctl'),
  });
  check(bot.username===USER&&bot.game.gameMode==='adventure','unprivileged Moltres Adventure player');
  const before=await read();
  check(before.realm===3&&before.level===1&&before.xp===0&&before.survey===0&&before.rooms===0,
    'geometric walk never opens an encounter or grants levels');
  let forced=0,lastSetup=Date.now();
  const corrected=()=>++forced;
  const setup=()=>lastSetup=Date.now();
  const stands={},cues={},legs=[];
  async function stand(label,material,[x,y,z]) {
    const [a,b,c]=center([x,y,z]);
    const marker='QA_ASHEN_'+label;
    let confirmed=false;
    const listen=l=>{if(String(l)===marker)confirmed=true;};
    bot.on('messagestr',listen);
    try {
      command(`execute if entity @a[name=${USER},gamemode=adventure,x=${a},y=${b},z=${c},distance=..0.52,nbt={OnGround:1b}] run tellraw ${USER} {"text":"${marker}"}`);
      await waitUntil(()=>confirmed,'server observed grounded '+label,6000);
      check(cell(x,y-1,z)?.name===material&&cell(x,y,z)?.name==='air'&&cell(x,y+1,z)?.name==='air',
        'old floor and two-block clearance '+label);
      stands[label]={feet:[x,y,z],actualFeet:xyz(p()),originalFloor:material,serverGrounded:true};
    } finally {bot.off('messagestr',listen);}
  }
  async function eye(label,target,normal=false) {
    const [x,y,z]=target;
    const match=b=>b?.name==='obsidian'&&xyz(b.position).every((n,i)=>n===target[i]);
    check(match(cell(...target)),'real volcanic skin '+label);
    if(normal) await bot.lookAt(p().offset(7,bot.entity.eyeHeight,0),true);
    else await bot.lookAt(p().offset(x+.5-p().x,y+.5-p().y,z+.5-p().z),true);
    const start=p().offset(0,bot.entity.eyeHeight,0);
    const ray=start.offset(x+.5-start.x,y+.5-start.y,z+.5-start.z).minus(start).normalize();
    const angle=()=>start.offset(-Math.sin(bot.entity.yaw)*Math.cos(bot.entity.pitch),
      Math.sin(bot.entity.pitch),-Math.cos(bot.entity.yaw)*Math.cos(bot.entity.pitch)).minus(start);
    const distance=Math.acos(Math.max(-1,Math.min(1,angle().dot(ray))))*180/Math.PI;
    const pitch=bot.entity.pitch*180/Math.PI;
    check(match(bot.world.raycast(start,ray,22)),'first hit on actual collapse '+label);
    if(normal) check(Math.abs(pitch)<.3&&distance<24,'relief reads within an ordinary level summit view');
    await bot.lookAt(p().offset(p().x-x-.5,bot.entity.eyeHeight+.25,p().z-z-.5),true);
    check(!match(bot.world.raycast(start,angle(),22)),'rotated look-away ray rejects '+label);
    cues[label]={target,headPitchDegrees:pitch,degreesOffViewCenter:distance,firstHit:true,lookAwayRejected:true};
  }
  async function walk(i) {
    const a=center(FEET[i]),b=center(FEET[i+1]),rise=b[1]-a[1];
    check(near(a)&&bot.entity.onGround&&Math.abs(rise)<=1,'old grade start '+i);
    const {x:ax,z:az}=p(),dx=b[0]-ax,dz=b[2]-az,len=Math.hypot(dx,dz),ux=dx/len,uz=dz/len;
    let s=0,ticks=0,jump=false,done=false,bad;
    const tick=()=>{
      const q=p(), x=q.x-ax,z=q.z-az;
      const cross=Math.abs(x*uz-z*ux),v=bot.entity.velocity, along=v.x*ux+v.z*uz;
      s=x*ux+z*uz;
      ++ticks;
      if(cross>.54||s<-.3||s>len+.67||q.y<Math.min(a[1],b[1])-.08||
        q.y>Math.max(a[1],b[1])+(rise>0?.38:.08)||bot.entity.isInWater)
        bad??={position:xyz(q),s,cross};
      if(ticks%3===0&&s<len-.24) void bot.look(Math.atan2(q.x-b[0],q.z-b[2]),0,true);
      if(rise<0) bot.setControlState('forward',s<len-.14&&along<.04);
      if(rise>0&&len<1.5)
        bot.setControlState('forward',s<len-.12&&(!jump||s+6*Math.max(0,along)<len+.07));
      if(rise>0&&!jump&&bot.entity.onGround&&Math.abs(q.y-a[1])<.05) {
        jump=true;
        bot.setControlState('jump',true);
      } else bot.setControlState('jump',false);
      if((s>=len-.22&&bot.entity.onGround&&Math.abs(q.y-b[1])<.05)||bad||forced) {
        done=true;bot.setControlState('forward',false);
      }
    };
    await bot.lookAt(p().offset(dx,bot.entity.eyeHeight,dz),true);
    bot.on('physicsTick',tick);
    try {
      bot.setControlState('forward',rise>=0);
      await waitUntil(()=>done||forced,'old Ashen Crown leg '+i,10500);
    } catch(error) {
      throw Error(error.message+' '+JSON.stringify({a,b,actual:xyz(p()),len,s,jump,ticks,bad}),{cause:error});
    } finally {
      bot.off('physicsTick',tick);
      bot.clearControlStates();
    }
    await sleep(150);
    const leg={from:FEET[i],to:FEET[i+1],feet:xyz(p()),ticks,jump};
    check(near(b)&&bot.entity.onGround&&!bad&&!forced&&jump===(rise>0),
      'walk must settle on the existing dry grade '+JSON.stringify({...leg,forced,bad}));
    legs.push(leg);
  }
  const start=center(FEET[0]);
  bot.on('forcedMove',setup);
  try {
    command(`tp ${USER} ${start.join(' ')}`);
    await waitUntil(()=>near(start,.19)&&bot.entity.onGround&&Date.now()-lastSetup>=950,
      'one setup at the authentic old summit waypoint',20000);
  } finally {bot.off('forcedMove',setup);}
  bot.on('forcedMove',corrected);
  try {
    for(let i=0;i<FEET.length;i++) {
      if(i)await walk(i-1);
      const at=FEET[i];
      const witness=WITNESSES[at.join(',')];
      if(witness)await stand(i===FEET.length-1?'ORIGINAL_WAYPOINT_AGAIN':witness[0],witness[1],at);
      if(witness?.[0]==='CREST_SPALL') await eye('crestSpall',[108,161,2148],true);
      if(witness?.[0]==='OLDER_FRONT_ROAD') await eye('entryHinge',[109,164,2146]);
      if(witness?.[0]==='CROWN_SURVEY')
        check(cell(132,168,2128)?.name==='tuff','original chamber ceiling still roofs the first chamber');
    }
    check(!forced&&JSON.stringify(await read())===JSON.stringify(before),
      'no forced movement, survey or dungeon authority changed during this route');
    return {walkedOriginalFrontThroughCrownSurvey:true,returnedThroughIndependentRim:true,
      returnedToInitialRoad:true,midWalkCorrections:forced,gatesAndProgressUnchanged:true,
      horizontalBlocks:legs.reduce((n,l)=>n+Math.hypot(l.to[0]-l.from[0],l.to[2]-l.from[2]),0),
      normalOneBlockJumps:legs.filter(l=>l.jump).length,stands,cues,legs};
  } finally {
    bot.off('forcedMove',corrected);
    bot.clearControlStates();
  }
}
