// Continue the real Settling House descent. No additional setup, gate writes or actors.
const USER='QAArticuno'
const POINTS=[[-1790.5,82,-1074.5],[-1790.5,81,-1055.5],[-1762.5,81,-1055.5],
  [-1762.5,81,-1109.5],[-1785.5,81,-1109.5]]
const RISE=-1068
const pause=ms=>new Promise(resolve=>setTimeout(resolve,ms))
const xyz=p=>[p.x,p.y,p.z]
const near=(p,q,t)=>Math.hypot(p.x-q[0],p.y-q[1],p.z-q[2])<t

export async function moraineEastReturn({bot,command,check,waitUntil}) {
  const position=()=>bot.entity.position
  const blockAt=(x,y,z)=>{
    const p=position()
    return bot.blockAt(p.offset(x-p.x,y-p.y,z-p.z))?.name
  }
  const use=(segment,tile)=>segment===0?(tile<RISE?82:81):81
  const legs=[]
  let forced=0, askedForReturn=false, returnBrief=false
  const corrected=()=>forced++
  const readBrief=msg=>{ if (String(msg).includes('take the east aisle to the East Inspection Return')) returnBrief=true }

  async function server(label,[x,y,z]) {
    let found=false
    const listen=s=>{if(String(s)===label) found=true}
    bot.on('messagestr',listen)
    try {
      command(`execute if entity @a[name=${USER},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.85] run tellraw ${USER} {"text":"${label}"}`)
      await waitUntil(()=>found,'server observed '+label,7000)
    } finally {bot.off('messagestr',listen)}
  }
  async function walk(segment,reverse) {
    const from=POINTS[segment+(reverse?1:0)],to=POINTS[segment+(reverse?0:1)]
    const [xf,,zf]=from,[xt,,zt]=to, xAxis=zf===zt
    const varying=xAxis?'x':'z', across=xAxis?'z':'x', goal=xAxis?xt:zt
    const sign=Math.sign((xAxis?xt-xf:zt-zf)), center=xAxis?zf:xf
    const n=Math.abs(xAxis?xt-xf:zt-zf), first=Math.floor(Math.min(xAxis?xf:zf,goal))
    const range=Array.from({length:n+1},(_,i)=>first+i)
    const floors=()=>range.every(k=>{
      const x=xAxis?k:Math.floor(center),z=xAxis?Math.floor(center):k,y=use(segment,k)
      return ['andesite','polished_tuff','tuff'].includes(blockAt(x,y-1,z))&&
        blockAt(x,y,z)==='air'&&blockAt(x,y+1,z)==='air'
    })
    check(near(position(),from,.76)&&bot.entity.onGround,'began next exact grounded course leg '+segment)
    await waitUntil(floors,'native floor/headroom for return leg '+segment,20000)
    if(segment===2) {
      check(blockAt(-1764,80,-1090)==='cyan_terracotta','real cyan strip beside the inspection bypass')
    }
    let out=false,jumped=false,ticks=0
    const seen=new Set(),grounded=new Set()
    const tick=()=>{
      const q=position(),k=Math.floor(q[varying])
      if(Math.abs(q[across]-center)>.47||q[varying]<(first-.15)||q[varying]>(first+n+1.15)||
        q.y<80.99||q.y>(segment===0?(reverse?82.31:82.06):81.06)) out=true
      ++ticks
      if(range.includes(k)) seen.add(k)
      // Ask the existing brief at the actual Vault decision point during
      // the same physical walk, never by invoking a server function.
      if(segment===1&&!reverse&&!askedForReturn&&Math.abs(q.x+1771.5)<.65) {
        askedForReturn=true
        bot.chat('/trigger owdsc_journal set 2')
      }
      if(bot.entity.onGround) grounded.add(Math.round(q.y))
      if(reverse&&segment===0&&!jumped&&bot.entity.onGround&&Math.abs(q.y-81)<.08&&q.z<=RISE+.60) {
        jumped=true
        bot.setControlState('jump',true)
      } else bot.setControlState('jump',false)
    }
    const p=position()
    await bot.lookAt(p.offset(xt-p.x,1.62,zt-p.z),true)
    bot.on('physicsTick',tick)
    try {
      bot.setControlState('forward',true)
      await waitUntil(()=>out||forced||((position()[varying]-goal)*sign>=-.17&&bot.entity.onGround),
        'physical East Inspection Return leg '+segment+' reverse='+reverse,33000)
      bot.setControlState('forward',false)
      bot.setControlState('jump',false)
      await pause(180)
    } finally {
      bot.setControlState('forward',false)
      bot.setControlState('jump',false)
      bot.off('physicsTick',tick)
    }
    check(!out&&!forced&&near(position(),to,.65)&&range.every(k=>seen.has(k))&&
      grounded.has(from[1])&&grounded.has(to[1])&&jumped===(reverse&&segment===0)&&ticks>=Math.floor(n*3),
      'Moraine verified path failed: '+JSON.stringify({segment,reverse,out,forced,landed:xyz(position()),jumped,seen:[...seen],grounded:[...grounded]}))
    legs.push({segment,reverse,plannedSpan:n,checkedColumns:seen.size,ticks,
      grounded:[...grounded],jumped,endingFeet:xyz(position())})
  }

  check(bot.username===USER&&bot.game.gameMode==='adventure'&&near(position(),POINTS[0],.65),
    'Articuno continues after real descent to Settling House')
  bot.on('forcedMove',corrected)
  bot.on('messagestr',readBrief)
  try {
    await server('QA_MORAINE_RETURN_START',POINTS[0])
    for(let j=0;j<4;j++) {
      await walk(j,false)
      if(j===1) await server('QA_MORAINE_RUNNER_TURN',POINTS[2])
    }
    await server('QA_MORAINE_DISTINCT_RETURN_CONTACT',POINTS[4])
    check(askedForReturn&&returnBrief,'real Vault journal shows the local inspection return direction')
    check(blockAt(-1786,80,-1110)==='tuff','true older outside bank, not only the dungeon socket')
    for(let j=3;j>=0;j--) await walk(j,true)
    await server('QA_MORAINE_BACK_TO_SETTLING',POINTS[0])
    check(!forced,'no changes of position by server during any leg')
    return {distinctReturnExit:true,reachedOlderExteriorBank:true,settlingHouseRoundTrip:true,
      spanEachWay:124,vaultJournalHintVerified:true,oneBlockDrop:1,outboundJumps:0,returnJumps:1,teleportsOrCorrections:forced,legs,
      cyanBypassWitness:[-1764,80,-1090],outsideContact:POINTS[4],
      scope:'physical Adventure route and exit only; no admission, battle, clearance or graphical quality claim'}
  } finally {
    bot.off('forcedMove',corrected)
    bot.off('messagestr',readBrief)
    bot.clearControlStates()
  }
}
