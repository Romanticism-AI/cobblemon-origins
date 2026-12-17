// Dawn/daylight and perceived brightness require a real client. The
// protocol client establishes that the marker is a visible first-hit block
// from both actual eye-level positions on the approach, not a rendering.
const PLAYER = 'QAZapdos'
const HOME = [672.5, 79, 290.5]
const LAMP = [1551, 72, 670]
const OBSERVERS = [
  ['upperFreightRoad', [1568.5, 65, 672.5]],
  ['sluiceContact', [1553.5, 69, 672.5]],
]
const near = (p, [x,y,z]) => p && Math.hypot(p.x-x,p.y-y,p.z-z) < .35
const exactLamp = (block) => block?.name === 'sea_lantern' &&
  [block.position.x, block.position.y, block.position.z].every((v,i)=>v===LAMP[i])

export async function reedglassDatum({bot, command, check, waitUntil}) {
  check(bot.username===PLAYER && bot.game.gameMode==='adventure', 'designated disposable Zapdos client')
  const witnesses={}
  async function at(coords, label) {
    command(`tp ${PLAYER} ${coords.join(' ')}`)
    await waitUntil(()=>near(bot.entity?.position,coords) && bot.entity.onGround, label,15000)
  }
  try {
    for (const [label,coords] of OBSERVERS) {
      await at(coords,'loaded feet of '+label)
      const p=bot.entity.position
      const center=p.offset(LAMP[0]+.5-p.x,LAMP[1]+.5-p.y,LAMP[2]+.5-p.z)
      await waitUntil(()=>exactLamp(bot.blockAt(center)),'authoritative lamp chunk at '+label,15000)
      await bot.lookAt(center,true)
      await waitUntil(()=>exactLamp(bot.blockAtCursor(24)),'lamp is the first eye-ray block from '+label,5000)
      // Negative control: facing away must not report the fixed lamp.
      await bot.lookAt(p.offset(p.x-center.x,1.62,p.z-center.z),true)
      check(!exactLamp(bot.blockAtCursor(24)),'the result responds to aim, not proximity')
      witnesses[label]={position:coords,firstHitLamp:true,lookAwayRejected:true}
    }
  } finally { await at(HOME,'returned to Stormlee checkpoint after fixture') }
  return { witnesses,lamp:LAMP,operatorWaypointPlacement:true,realWalkingVerified:false,renderedScreenshot:false }
}
