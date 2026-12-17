// Optional exact region-only native client. This scouts blocks, not Pokémon.
const START=[2323.5,156,-632.5], SCOUT=[2332.5,156,-632.5];
const USER='QAZapdos';
const SHAPE=[
  ['parentBasalt',[2327,163,-638],'basalt'],
  ['parentSecondFin',[2328,162,-639],'basalt'],
  ['parentThirdFin',[2330,161,-640],'basalt'],
  ['scoutingFooting',[2332,155,-633],'andesite'],
];
const RAYS=[
  ['spallButtress',[2327,160,-637],'basalt'],
  ['exposedJoint',[2330,159,-637],'calcite'],
  ['leeMoss',[2330,158,-636],'moss_block'],
  ['habitatGroundNear',[2341,154,-631],'basalt'],
  ['habitatGroundMid',[2344,154,-628],'basalt'],
  ['habitatGroundFar',[2345,154,-626],'basalt'],
];
const ROW=Array.from({length:10},(_,i)=>i+2323);
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const xyz=p=>[p.x,p.y,p.z];
const near=(p,q,r)=>p&&Math.hypot(p.x-q[0],p.y-q[1],p.z-q[2])<=r;
const is=(b,q,m)=>b?.name===m&&xyz(b.position).every((n,i)=>n===q[i]);

