// One pre-walk placement at the real Hangingwater waypoint. Every subsequent
// stance is reached by movement packets, without jumping or changing gates.
const WAY=[
  [-1456,131,-1926],[-1456,131,-1923],[-1454,131,-1923],[-1454,131,-1922],
  [-1453,130,-1922],[-1453,129,-1921],[-1452,128,-1921],[-1452,127,-1920],
  [-1451,126,-1920],[-1451,125,-1919],[-1451,124,-1918],[-1451,124,-1916],
  [-1451,123,-1915],[-1450,123,-1915],[-1450,123,-1914],[-1450,123,-1902],
  [-1448,123,-1902],[-1450,123,-1902],[-1450,123,-1914],[-1450,123,-1915],
  [-1450,123,-1916],[-1448,123,-1916],[-1448,123,-1917],[-1447,122,-1917],
  [-1447,122,-1918],[-1446,122,-1918],[-1446,122,-1919],[-1445,122,-1919],
];
const WITNESSES={
  0:['HANGINGWATER_WAYPOINT','andesite'],9:['ORDINARY_DESCENT','andesite'],
  13:['OLD_FRONT','calcite'],14:['NEW_FRONT','andesite'],15:['PRISM_LANDING','andesite'],
  16:['GROUNDING_SHELF','andesite'],18:['RETRACE_FRONT','andesite'],19:['RETRACE_OLD_FRONT','calcite'],
  26:['OLD_RETURN','andesite'],27:['RETURN_SOCKET','cyan_terracotta'],
};
const USER='QAArticuno';
const center=([x,y,z])=>[x+.5,y,z+.5];
const xyz=p=>[p.x,p.y,p.z];
const sleep=ms=>new Promise(ok=>setTimeout(ok,ms));

