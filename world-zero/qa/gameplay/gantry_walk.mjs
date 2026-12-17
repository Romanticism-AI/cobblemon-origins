// Observational fixture: a local vanilla bot really walks a short surveyed
// deck segment. The console may move it to the starting block exactly once.
const USER = 'QAMoltres'
const START = [-987.5, 95, 625.5]
const END = [-982.5, 95, 625.5]
const close = (p, q, tolerance) => p && Math.hypot(p.x-q[0], p.y-q[1], p.z-q[2]) <= tolerance
const pArray = p => [p.x,p.y,p.z]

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

  await command(`tp ${USER} ${START.join(' ')}`)
  await waitUntil(() => close(bot.entity?.position,START,.25) && bot.entity.onGround &&
    Array.from({length:6},(_,i)=>i-988).every(x =>
      at(x,94,625)?.name==='calcite' && at(x,95,625)?.name==='air' && at(x,96,625)?.name==='air'),
    'loaded flat native Gantry calcite strip (6 floors, 12 air cells)', 12000)
  await confirm('QA_GANTRY_SETUP', START)
  const legs = []
  let corrections = 0
  const forced = () => { corrections += 1 }
  bot.on('forcedMove', forced)
  try {
    for (const [label,goal,direction] of [['QA_GANTRY_EAST',END,1], ['QA_GANTRY_WEST',START,-1]]) {
      const begin = pArray(bot.entity.position)
      const samples = []
      const sequence = new Set()
      let unsafe = false
      const watch = () => {
        const p = bot.entity?.position
        if (!p) { unsafe = true; return }
        if (Math.abs(p.y-95)>.08 || Math.abs(p.z-625.5)>.32 || !bot.entity.onGround) unsafe = true
        samples.push(pArray(p))
        sequence.add(Math.floor(p.x))
      }
      // Looking along the exact center of the one-block line gives the
      // normal forward input an X-axis component without drifting to a wall.
      const atGoal = bot.entity.position.offset(goal[0]-bot.entity.position.x,1.62,goal[2]-bot.entity.position.z)
      await bot.lookAt(atGoal,true)
      bot.on('physicsTick',watch)
      try {
        bot.setControlState('forward',true)
        await waitUntil(() => unsafe || corrections || (bot.entity.position.x-goal[0])*direction>=-.24,
          'walk along Gantry '+label, 12000)
      } finally {
        bot.setControlState('forward',false)
        bot.off('physicsTick',watch)
      }
      const end = pArray(bot.entity.position)
      check(!unsafe && !corrections, 'no falls, collision detours or server correction during the walk')
      check(close(bot.entity.position,goal,.65) && (end[0]-begin[0])*direction>=4.25 &&
        samples.length>=8 && sequence.size>=5, 'continuous deck walking, not just arriving at the finish')
      await confirm(label,goal)
      legs.push({from:begin, to:end, physicsTicks:samples.length, crossedFloorColumns:[...sequence],
        targetConfirmedByServer:true})
    }
  } finally { bot.off('forcedMove',forced); bot.clearControlStates() }
  return {landmark:'Cinder Survey Gantry',setupTeleport:START,teleportsDuringWalk:corrections,
    expectedFeetY:95,plan:{start:START,end:END},legs,scope:'local physical stride and server endpoint only; no hunt, harvest, or authentication claim'}
}
