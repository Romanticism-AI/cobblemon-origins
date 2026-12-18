// Exact preserved lower lee route, canonical L10 main path, and separate roofed return.
// These steering knots are sampled from real Anvil solids, not a server path or a route warp.
const FEET=[
  [-673,155,-2329], [-663,155,-2329], [-663,155,-2326], [-663,156,-2325],
  [-662,156,-2325], [-662,156,-2324], [-662,156,-2317], [-660,156,-2317],
  [-660,156,-2316], [-657,156,-2316], [-657,156,-2314], [-655,156,-2314],
  [-654,157,-2314], [-652,157,-2314], [-652,157,-2312], [-649,157,-2312],
  [-649,157,-2311], [-648,157,-2311], [-648,157,-2309], [-647,157,-2309],
  [-647,157,-2305], [-647,158,-2304], [-647,158,-2302], [-645,158,-2302],
  [-645,158,-2298], [-645,158,-2284], [-644,158,-2284], [-644,158,-2283],
  [-642,158,-2283], [-642,158,-2281], [-641,158,-2281], [-640,159,-2281],
  [-638,159,-2281], [-638,159,-2278], [-636,159,-2278], [-628,159,-2278],
  [-622,159,-2278], [-621,160,-2278], [-615,160,-2278], [-613,160,-2278],
  [-613,160,-2275], [-611,160,-2275], [-611,160,-2272], [-610,160,-2272],
  [-609,161,-2272], [-608,161,-2272], [-608,161,-2268], [-605,161,-2268],
  [-605,161,-2266], [-605,161,-2260], [-605,162,-2259], [-605,162,-2253],
  [-605,162,-2243], [-605,162,-2241], [-605,161,-2240], [-605,161,-2238],
  [-606,161,-2238], [-607,160,-2238], [-608,160,-2238], [-609,159,-2238],
  [-610,159,-2238], [-615,159,-2238], [-616,158,-2238], [-616,158,-2239],
  [-622,158,-2239], [-624,158,-2239], [-624,158,-2241], [-626,158,-2241],
  [-627,157,-2241], [-629,157,-2241], [-629,157,-2243], [-632,157,-2243],
  [-632,157,-2244], [-634,157,-2244], [-635,156,-2244], [-636,156,-2244],
  [-636,156,-2246], [-639,156,-2246], [-639,156,-2248], [-642,156,-2248],
  [-642,156,-2250], [-643,156,-2250], [-644,155,-2250], [-645,155,-2250],
  [-645,155,-2252], [-647,155,-2252], [-647,155,-2254], [-648,155,-2254],
  [-648,155,-2255], [-650,155,-2255], [-650,155,-2257], [-652,155,-2257],
  [-652,155,-2258], [-652,154,-2259], [-652,154,-2261], [-655,154,-2261],
  [-655,154,-2264], [-657,154,-2264], [-657,154,-2265], [-660,154,-2265],
  [-660,154,-2268], [-664,154,-2268], [-664,154,-2270], [-666,154,-2270],
  [-666,154,-2272], [-668,154,-2272], [-668,154,-2274], [-670,154,-2274],
  [-670,154,-2277], [-671,154,-2277], [-672,155,-2277], [-672,155,-2280],
  [-673,155,-2280], [-673,155,-2282], [-674,155,-2282], [-674,155,-2290],
  [-674,156,-2291], [-674,156,-2300], [-674,156,-2306], [-675,156,-2306],
  [-675,156,-2310], [-675,156,-2326], [-675,156,-2327], [-675,155,-2328],
  [-675,155,-2329], [-673,155,-2329]
];
const POINTS={
  '-673,155,-2329':['LOWER_LEE_LINTEL','andesite'],
  '-663,155,-2329':['LEE_COURT','andesite'],
  '-662,156,-2325':['OLDER_ENTRY_JOIN','polished_tuff'],
  '-662,156,-2324':['PRIMARY_MOUTH','andesite'],
  '-645,158,-2298':['GLACIER_REGISTER','polished_tuff'],
  '-628,159,-2278':['LENS_GALLERY','andesite'],
  '-605,162,-2253':['CROWN_PERCH','polished_andesite'],
  '-605,162,-2243':['SOUTH_TURN','polished_andesite'],
  '-675,156,-2310':['LEE_RETURN_SPINE','andesite'],
  '-675,156,-2326':['RETURN_MOUTH','andesite'],
  '-675,156,-2327':['OLDER_RETURN_JOIN','polished_tuff'],
};
const ROOFED_START=FEET.findIndex(row=>row.join(',')==='-605,162,-2243');
const ROOFED_END=FEET.findIndex(row=>row.join(',')==='-675,156,-2326');
const USER='QAArticuno';
const xyz=p=>[p.x,p.y,p.z];
const center=([x,y,z])=>[x+.5,y,z+.5];
const pause=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const hazard=new Set(['powder_snow','magma_block','lava','water','fire','soul_fire','campfire','soul_campfire']);