export async function iceglassShoulderWalk({bot,command,score,check,waitUntil}) {
  const p=()=>bot.entity.position;
  const close=(q,d=.42)=>Math.hypot(p().x-q[0],p().y-q[1],p().z-q[2])<d;
  const cell=(x,y,z)=>bot.blockAt(p().offset(x-p().x,y-p().y,z-p().z));
  const guarded=async()=>({
    realm:await score(USER,'owz_realm'),level:await score(USER,'owzp_lv'),xp:await score(USER,'owzp_xp'),
    optics:await score('#private','owio_gate'),stage:await score(USER,'owio_stage'),
    expedition:await score('#survey','owsuv_gate'),room:await score('#armed','ocs_ctl'),
  });
  check(bot.username===USER&&bot.game.gameMode==='adventure','real unprivileged Articuno bot');
  const before=await guarded();
  check(before.realm===1&&before.level===1&&before.optics===0&&before.expedition===0&&before.room===0,
    'normal character; no authority, admission or milestone granted');
  const receipts={},cues={},legs=[];
  let forced=0,last=Date.now();
  const setup=()=>last=Date.now();
  const corrected=()=>++forced;
  async function stand(i) {
    const [label,expected]=WITNESSES[i];
    const [x,y,z]=center(WAY[i]);
    const [a,b,c]=WAY[i];
    let seen=false;
    const marker='QA_CALVING_'+label;
    const hear=l=>{if(String(l)===marker)seen=true;};
    bot.on('messagestr',hear);
    try {
      command(`execute if entity @a[name=${USER},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.50,nbt={OnGround:1b}] run tellraw ${USER} {"text":"${marker}"}`);
      await waitUntil(()=>seen,'server grounded '+label,5000);
      check(cell(a,b-1,c)?.name===expected&&cell(a,b,c)?.name==='air'&&cell(a,b+1,c)?.name==='air',
        'preserved dry support and air '+label);
      receipts[label]={feet:WAY[i],actualFeet:xyz(p()),floor:expected,serverGrounded:true};
    } finally {bot.off('messagestr',hear);}
  }
  async function eye(label,target,material,forward=false) {
    const matches=b=>b?.name===material&&xyz(b.position).every((a,i)=>a===target[i]);
    check(matches(cell(...target)),'exact native '+label+' material');
    const [x,y,z]=target;
    if(forward) await bot.lookAt(p().offset(5,bot.entity.eyeHeight,5),true);
    else await bot.lookAt(p().offset(x+.5-p().x,y+.5-p().y,z+.5-p().z),true);
    const start=p().offset(0,bot.entity.eyeHeight,0);
    const to=start.offset(x+.5-start.x,y+.5-start.y,z+.5-start.z).minus(start).normalize();
    const cast=(yaw,pitch)=>start.offset(-Math.sin(yaw)*Math.cos(pitch),
      Math.sin(pitch),-Math.cos(yaw)*Math.cos(pitch)).minus(start);
    const view=cast(bot.entity.yaw,bot.entity.pitch);
    const included=Math.acos(Math.max(-1,Math.min(1,view.dot(to))))*180/Math.PI;
    const headPitch=bot.entity.pitch*180/Math.PI;
    check(matches(bot.world.raycast(start,to,20)), 'first clear standing-eye hit '+label);
    if(forward) check(Math.abs(headPitch)<.3&&included<16,'apron appears in the ordinary near-center descent cone');
    await bot.lookAt(p().offset(p().x-x-.5,bot.entity.eyeHeight+.20,p().z-z-.5),true);
    check(!matches(bot.world.raycast(start,cast(bot.entity.yaw,bot.entity.pitch),20)),
      'look-away negative uses a real rotated voxel ray');
    cues[label]={target,material,headPitchDegrees:headPitch,degreesFromViewCenter:included,
      firstHit:true,lookAwayRejected:true};
  }
  async function walk(i) {
    const a=center(WAY[i]),b=center(WAY[i+1]),drop=a[1]-b[1];
    check(close(a)&&bot.entity.onGround&&[0,1].includes(drop),'start on actual dry downhill/level route '+i);
    const {x:ax,z:az}=p(),dx=b[0]-ax,dz=b[2]-az,len=Math.hypot(dx,dz),ux=dx/len,uz=dz/len;
    let s=0,ticks=0,arrived=false,bad;
    const tick=()=>{
      const v=p(),x=v.x-ax,z=v.z-az;
      s=x*ux+z*uz;
      ticks++;
      if(Math.abs(x*uz-z*ux)>.52||s<-.35||s>len+.63||v.y<a[1]-drop-.08||v.y>a[1]+.08||bot.entity.isInWater)
        bad??={position:xyz(v),s};
      if(ticks%3===0&&s<len-.24) void bot.look(Math.atan2(v.x-b[0],v.z-b[2]),0,true);
      if(drop) {
        const d=bot.entity.velocity;
        bot.setControlState('forward',s<len-.14&&d.x*ux+d.z*uz<.04);
      }
      if((s>=len-.22&&bot.entity.onGround&&Math.abs(v.y-b[1])<.05)||bad||forced) {
        arrived=true;
        bot.setControlState('forward',false);
      }
    };
    await bot.lookAt(p().offset(dx,bot.entity.eyeHeight,dz),true);
    bot.on('physicsTick',tick);
    try {
      bot.setControlState('forward',!drop);
      await waitUntil(()=>arrived||forced,'physical Iceglass path leg '+i,8000);
    } catch(error) {
      throw Error(error.message+' '+JSON.stringify({from:a,to:b,pos:xyz(p()),s,ticks}),{cause:error});
    } finally {
      bot.off('physicsTick',tick);
      bot.clearControlStates();
    }
    await sleep(150);
    const leg={from:WAY[i],to:WAY[i+1],actualFeet:xyz(p()),ticks,drop};
    check(close(b)&&bot.entity.onGround&&!bad&&!forced,
      'native Iceglass leg not settled '+JSON.stringify({...leg,bad,forced}));
    legs.push(leg);
  }
  const start=center(WAY[0]);
  bot.on('forcedMove',setup);
  try {
    command(`tp ${USER} ${start.join(' ')}`);
    await waitUntil(()=>close(start,.20)&&bot.entity.onGround&&Date.now()-last>=950,
      'one placement on the old real Hangingwater waypoint',20000);
  } finally {bot.off('forcedMove',setup);}
  bot.on('forcedMove',corrected);
  try {
    for(let i=0;i<WAY.length;i++) {
      if(i) await walk(i-1);
      if(WITNESSES[i]) await stand(i);
      if(i===9) await eye('calvingFace',[-1447,125,-1915],'blue_ice',true);
      if(i===16) await eye('originalGroundingFacet',[-1447,124,-1902],'cyan_terracotta');
    }
    check(!forced&&JSON.stringify(await guarded())===JSON.stringify(before),'ordinary walk did not change score or authority');
    check(legs.reduce((n,l)=>n+l.drop,0)===9,'only the original nine normal gravity drops');
    return {walkedFromOriginalWaypoint:true,visitedPrismAndOriginalOptics:true,reachedOldReturnAndSocket:true,
      scope:'original first entrance, Prism Landing optical anchor, retraced front and separate eastern exterior seam',
      noJumpOrParkour:true,midWalkCorrections:forced,unchangedProgressionAndAuthority:true,receipts,cues,legs,
      horizontalBlocks:legs.reduce((n,l)=>n+Math.hypot(l.from[0]-l.to[0],l.from[2]-l.to[2]),0)};
  } finally {
    bot.off('forcedMove',corrected);
    bot.clearControlStates();
  }
}
