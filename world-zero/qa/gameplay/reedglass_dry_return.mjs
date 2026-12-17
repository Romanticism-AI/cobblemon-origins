// Physically follow the reviewed southern inspection gallery and the original road grade.
// The only placement is at the rear Relief Chamber. Gates, score and actors are read-only.
const USER='QAZapdos'
const INNER=[[1503.5,69,681.5],[1504.5,69,681.5],[1504.5,69,684.5],[1510.5,69,687.5],
  // At the southern gallery elbow, z688 is walled west of x1510.
  // Move between the two rows at x1516, where both are clear, instead of
  // slicing diagonally into the narrow x1510 west end on the reverse walk.
  [1516.5,69,687.5],[1516.5,69,688.5],[1537.5,69,688.5],[1547.5,69,681.5],[1547.5,69,672.5]]
const OUT=[1568.5,65,672.5]
const GRADE_BACK=[[1565,65,false],[1564,66,true],[1563,66,false],[1562,67,true],[1561,67,false],
  [1560,68,true],[1557,68,false],[1556,69,true],[1547,69,false]]
const allowed=new Set(['polished_tuff','cyan_terracotta','stone_bricks','tuff','andesite','tuff_bricks'])
const near=(p,q,t)=>p&&Math.hypot(p.x-q[0],p.y-q[1],p.z-q[2])<=t
const pos=p=>[p.x,p.y,p.z]
const wait=ms=>new Promise(ok=>setTimeout(ok,ms))
const grade=x=>x<=1556?69:x<=1560?68:x<=1562?67:x<=1564?66:65

