// Articuno: cross the Moraine exterior seam, walk Screen Gallery, and descend
// two real full-block sills to the dry central aisle of Settling House.
const USER = 'QAArticuno'
const START = [-1790.5, 84, -1104.5]
const END = [-1790.5, 82, -1074.5]
const FLOOR = Array.from({ length: 31 }, (_, i) => -1105 + i)
const height = z => z < -1085 ? 84 : z < -1083 ? 83 : 82
const near = (p, [x, y, z], tolerance) => p && Math.hypot(p.x-x,p.y-y,p.z-z) <= tolerance

export async function moraineDescent({ bot, command, check, waitUntil }) {
  check(bot.username === USER && bot.game.gameMode === 'adventure', 'local Articuno Adventure client')
  const blockAt = (x, y, z) => {
    const p = bot.entity?.position
    return p && bot.blockAt(p.offset(x-p.x, y-p.y, z-p.z))?.name
  }
  const witnesses = () => FLOOR.every(z => {
    const y = height(z)
    const material = blockAt(-1791, y-1, z)
    return material && (z >= -1085 ? material === 'polished_tuff' : z >= -1104 ? material === 'andesite' : !['air','water','lava'].includes(material)) &&
      blockAt(-1791, y, z) === 'air' && blockAt(-1791, y+1, z) === 'air'
  }) && blockAt(-1791, 89, -1096) === 'stripped_spruce_log'
  async function confirm(label, [x,y,z]) {
    let found = false
    const listener = text => { if (String(text) === label) found = true }
    bot.on('messagestr', listener)
    try {
      await command(`execute if entity @a[name=${USER},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.8] run tellraw ${USER} {"text":"${label}"}`)
      await waitUntil(() => found, 'server observed '+label, 7500)
    } finally { bot.off('messagestr', listener) }
  }
  await command(`tp ${USER} ${START.join(' ')}`)
  await waitUntil(() => near(bot.entity?.position, START, .25) && bot.entity.onGround && witnesses(),
    'Moraine initial grounded entry, exact floors and timber gantry loaded', 20000)
  await confirm('QA_MORAINE_EXTERIOR', START)

  const levels = new Map()
  let ticks = 0, forcedMoves = 0, outside = false
  const onForced = () => { forcedMoves++ }
  const onTick = () => {
    const p = bot.entity?.position
    if (!p || Math.abs(p.x - START[0]) > .3 || p.y > START[1] + .03 ||
        p.y < END[1] - .03 || p.z < START[2] - .2 || p.z > END[2] + .75) {
      outside = true
      return
    }
    ++ticks
    const z = Math.floor(p.z)
    if (bot.entity.onGround && Math.abs(p.y - height(z)) < .08) levels.set(z, p.y)
  }
  const p = bot.entity.position
  await bot.lookAt(p.offset(0, 1.62, 30), true)
  bot.on('forcedMove', onForced)
  bot.on('physicsTick', onTick)
  try {
    bot.setControlState('forward', true)
    await waitUntil(() => outside || forcedMoves || (bot.entity.position.z >= END[2] - .22 && bot.entity.onGround),
      'normal Articuno walking and two gravity descents', 24000)
    bot.setControlState('forward', false)
    check(!outside && !forcedMoves && ticks >= 90 && near(bot.entity.position, END, .65) &&
      levels.get(-1105) === 84 && levels.get(-1084) === 83 && levels.get(-1075) === 82 &&
      FLOOR.filter(z => !levels.has(z)).every(z => [-1085,-1083].includes(z)) && witnesses(),
    'Moraine walker crossed the exterior seam and both full-block sills without jump, teleport or lateral detour')
    await confirm('QA_MORAINE_SETTLING_HOUSE', END)
    check(!forcedMoves, 'no forced moves before the destination was confirmed')
  } finally {
    bot.off('forcedMove', onForced)
    bot.off('physicsTick', onTick)
    bot.clearControlStates()
  }
  return {
    landmark: 'Moraine Intake · Screen Gallery to Settling House', setupTeleport: START,
    destination: END, horizontalSpan: 30, verticalDescent: 2, ticks,
    teleportsOrCorrectionsDuringWalk: forcedMoves, groundedColumns: [...levels.entries()],
    expectedColumnCount: FLOOR.length, confirmedByServer: true,
    scope: 'vanilla Adventure one-way descent; no ascent, exit, challenge, Cobblemon, graphics or authenticated player claim',
  }
}
