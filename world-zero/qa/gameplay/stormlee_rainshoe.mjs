// Read the original altar blocks from native terrain and ray-check the
// new gate cue. The arrival placement is real; exit points are fixtures.
const PLAYER='QAZapdos'
const HOME=[672.5,79,290.5]
const WITNESSES=[
  { from:'arrival', at:HOME, blocks:[
    [672,80,278,'cyan_terracotta'],[671,84,278,'copper_block'],
    [672,84,278,'copper_block'],[674,82,278,'copper_block'],
  ] },
  { from:'courtApproach', at:[672.5,78,312.5], blocks:[[675,78,316,'copper_block']] },
  { from:'gate', at:[672.5,76,320.5], blocks:[[675,77,320,'copper_block']] },
]
const near=(p,[x,y,z])=>p&&Math.hypot(p.x-x,p.y-y,p.z-z)<.35
const is=(b,[x,y,z,name])=>b?.name===name&&b.position.x===x&&b.position.y===y&&b.position.z===z

export async function stormleeRainshoe({bot,command,check,waitUntil}) {
  check(bot.username===PLAYER&&bot.game.gameMode==='adventure','disposable genuine Stormlee arrival')
  const views=[]; let originalAltarBlocksObserved=0
  async function stand(stance,where) {
    if (where!=='arrival') command(`tp ${PLAYER} ${stance.join(' ')}`)
    await waitUntil(()=>near(bot.entity?.position,stance)&&bot.entity.onGround,where+' stance is grounded',16000)
  }
  try {
    for (const view of WITNESSES) {
      await stand(view.at,view.from)
      for (const target of view.blocks) {
        const p=bot.entity.position,[x,y,z]=target
        const center=p.offset(x+.5-p.x,y+.5-p.y,z+.5-p.z)
        await waitUntil(()=>is(bot.blockAt(center),target),'exact Stormlee material in native chunk',16000)
        // Preserve the original altar by exact native material readback.
        // Some native multipart shapes can occlude a center ray; do not
        // convert mere presence into a player sightline claim.
        if(view.from==='arrival') { originalAltarBlocksObserved++; continue }
        await bot.lookAt(center,true)
        await waitUntil(()=>is(bot.blockAtCursor(23),target),view.from+' first eye ray hits '+target.join(' '),5000)
      }
      if(view.from!=='arrival') views.push({from:view.from,position:view.at,exactTargetsSeen:view.blocks.length})
    }
  } finally { await stand(HOME,'reset to the ordinary arrival checkpoint') }
  return {originalAltarBlocksObserved,views,exitPositionsOperatorPlaced:true,renderedScreenshot:false}
}
