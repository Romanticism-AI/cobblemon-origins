// Observational fixture: a local vanilla bot really walks a short surveyed
// deck segment. The console may move it to the starting block exactly once.
const USER = 'QAMoltres'
const START = [-987.5, 95, 625.5]
const END = [-982.5, 95, 625.5]
const close = (p, q, tolerance) => p && Math.hypot(p.x-q[0], p.y-q[1], p.z-q[2]) <= tolerance
const pArray = p => [p.x,p.y,p.z]
const pause = ms => new Promise(resolve=>setTimeout(resolve,ms))

export async function gantryWalk({bot, command, check, waitUntil}) {
  check(bot.username === USER && bot.game.gameMode === 'adventure', 'designated local Adventure test client')
  const at = (x,y,z) => {
    const p = bot.entity?.position
    return p && bot.blockAt(p.offset(x-p.x,y-p.y,z-p.z))
  }
  // Server confirmation is read-only; the selection must match the same
  // authoritative player's feet and Adventure mode to deliver the message.
  async function confirm(label, [x,y,z]) {
    let confirmed = false
    const collect = line => { if (String(line) === label) confirmed = true }
    bot.on('messagestr', collect)
    try {
      await command(`execute if entity @a[name=${USER},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.85] run tellraw ${USER} {"text":"${label}"}`)
      await waitUntil(() => confirmed, 'server confirmed ' + label, 7000)
    } finally { bot.off('messagestr', collect) }
  }

  let setupAcks=0, settledTicks=0
  const admitSetup=()=>{
    if(close(bot.entity.position,START,.25)){
      setupAcks++
      settledTicks=0
    }
  }
  const settling=()=>{
    if(setupAcks>0&&close(bot.entity.position,START,.25)&&bot.entity.onGround)++settledTicks
    else settledTicks=0
  }
  bot.on('forcedMove',admitSetup)
  bot.on('physicsTick',settling)
  try {
    await command(`tp ${USER} ${START.join(' ')}`)
    await waitUntil(() => setupAcks>0&&settledTicks>=6&&Array.from({length:6},(_,i)=>i-988).every(x =>
      at(x,94,625)?.name==='calcite'&&at(x,95,625)?.name==='air'&&at(x,96,625)?.name==='air'),
      'exact setup acknowledgement and grounded Gantry support',16000)
    await confirm('QA_GANTRY_SETUP', START)
    // Loaded positions alone can precede the next server tick. Recheck the
    // idle pose before opening the ordinary-movement measurement window.
    await pause(400)
    // Vanilla can acknowledge a correction caused by its setup teleport as
    // well as the first packet. Both precede the measurement window.
    check(setupAcks>0&&setupAcks<=3&&settledTicks>=6,'bounded confirmed setup acknowledgement only')
  } catch(error) {
    throw Error(error.message+'; setupAcks='+setupAcks+' stationaryTicks='+settledTicks+
      ' feet='+JSON.stringify(bot.entity?.position)+' grounded='+bot.entity?.onGround,{cause:error})
  } finally {
    bot.off('forcedMove',admitSetup)
    bot.off('physicsTick',settling)
  }
  const legs = []
  let corrections = 0
  const forced = () => { corrections += 1 }
  bot.on('forcedMove', forced)
  try {
    for (const [label,goal,direction] of [['QA_GANTRY_EAST',END,1], ['QA_GANTRY_WEST',START,-1]]) {
      const begin = pArray(bot.entity.position)
      const samples = []
      const sequence = new Set()
      let unsafe = null
      let braked=false
      const watch = () => {
        const p = bot.entity?.position
        if (!p) { unsafe??={missing:true}; return }
        const x=Math.floor(p.x)
        if (Math.abs(p.y-95)>.08 || Math.abs(p.z-625.5)>.32 || x< -988 || x> -983)
          unsafe??={feet:pArray(p),grounded:bot.entity.onGround}
        samples.push(pArray(p))
        if (bot.entity.onGround) sequence.add(x)
        if (!braked&&(p.x-goal[0])*direction>=-.24) {
          braked=true
          bot.setControlState('forward',false)
        }
      }
      // Looking along the exact center of the one-block line gives the
      // normal forward input an X-axis component without drifting to a wall.
      const atGoal = bot.entity.position.offset(goal[0]-bot.entity.position.x,1.62,goal[2]-bot.entity.position.z)
      await bot.lookAt(atGoal,true)
      bot.on('physicsTick',watch)
      try {
        bot.setControlState('forward',true)
        await waitUntil(() => unsafe || corrections || braked,
          'walk along Gantry '+label, 12000)
        bot.setControlState('forward',false)
        await waitUntil(()=>unsafe||corrections||(close(bot.entity.position,goal,.60)&&bot.entity.onGround
          &&Math.hypot(bot.entity.velocity.x,bot.entity.velocity.z)<.035),
          'grounded resting Gantry endpoint '+label,4500)
        if (!unsafe&&!corrections) await confirm(label,goal)
        const end = pArray(bot.entity.position)
        check(!unsafe && !corrections, 'no falls, collision detours or server correction during '+label+'; first='+
          JSON.stringify(unsafe)+' corrections='+corrections+' endpoint='+JSON.stringify(end))
        const crossedFloorColumns=[...sequence]
        const expected=Array.from({length:6},(_,i)=>direction===1?-988+i:-983-i)
        check(close(bot.entity.position,goal,.65)&&(end[0]-begin[0])*direction>=4.25&&samples.length>=8&&
          crossedFloorColumns.join(',')===expected.join(','),'all six deck columns supported ordered native movement')
        legs.push({from:begin,to:end,physicsTicks:samples.length,crossedFloorColumns,targetConfirmedByServer:true})
      } finally {
        bot.setControlState('forward',false)
        bot.off('physicsTick',watch)
      }
    }
  } finally { bot.off('forcedMove',forced); bot.clearControlStates() }
  return {landmark:'Cinder Survey Gantry',setupTeleport:START,teleportsDuringWalk:corrections,
    setupTeleportSettled:true,setupAcknowledgements:setupAcks,expectedFeetY:95,plan:{start:START,end:END},legs,scope:'local physical stride and server endpoint only; no hunt, harvest, or authentication claim'}
}
