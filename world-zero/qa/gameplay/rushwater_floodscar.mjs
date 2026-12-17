// Read-only sightline witness for an authored trail marker. Three isolated
// placements establish visibility, not traversal, shading or first impression.
const PLAYER = 'QAZapdos'
const HOME = [672.5, 79, 290.5]
const TIE = [923, 72, 615, 'white_terracotta']
const SNAG = [922, 74, 615, 'stripped_spruce_log']
const CHALK = [928, 71, 586, 'calcite']
const RESOURCE_APPROACH = [[917.5,69,593.5],[919.5,70,586.5]]
const APPROACH = [[914.5,68,615.5],[916.5,68,616.5],[919.5,69,615.5]]
const near = (p, [x,y,z]) => p && Math.hypot(p.x-x,p.y-y,p.z-z)<.3
const is = (b,[x,y,z,name]) => b?.name===name &&
  b.position.x===x && b.position.y===y && b.position.z===z

export async function rushwaterFloodscar({bot, command, check, waitUntil}) {
  check(bot.username===PLAYER&&bot.game.gameMode==='adventure','designated disposable Zapdos client')
  const witnesses=[], chalkWitnesses=[]
  async function at(coords) {
    command(`tp ${PLAYER} ${coords.join(' ')}`)
    await waitUntil(()=>near(bot.entity?.position,coords)&&bot.entity.onGround,'grounded Rushwater fixture placement',16000)
  }
  function atBlock([x,y,z],delta=0) {
    const p=bot.entity.position
    return p.offset(x+delta-p.x,y+delta-p.y,z+delta-p.z)
  }
  try {
    for (const feet of APPROACH) {
      await at(feet)
      await waitUntil(()=>is(bot.blockAt(atBlock(TIE)),TIE)&&is(bot.blockAt(atBlock(SNAG)),SNAG),
        'visible-marker materials loaded from actual native map',16000)
      await bot.lookAt(atBlock(TIE,.5),true)
      await waitUntil(()=>is(bot.blockAtCursor(14),TIE),'pale tie first block of actual standing eye ray',5000)
      const p=bot.entity.position
      const t=atBlock(TIE,.5)
      await bot.lookAt(p.offset(p.x-t.x,1.62,p.z-t.z),true)
      check(!is(bot.blockAtCursor(14),TIE),'look-away control must not find the fixed marker')
      witnesses.push({ feet, firstHitTie:true, lookAwayRejected:true })
    }
    for (const feet of RESOURCE_APPROACH) {
      await at(feet)
      await waitUntil(()=>is(bot.blockAt(atBlock(CHALK)),CHALK),
        'Chalk Scar calcite loaded from native map',16000)
      await bot.lookAt(atBlock(CHALK,.5),true)
      await waitUntil(()=>is(bot.blockAtCursor(19),CHALK),'calcite is the first eye-ray block toward Clay Shelf',5000)
      const p=bot.entity.position, c=atBlock(CHALK,.5)
      await bot.lookAt(p.offset(p.x-c.x,1.62,p.z-c.z),true)
      check(!is(bot.blockAtCursor(19),CHALK),'look-away control does not find the resource clue')
      chalkWitnesses.push({ feet, firstHitCalcite:true, lookAwayRejected:true })
    }
  } finally { await at(HOME) }
  return { tie:TIE, snag:SNAG, witnesses, chalkScar:{calcite:CHALK,witnesses:chalkWitnesses}, operatorWaypointPlacement:true, renderedScreenshot:false }
}