export async function galespineLeeSpall({bot,command,score,check,waitUntil,confirmStance}) {
  const at=()=>bot.entity.position;
  const snapshot=async()=>{
    const o={};
    for (const k of ['owz_realm','owpa_home','owpa_slot1','owzp_class','owzp_lv','owzp_xp','owzp_pt','ocs_nonce','ocs_stage'])
      o[k]=await score(USER,k);
    return o;
  };
  const inv=()=>JSON.stringify(bot.inventory.items().map(it=>[it.slot,it.name,it.count]));
  const before=await snapshot(), bag=inv();
  check(bot.username===USER&&bot.game.gameMode==='adventure'&&before.owz_realm===2&&before.owpa_home===2&&
    before.owzp_class===2&&before.owzp_lv===1&&before.owzp_xp===0,'ordinary Zapdos Rogue, no survey or hunt progression');
  check(await score('#armed','ocs_ctl')===0,'canonical encounter authority is OFF');
  const cell=([x,y,z])=>bot.blockAt(at().offset(x-at().x,y-at().y,z-at().z));
  const nativeSupports=()=>SHAPE.every(([,q,m])=>is(cell(q),q,m));
  function dry() {
    return ROW.every(x=>cell([x,155,-633])?.name==='andesite'&&cell([x,156,-633])?.name==='air'&&
      cell([x,157,-633])?.name==='air'&&cell([x,158,-633])?.name==='air');
  }
  let lastSetup=Date.now();
  const setupListener=()=>lastSetup=Date.now();
  bot.on('forcedMove',setupListener);
  try {
    command(`tp ${USER} ${START.join(' ')}`);
    await waitUntil(()=>near(at(),START,.20)&&bot.entity.onGround&&Date.now()-lastSetup>425&&dry()&&nativeSupports(),
      'settled original contour and all native route/parent blocks loaded',25000);
    await confirmStance(USER,START);
  } finally {bot.off('forcedMove',setupListener)}

  let forced=0;
  const correction=()=>forced++;
  bot.on('forcedMove',correction);
  async function walk(goal,direction) {
    const from=xyz(at()), seen=new Set(), trace=[];
    let bad=null, span=0, ticks=0;
    check(bot.entity.onGround&&near(at(),direction>0?START:SCOUT,.35),'grounded original start of the contour leg');
    await bot.lookAt(at().offset(goal[0]-at().x,1.62,goal[2]-at().z),true);
    function tick() {
      const p=at(),i=Math.floor(p.x),under=cell([i,155,-633])?.name;
      span=(p.x-from[0])*direction;
      const dryFeet=ROW.includes(i)&&Math.abs(p.y-156)<.055&&Math.abs(p.z+632.5)<.44&&
        bot.entity.onGround&&under==='andesite'&&cell([i,156,-633])?.name==='air'&&cell([i,157,-633])?.name==='air';
      if(!dryFeet||span<-.15||span>9.50) bad??={feet:xyz(p),grounded:bot.entity.onGround,span,under};
      if(i!==trace.at(-1)) trace.push(i);
      seen.add(i);ticks+=1;
      if((p.x-goal[0])*direction>=-.16) bot.setControlState('forward',false);
    }
    bot.on('physicsTick',tick);
    try {
      bot.setControlState('forward',true);
      await waitUntil(()=>bad||forced||(at().x-goal[0])*direction>=-.16,
        'actual nine-block original Galespine contour '+direction,13500);
      bot.setControlState('forward',false);
      await sleep(170);
    } finally {bot.setControlState('forward',false);bot.off('physicsTick',tick);}
    const data={from,fromDirection:direction,feet:xyz(at()),horizontalBlocks:9,ticks,columns:trace};
    check(!bad&&!forced&&near(at(),goal,.35)&&bot.entity.onGround&&ROW.every(x=>seen.has(x))&&ticks>=32&&
      trace.every((v,i)=>i===0||(v-trace[i-1])*direction===1),'genuine clean contour walk: '+JSON.stringify({...data,bad,forced}));
    await confirmStance(USER,goal);
    return data;
  }
  async function lookWitness([key,q,mat]) {
    const p=at();
    await waitUntil(()=>is(cell(q),q,mat),'exact native material '+key,7000);
    // Ray towards the verified interior face point. Position stays on the
    // existing scout stance throughout; there is no camera teleport.
    const tx=q[0]+.85, ty=q[1]+.50, tz=q[2]+.85;
    await bot.lookAt(p.offset(tx-p.x,ty-p.y,tz-p.z),true);
    let hit;
    try {
      hit=await waitUntil(()=>{
        const b=bot.blockAtCursor(19);
        return is(b,q,mat)?b:null;
      },'native first-hit '+key,2750);
    } catch(error) {
      const b=bot.blockAtCursor(19);
      throw Error(key+' expected '+q.join(',')+' actual '+(b?b.name+' at '+xyz(b.position).join(','):'no first hit')+
        ' from '+xyz(at()).join(',')+': '+error.message);
    }
    const hitCell=xyz(hit.position);
    await bot.lookAt(p.offset(p.x-tx,1.62,p.z-tz),true);
    const miss=bot.blockAtCursor(19);
    check(!is(miss,q,mat)&&near(at(),SCOUT,.36)&&bot.entity.onGround,'look-away control did not read matching '+key);
    return {point:q,material:mat,firstHit:hitCell,lookAwayRejected:true,lookAwayHit:miss?{name:miss.name,point:xyz(miss.position)}:null};
  }

  let outward,returned;
  const view={};
  try {
    outward=await walk(SCOUT,1);
    // Publish every block check independently so the evidence is not inferred
    // from a crosshair aimed at one decorative material only.
    for(const witness of RAYS) view[witness[0]]=await lookWitness(witness);
    returned=await walk(START,-1);
    const after=await snapshot();
    check(!forced&&JSON.stringify(before)===JSON.stringify(after)&&inv()===bag&&dry()&&nativeSupports(),
      'continued zero forced movement, stable class/XP/inventory and identical original rib/contour');
    check(await score('#armed','ocs_ctl')===0,'room gate remained OFF before and after the scenic test');
  } finally {bot.off('forcedMove',correction);bot.clearControlStates();}
  return {scope:'original Galespine contour and six native eye-ray targets; no encounter',
    setupPlacement:START,scout:SCOUT,outward,returned,view,forcedMoves:forced,allOriginalSupportsKept:SHAPE.length,
    signedGroundBlocksVerified:3,visibleNewGeologyAndMoss:true,inventoryAndProgressionUnchanged:true,
    spawnOrHuntAuthorityUsed:false,whole23BlockRouteWalked:false,graphicalClientVerified:false};
}