export async function whiteoutRoostWalk({bot,command,score,check,waitUntil,arriveOnFoot=false}) {
  const p=()=>bot.entity.position;
  const cell=(x,y,z)=>bot.blockAt(p().offset(x-p().x,y-p().y,z-p().z));
  const near=(q,t=.38)=>Math.hypot(p().x-q[0],p().y-q[1],p().z-q[2])<=t;
  const liveState=async()=>({
    faction:await score(USER,'owz_realm'),level:await score(USER,'owzp_lv'),xp:await score(USER,'owzp_xp'),
    roomAuthority:await score('#armed','ocs_ctl'),expeditionStage:await score(USER,'owsuv_step')
  });
  const packets=()=>forced++;
  let forced=0,lastSetup=Date.now();
  const setup=()=>lastSetup=Date.now();
  check(bot.username===USER&&bot.game.gameMode==='adventure','ordinary Articuno Adventure client');
  const before=await liveState();
  check(before.faction===1&&before.roomAuthority===0,'room authority stays OFF for terrain test');
  const cursor={},witnesses={},legs=[],roofColumns=new Set();
  const roofAt=()=>{const [x,y,z]=xyz(p()).map(Math.floor);
    for(let h=3;h<=12;h++) {
      const roof=cell(x,y+h,z);
      if(roof?.boundingBox==='block'&&!hazard.has(roof.name)) return true;
    }
    return false;
  };
  async function confirm(label,expected,[x,y,z]) {
    const marker='QA_WHITEOUT_'+label;
    const [u,v,w]=center([x,y,z]);
    let heard=false;
    const on=text=>{if(String(text)===marker)heard=true;};
    bot.on('messagestr',on);
    try {
      command(`execute if entity @a[name=${USER},gamemode=adventure,x=${u},y=${v},z=${w},distance=..0.55,nbt={OnGround:1b}] run tellraw ${USER} {"text":"${marker}"}`);
      await waitUntil(()=>heard,'server grounded '+label,6500);
      const floor=cell(x,y-1,z)?.name;
      check(floor===expected&&cell(x,y,z)?.name==='air'&&cell(x,y+1,z)?.name==='air','actual dry floor and air '+label);
      const result={feet:[x,y,z],actualFeet:xyz(p()),groundedOnServer:true,floor,roof:roofAt()};
      if(witnesses[label]) witnesses[label+'_ON_RETURN']=result; else witnesses[label]=result;
    } finally {bot.off('messagestr',on);}
  }
  async function firstHit(label,target,material) {
    const match=b=>b?.name===material&&xyz(b.position).every((n,i)=>n===target[i]);
    const [x,y,z]=target;
    check(match(cell(...target)),'actual Whiteout cue '+label);
    await bot.lookAt(p().offset(x+.5-p().x,y+.05-p().y,z+.5-p().z),true);
    await waitUntil(()=>match(bot.blockAtCursor(15)),'unobstructed player-eye '+label,2100);
    await bot.lookAt(p().offset(0,1.62,2),true);
    check(!match(bot.blockAtCursor(15)),'looking away rejects '+label);
    cursor[label]={target,material,firstHit:true,lookAwayRejected:true};
  }
  async function walk(i) {
    const a=center(FEET[i]),b=center(FEET[i+1]),rise=b[1]-a[1];
    check(near(a,.43)&&bot.entity.onGround,'leg starts on actual floor '+i);
    const {x:ax,z:az}=p(), dx=b[0]-ax,dz=b[2]-az,len=Math.hypot(dx,dz),ux=dx/len,uz=dz/len;
    let s=0,ticks=0,done=false,jump=false,bad;
    const isRoofed=i>=ROOFED_START&&i<ROOFED_END;
    const tick=()=>{
      const q=p(), x=q.x-ax,z=q.z-az;
      const cross=Math.abs(x*uz-z*ux),vy=bot.entity.velocity,along=vy.x*ux+vy.z*uz;
      s=x*ux+z*uz;
      ++ticks;
      if (isRoofed&&bot.entity.onGround) {
        if(!roofAt()) bad??={reason:'unexpected weather opening',pos:xyz(q)};
        else roofColumns.add(Math.floor(q.x)+','+Math.floor(q.z));
      }
      if(cross>.52||s<-.3||s>len+.66||q.y<Math.min(a[1],b[1])-.08||
        q.y>Math.max(a[1],b[1])+(rise>0?.38:.08)||bot.entity.isInWater)
        bad??={reason:'left reviewed dry path',pos:xyz(q),s,cross};
      if(ticks%3===0&&s<len-.24) void bot.look(Math.atan2(q.x-b[0],q.z-b[2]),0,true);
      if(rise<0) bot.setControlState('forward',s<len-.14&&along<.04);
      if(rise>0&&len<1.5) {
        // Physically jump in a tight tread using normal forward-key pulses;
        // unlike a long stride, accelerate only until momentum reaches the landing.
        bot.setControlState('forward',s<len-.12&&(!jump||s+6*Math.max(0,along)<len+.07));
      }
      if(rise>0&&!jump&&bot.entity.onGround&&Math.abs(q.y-a[1])<.05) {
        jump=true;
        bot.setControlState('jump',true);
      } else bot.setControlState('jump',false);
      if((s>=len-.22&&bot.entity.onGround&&Math.abs(q.y-b[1])<.05)||bad||forced) {
        done=true;
        bot.setControlState('forward',false);
      }
    };
    await bot.lookAt(p().offset(dx,bot.entity.eyeHeight,dz),true);
    bot.on('physicsTick',tick);
    try {
      bot.setControlState('forward',rise>=0);
      await waitUntil(()=>done||forced,'Whiteout native leg '+i,12000);
    } catch(error) {
      throw Error(error.message+' '+JSON.stringify({a,b,actual:xyz(p()),len,s,jump,ticks,bad}),{cause:error});
    } finally {
      bot.off('physicsTick',tick);
      bot.clearControlStates();
    }
    await pause(145);
    const data={from:FEET[i],to:FEET[i+1],actual:xyz(p()),ticks,jump,roofedReturn:isRoofed};
    check(near(b,.41)&&bot.entity.onGround&&!bad&&!forced&&jump===(rise>0),
      'Whiteout leg '+i+' invalid '+JSON.stringify({...data,bad,forced}));
    legs.push(data);
  }
  const start=center(FEET[0]);
  if(arriveOnFoot) {
    check(near(start,.34)&&bot.entity.onGround,'arrived at lower lintel by same on-foot approach');
  } else {
    bot.on('forcedMove',setup);
    try {
      command(`tp ${USER} ${start.join(' ')}`);
      await waitUntil(()=>near(start,.20)&&bot.entity.onGround&&Date.now()-lastSetup>=950,
        'one fixture placement on the existing lower lee lintel',20000);
    } finally {bot.off('forcedMove',setup);}
  }
  bot.on('forcedMove',packets);
  try {
    for(let i=0;i<FEET.length;i++) {
      if(i) await walk(i-1);
      const pt=FEET[i];
      const id=POINTS[pt.join(',')];
      if(id) await confirm(...id,pt);
      if(i===0)await firstHit('lowerLeeLintel',[-673,163,-2329],'deepslate_bricks');
      if(id?.[0]==='CROWN_PERCH')await firstHit('crownPerchRoof',[-605,171,-2253],'polished_tuff');
      if(id?.[0]==='RETURN_MOUTH')await firstHit('returnMouthRoof',[-675,160,-2326],'tuff');
    }
    const after=await liveState();
    check(!forced&&JSON.stringify(before)===JSON.stringify(after)&&roofColumns.size>100,
      'full circuit, shelter and no fabricated change to room, progression or XP');
    return {scope:'canonical L10 Whiteout Roost lower southern approach, Crown Perch and sheltered separate return; no admission, guardian or weather mechanics',
      startAndFinalLowerLintel:FEET[0],walkedAllThreeRooms:true,usedSeparateReturnMouth:true,
      roomAuthorityStayedOff:true,noLevelXpOrExpeditionProgress:true,midWalkCorrections:forced,
      totalHorizontalSpan:legs.reduce((n,l)=>n+Math.hypot(l.to[0]-l.from[0],l.to[2]-l.from[2]),0),
      roofedReturnGroundColumns:roofColumns.size,witnesses,cursor,legs};
  } finally {
    bot.off('forcedMove',packets);
    bot.clearControlStates();
  }
}
