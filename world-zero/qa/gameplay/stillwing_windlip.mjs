// Read back the original wing altar from the real spawn, then test two
// fixture stances along the westward departure. No graphics/walking claim.
const PLAYER='QAArticuno'
const HOME=[-1175.5,116,-501.5]
const ICE=[-1212,118,-509,'blue_ice']
const TAIL=[-1215,117,-509,'snow_block']
const VIEWS=[
  { name:'arrival', at:HOME, targets:[
    [-1162,127,-502,'polished_tuff'],[-1162,123,-509,'snow_block'],[-1162,123,-495,'snow_block'],
  ] },
  { name:'westArch', at:[-1205.5,115,-501.5], targets:[ICE] },
  { name:'westShoulder', at:[-1207.5,114,-501.5], targets:[ICE,TAIL] },
]
const at=(p,[x,y,z])=>p&&Math.hypot(p.x-x,p.y-y,p.z-z)<.35
const is=(b,[x,y,z,name])=>b?.name===name&&b.position.x===x&&b.position.y===y&&b.position.z===z

export async function stillwingWindlip({bot,command,check,waitUntil}) {
  check(bot.username===PLAYER&&bot.game.gameMode==='adventure','disposable genuine Stillwing arrival')
  const views=[]
  async function setStance(stance,name) {
    if (name!=='arrival') command(`tp ${PLAYER} ${stance.join(' ')}`)
    await waitUntil(()=>at(bot.entity?.position,stance)&&bot.entity.onGround,'Stillwing '+name+' grounded',16000)
  }
  try {
    for (const view of VIEWS) {
      await setStance(view.at,view.name)
      for (const target of view.targets) {
        const p=bot.entity.position,[x,y,z]=target
        const center=p.offset(x+.5-p.x,y+.5-p.y,z+.5-p.z)
        await waitUntil(()=>is(bot.blockAt(center),target),'exact sanctuary witness material',16000)
        await bot.lookAt(center,true)
        await waitUntil(()=>is(bot.blockAtCursor(24),target),view.name+' first eye ray hits '+target.join(' '),5000)
      }
      views.push({from:view.name,position:view.at,exactTargetsSeen:view.targets.length})
    }
  } finally { await setStance(HOME,'reset checkpoint') }
  return {originalAltarVisible:true,views,exitPositionsOperatorPlaced:true,renderedScreenshot:false}
}
