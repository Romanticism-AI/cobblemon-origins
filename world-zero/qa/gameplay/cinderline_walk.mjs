import { cinderlineHighReturn } from './cinderline_high_return.mjs'
// Physical Cinderline Quarry entry -> Survey Cut -> same exterior contact.
// One setup positioning command only. No story-clear, door, lease or XP writes.
const USER = 'QAMoltres'
const START = [-1784.5, 96, 1249.5]
const ROOM = [-1754.5, 96, 1249.5]
const F = Array.from({length:31}, (_, i) => i - 1785)
const FLOOR = {tuff:1, tuff_bricks:1, calcite:1}
const near = (p, q, t) => p && Math.hypot(p.x-q[0],p.y-q[1],p.z-q[2])<=t
const xyz = p => [p.x,p.y,p.z]

export async function cinderlineWalk({bot, command, check, waitUntil}) {
  check(bot.username===USER && bot.game.gameMode==='adventure', 'designated local Moltres Adventure test client')
  const blockAt = (x,y,z) => {
    const p = bot.entity?.position
    return p && bot.blockAt(p.offset(x-p.x,y-p.y,z-p.z))?.name
  }
  const witnesses = () => F.every(x => Object.hasOwn(FLOOR,blockAt(x,95,1249)) &&
    blockAt(x,96,1249)==='air' && blockAt(x,97,1249)==='air') &&
    blockAt(-1773,96,1250)==='tuff_bricks' && blockAt(-1773,97,1250)==='basalt'
  async function confirm(label,[x,y,z]) {
    let found = false
    const listener = s => { if (String(s)===label) found=true }
    bot.on('messagestr',listener)
    try {
      await command(`execute if entity @a[name=${USER},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.9] run tellraw ${USER} {"text":"${label}"}`)
      await waitUntil(()=>found, 'server observed '+label, 7000)
    } finally { bot.off('messagestr',listener) }
  }
  await command(`tp ${USER} ${START.join(' ')}`)
  await waitUntil(()=>near(bot.entity?.position,START,.25) && bot.entity.onGround && witnesses(),
    'loaded Cinderline quarry floor/headroom and exact throat wall',20000)
  await confirm('QA_CINDERLINE_OUTSIDE',START)
  const legs = []
  let highReturn
  let forcedMoves = 0
  const forced = () => { forcedMoves += 1 }
  bot.on('forcedMove',forced)
  try {
    for (const [label,goal,direction] of [
      ['QA_CINDERLINE_SURVEY_CUT',ROOM,1], ['QA_CINDERLINE_RETURN',START,-1]
    ]) {
      const p = bot.entity.position
      const from = xyz(p)
      let ticks=0, outside=false
      const seen=new Set()
      const onTick=()=>{
        const q=bot.entity?.position
        if (!q || Math.abs(q.y-96)>.08 || Math.abs(q.z-1249.5)>.32 || !bot.entity.onGround) {
          outside=true
          return
        }
        ticks += 1
        seen.add(Math.floor(q.x))
      }
      await bot.lookAt(p.offset(goal[0]-p.x,1.62,goal[2]-p.z),true)
      bot.on('physicsTick',onTick)
      try {
        bot.setControlState('forward',true)
        await waitUntil(()=>outside || forcedMoves || direction*(bot.entity.position.x-goal[0])>=-.24,
          'physical walk '+label,24000)
      } finally {
        bot.setControlState('forward',false)
        bot.off('physicsTick',onTick)
      }
      const to=xyz(bot.entity.position)
      check(!outside && !forcedMoves && ticks>=85 && F.every(x=>seen.has(x)) &&
        direction*(to[0]-from[0])>=29.2 && near(bot.entity.position,goal,.65) && witnesses(),
      'walk crossed every authored corridor column without displacement, jump or lateral detour')
      await confirm(label,goal)
      legs.push({label,from,to,ticks,traversed:[...seen],confirmedByServer:true})
      if (direction===1) highReturn=await cinderlineHighReturn({bot,command,check,waitUntil})
    }
  } finally { bot.off('forcedMove',forced);bot.clearControlStates() }
  return {landmark:'Cinderline Quarry · Survey Cut',setupTeleport:START,teleportsOrCorrectionsDuringWalk:forcedMoves,
    horizontalSpan:30,verifiedColumns:F.length,throatWitness:[-1773,96,1250],legs,highReturn,
    scope:'outer legs: Vanilla same-mouth access; alternate physical return and ascent are reported separately in highReturn; no battle, admission or auth'}
}