export async function reedglassDryReturn({bot,command,score,check,waitUntil}) {
  let forced=0
  const corrected=()=>forced++
  const at=()=>bot.entity.position
  const witnesses={}, hall=[], slope=[]
  function cell(x,y,z) {
    const p=at()
    return bot.blockAt(p.offset(x-p.x,y-p.y,z-p.z))
  }
  async function confirm(label,[x,y,z]) {
    let found=false
    const echo=s=>{if(String(s)===label)found=true}
    bot.on('messagestr',echo)
    try {
      command(`execute if entity @a[name=${USER},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.8] run tellraw ${USER} {"text":"${label}"}`)
      await waitUntil(()=>found,'server confirmed '+label,7500)
    } finally {bot.off('messagestr',echo)}
  }
  async function eye(label,[x,y,z],under) {
    const match=b=>b?.name==='sea_lantern'&&b.position.x===x&&b.position.y===y&&b.position.z===z
    await waitUntil(()=>match(cell(x,y,z)),'exact Reedglass cue '+label,12000)
    const p=at()
    await bot.lookAt(p.offset(x+.5-p.x,y+(under?.025:.5)-p.y,z+.5-p.z),true)
    await waitUntil(()=>match(bot.blockAtCursor(25)),'first unobstructed eye ray at '+label,6000)
    await bot.lookAt(p.offset(p.x-x-.5,1.62,p.z-z-.5),true)
    check(!match(bot.blockAtCursor(25)),'looking away does not read Reedglass '+label)
    witnesses[label]={target:[x,y,z],firstHit:true,lookAwayRejected:true,feet:pos(at())}
  }
  async function innerLeg(i,reverse) {
    const a=INNER[i+(reverse?1:0)], b=INNER[i+(reverse?0:1)], p=at()
    check(near(p,a,.71)&&bot.entity.onGround,'actual grounded Reedglass inner leg '+i)
    const [x0,z0]=[p.x,p.z], dx=b[0]-x0,dz=b[2]-z0,d=Math.hypot(dx,dz), u=dx/d,v=dz/d
    const intended=Math.hypot(b[0]-a[0],b[2]-a[2])
    let failure=null, distance=0, ticks=0
    const tick=()=>{
      const q=at(), x=q.x-x0,z=q.z-z0, a=Math.floor(q.x),b=Math.floor(q.z)
      distance=x*u+z*v
      const crossTrack=x*v-z*u
      const floor=cell(a,68,b)?.name, feet=cell(a,69,b)?.name, head=cell(a,70,b)?.name
      const reason=Math.abs(crossTrack)>.59?'lateral drift':
        distance<-.25||distance>d+.84?'longitudinal drift':
        Math.abs(q.y-69)>.07||!bot.entity.onGround?'lost dry grounded height':
        !allowed.has(floor)||feet!=='air'||head!=='air'?'non-route support or headroom':null
      if (reason&&!failure) failure={reason,tick:ticks,position:pos(q),crossTrack,distance,
        floor,feet,head,onGround:bot.entity.onGround}
      ++ticks
    }
    await bot.lookAt(p.offset(dx,1.62,dz),true)
    bot.on('physicsTick',tick)
    try {
      bot.setControlState('forward',true)
      await waitUntil(()=>failure||forced||(distance>=d-(intended<2?.12:.19)),
        'real physical Reedglass inner route '+i+' reverse='+reverse,20000)
      bot.setControlState('forward',false)
      await wait(180)
    } finally {
      bot.setControlState('forward',false)
      bot.off('physicsTick',tick)
    }
    const data={i,reverse,plannedSpan:intended,ticks,endingFeet:pos(at())}
    check(!failure&&!forced&&near(at(),b,.64)&&ticks>=Math.floor(intended*3),
      'Reedglass inner witness failed '+JSON.stringify({...data,startedFeet:[x0,69,z0],target:b,failure,forced}))
    hall.push(data)
  }
  async function gradeLeg(to,{jump=false,reverse=false}={}) {
    const p=at(), dir=reverse?-1:1, [x,y,z]=to
    check((x-p.x)*dir>0,'ordinary stride toward correct Reedglass grade point')
    const levels=new Set(),columns=new Set()
    let drift=false,ticks=0
    const tick=()=>{
      const q=at(),i=Math.floor(q.x)
      if(Math.abs(q.z-672.5)>.37||q.y<64.98||q.y>70.34||q.x<1547.1||q.x>1569.1) drift=true
      if(bot.entity.onGround&&Math.abs(q.y-grade(i))<.07)levels.add(grade(i))
      if(i>=1547&&i<=1568)columns.add(i)
      ++ticks
      bot.setControlState('jump',false)
    }
    await bot.lookAt(p.offset(x-p.x,1.62,z-p.z),true)
    bot.on('physicsTick',tick)
    try {
      bot.setControlState('forward',true)
      if(jump)bot.setControlState('jump',true)
      await waitUntil(()=>drift||forced||(at().x-x)*dir>=-.16,
        'real exterior Reedglass sill to '+x,17000)
      bot.setControlState('forward',false)
      bot.setControlState('jump',false)
      await wait(180)
      await waitUntil(()=>drift||forced||(near(at(),to,.55)&&bot.entity.onGround),
        'grounded exterior Reedglass landing to '+x,3200)
    } finally {
      bot.setControlState('forward',false)
      bot.setControlState('jump',false)
      bot.off('physicsTick',tick)
    }
    const data={x,reverse,jump,ticks,levels:[...levels],columns:[...columns],endingFeet:pos(at())}
    check(!drift&&!forced&&near(at(),to,.55)&&Math.abs(at().y-y)<.06,
      'Reedglass grade witness failed '+JSON.stringify({...data,drift,forced}))
    slope.push(data)
  }

  check(bot.username===USER&&bot.game.gameMode==='adventure','designated Zapdos Adventure client')
  const guarded=await score('#armed','ocs_ctl')
  check(guarded===0,'existing room authority is OFF before movement')
  let settled = Date.now()
  const setupMovement = () => { settled = Date.now() }
  bot.on('forcedMove',setupMovement)
  try {
    command(`tp ${USER} ${INNER[0].join(' ')}`)
    await waitUntil(()=>near(at(),INNER[0],.24)&&bot.entity.onGround&&Date.now()-settled>=850,
      'grounded setup with no outstanding positioning acknowledgements',20000)
    await confirm('QA_REEDGLASS_DRY_RELIEF_START',INNER[0])
    await waitUntil(()=>near(at(),INNER[0],.24)&&bot.entity.onGround&&Date.now()-settled>=850,
      'server-confirmed settled Relief Chamber position before walking',15000)
  } finally {bot.off('forcedMove',setupMovement)}
  bot.on('forcedMove',corrected)
  try {
    await eye('reliefReturnLamp',[1505,72,685],true)
    for(let i=0;i<INNER.length-1;i++) {
      await innerLeg(i,false)
      if(i===5)await eye('southernGalleryLamp',[1541,72,685],true)
    }
    await confirm('QA_REEDGLASS_DRY_INTAKE_JUNCTION',INNER.at(-1))
    check(cell(1552,68,672)?.name==='stone_bricks'&&cell(1553,68,672)?.name==='tuff',
      'existing dressed entrance meets a distinct older road support')
    await waitUntil(()=>Array.from({length:22},(_,i)=>1547+i).every(x=>{
      const y=grade(x)
      return allowed.has(cell(x,y-1,672)?.name)&&cell(x,y,672)?.name==='air'&&cell(x,y+1,672)?.name==='air'
    }), 'actual grade, old road seam and full exterior headroom')
    await gradeLeg(OUT)
    check(slope[0].columns.length===22&&[69,68,67,66,65].every(y=>slope[0].levels.includes(y)),
      'all exterior columns and all five actual heights observed by physics')
    await confirm('QA_REEDGLASS_DRY_OUTSIDE_ROAD',OUT)
    await eye('floodDatumOutside',[1551,72,670],false)
    for(const [x,y,jump] of GRADE_BACK)await gradeLeg([x+.5,y,672.5],{reverse:true,jump})
    for(let i=INNER.length-2;i>=0;i--)await innerLeg(i,true)
    await confirm('QA_REEDGLASS_DRY_BACK_TO_RELIEF',INNER[0])
    check(!forced&&await score('#armed','ocs_ctl')===guarded,'no displacement, original room authority still OFF')
    return {separateDryGallery:true,olderRoadSeamReached:true,returnedToRelief:true,setupPlacement:INNER[0],
      verifiedRoadDrop:4,returnJumps:slope.filter(q=>q.jump).length,teleportsOrCorrections:forced,hall,slope,witnesses,
      horizontalSpanPlanned:21+hall.filter(q=>!q.reverse).reduce((a,q)=>a+q.plannedSpan,0),
      roomAuthorityUnchanged:true,scope:'physical dry route and first-hit cue rays only, no guardian, encounter, admission, or graphical judgement'}
  } finally {
    bot.off('forcedMove',corrected)
    bot.clearControlStates()
  }
}
