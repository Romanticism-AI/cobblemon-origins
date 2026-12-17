// Walk from real Survey Cut to the distinct high return terrace and back.
// Never teleports, occupies encounter positions or changes dungeon state.
const PLAYER='QAMoltres'
const POINTS=[[-1754.5,96,1249.5],[-1754.5,97,1273.5],[-1779.5,99,1273.5],
  [-1779.5,99,1270.5],[-1787.5,99,1270.5],[-1787.5,99,1269.5],[-1788.5,99,1269.5]]
const SURVEY=[-1755,101,1252], TRACE=[-1759,101,1273], TILE=[-1757,101,1273]
const FLOOR=new Set(['tuff','tuff_bricks','calcite','basalt'])
const delay=ms=>new Promise(ok=>setTimeout(ok,ms))
const near=(p,q,t)=>p&&Math.hypot(p.x-q[0],p.y-q[1],p.z-q[2])<t
const xyz=p=>[p.x,p.y,p.z]
const yAt=(seg,k)=>seg===0?(k<1261?96:97):seg===1?(k<=-1779?99:k<=-1769?98:97):99

export async function cinderlineHighReturn({bot,command,check,waitUntil,shortGallery=false,onGallery,onOldRoad}) {
  const point=()=>bot.entity.position
  let forced=0
  const correction=()=>forced++
  const legs=[], cues={}
  check(bot.username===PLAYER&&bot.game.gameMode==='adventure'&&near(point(),POINTS[0],.68),
    'alternate exit starts at the actually walked Survey Cut centre')

  async function observed(label,[x,y,z]) {
    let found=false
    const listener=s=>{if(String(s)===label)found=true}
    bot.on('messagestr',listener)
    try {
      command(`execute if entity @a[name=${PLAYER},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.8] run tellraw ${PLAYER} {"text":"${label}"}`)
      await waitUntil(()=>found,'server observed '+label,7500)
    } finally {bot.off('messagestr',listener)}
  }
  function blockAt(x,y,z) {
    const p=point()
    return bot.blockAt(p.offset(x-p.x,y-p.y,z-p.z))
  }
  async function eyeCue(label,target,material) {
    const match=b=>b?.name===material&&xyz(b.position).every((v,i)=>v===target[i])
    await waitUntil(()=>match(blockAt(...target)),'exact fixture loaded: '+label)
    const p=point()
    const [x,y,z]=target
    await bot.lookAt(p.offset(x+.5-p.x,y+.025-p.y,z+.5-p.z),true)
    await waitUntil(()=>match(bot.blockAtCursor(10)),'first unobstructed eye ray to '+label,5000)
    await bot.lookAt(p.offset(p.x-x-.5,1.62,p.z-z-.5),true)
    check(!match(bot.blockAtCursor(10)),'looking away does not report '+label)
    cues[label]={target,material,firstHit:true,lookAwayRejected:true,actualFeet:xyz(point())}
  }
  async function walk(seg,reverse) {
    const from=POINTS[seg+(reverse?1:0)],to=POINTS[seg+(reverse?0:1)]
    const [x0,,z0]=from,[x1,,z1]=to, xAxis=z0===z1
    const axis=xAxis?'x':'z', cross=xAxis?'z':'x', center=xAxis?z0:x0
    const goal=xAxis?x1:z1,start=xAxis?x0:z0,direction=Math.sign(goal-start), span=Math.abs(goal-start)
    const min=Math.floor(Math.min(goal,start))
    const row=Array.from({length:span+1},(_,i)=>i+min)
    check(near(point(),from,.72)&&bot.entity.onGround,'grounded exact Cinderline leg start '+seg)
    await waitUntil(()=>row.every(k=>{
      const x=xAxis?k:Math.floor(center), z=xAxis?Math.floor(center):k,y=yAt(seg,k)
      return FLOOR.has(blockAt(x,y-1,z)?.name)&&blockAt(x,y,z)?.name==='air'&&blockAt(x,y+1,z)?.name==='air'
    }), 'loaded native Cinderline alternate lane '+seg,20000)

    const risers=reverse?[]:seg===0?[[1261,96]]:seg===1?[[-1768,97],[-1778,98]]:[]
    const jumped=new Set(), grounded=new Set(), seen=new Set()
    let out=false,ticks=0
    const tick=()=>{
      const p=point(),k=Math.floor(p[axis])
      if(Math.abs(p[cross]-center)>.48||p[axis]<min-.1||p[axis]>min+span+1.12||
        p.y<Math.min(from[1],to[1])-.06||p.y>Math.max(from[1],to[1])+(reverse?.07:1.32)) out=true
      if(row.includes(k)) seen.add(k)
      if(bot.entity.onGround) grounded.add(Math.round(p.y))
      ++ticks
      const step=risers.find(([edge,base])=>!jumped.has(edge)&&bot.entity.onGround&&
        Math.abs(p.y-base)<.08&&(p[axis]-edge)*direction>=-.60)
      if(step) jumped.add(step[0])
      bot.setControlState('jump',!!step)
    }
    const p=point()
    await bot.lookAt(p.offset(x1-p.x,1.62,z1-p.z),true)
    bot.on('physicsTick',tick)
    try {
      bot.setControlState('forward',true)
      await waitUntil(()=>out||forced||((point()[axis]-goal)*direction>=-.17&&bot.entity.onGround),
        'physical alternate leg '+seg+' reverse='+reverse,22000)
      bot.setControlState('forward',false)
      bot.setControlState('jump',false)
      await delay(180)
    } finally {
      bot.setControlState('forward',false)
      bot.setControlState('jump',false)
      bot.off('physicsTick',tick)
    }
    const proof={seg,reverse,span,ticks,grounded:[...grounded],columns:seen.size,
      ordinaryJumps:jumped.size,to:xyz(point())}
    check(!out&&!forced&&near(point(),to,.63)&&row.every(k=>seen.has(k))&&grounded.has(from[1])&&
      grounded.has(to[1])&&jumped.size===risers.length&&ticks>=span*3,
      'physical alternate witness failed: '+JSON.stringify({...proof,out,forced,seen:[...seen]}))
    legs.push(proof)
  }

  bot.on('forcedMove',correction)
  try {
    await observed('QA_CINDERLINE_ALT_SURVEY',POINTS[0])
    await eyeCue('surveyGauge',SURVEY,'sea_lantern')
    const segmentCount=shortGallery?1:6
    for(let j=0;j<segmentCount;j++) {
      await walk(j,false)
      if(j===0) {
        await observed('QA_CINDERLINE_ALT_GALLERY',POINTS[1])
        await eyeCue('cyanCeilingTrace',TILE,'cyan_terracotta')
        await eyeCue('returnLantern',TRACE,'sea_lantern')
        if(onGallery) await onGallery()
      }
    }
    if(!shortGallery) {
      await observed('QA_CINDERLINE_ALT_OLDER_ROAD',POINTS[6])
      check(blockAt(-1789,98,1269)?.name==='basalt','stood on the exact old-road basalt after the separate mouth')
      if(onOldRoad) await onOldRoad()
    }
    for(let j=segmentCount-1;j>=0;j--) await walk(j,true)
    await observed('QA_CINDERLINE_ALT_BACK_TO_SURVEY',POINTS[0])
    check(!forced,'no correction during the actual alternate exit or reverse')
    if(shortGallery) return {scope:'Measured rise to the cyan gallery and back, no outside-road claim',
      spanEachWay:24, ascentOutward:1, returnedToSurvey:true, teleportsOrCorrections:forced, legs, cues}
    return {distinctHighExit:true,reachedOlderExteriorRoad:true,returnedToSurvey:true,
      spanEachWay:62,ascentOutward:3,outwardOrdinaryJumps:3,returnOrdinaryJumps:0,
      teleportsOrCorrections:forced,legs,cues,olderRoad:[-1789,99,1269],
      scope:'Vanilla Adventure route and eye-ray geometry only; no Guardian, battle, admission, reward or visual quality claim'}
  } finally {
    bot.off('forcedMove',correction)
    bot.clearControlStates()
  }
}
