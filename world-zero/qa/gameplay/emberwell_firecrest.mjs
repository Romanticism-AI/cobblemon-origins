// Protocol-only proof of the sanctuary relief silhouette anchors. Neither
// framebuffer pixels nor a walking route from pad to forecourt are claimed.
const NAME='QAMoltres'
const PAD=[-895.5,104,673.5]
const COURT=[-895.5,104,681.5]
const RELIEF=[
  ['head',[-895,114,692,'yellow_terracotta']],
  ['leftQuill',[-902,114,692,'copper_block']],
  ['rightQuill',[-890,114,692,'copper_block']],
]
const near=(pos,xyz)=>pos&&Math.hypot(pos.x-xyz[0],pos.y-xyz[1],pos.z-xyz[2])<.35
const matches=(block,[x,y,z,name])=>block?.name===name&&block.position.x===x&&block.position.y===y&&block.position.z===z

export async function emberwellFirecrest({bot,command,check,waitUntil}) {
  check(bot.username===NAME&&bot.game.gameMode==='adventure','disposable genuine Emberwell arrival')
  const witnesses=[]
  async function observe(stance,from) {
    await waitUntil(()=>near(bot.entity?.position,stance)&&bot.entity.onGround,'grounded Emberwell '+from,16000)
    const hit=[]
    for (const [id,target] of RELIEF) {
      const p=bot.entity.position
      const center=p.offset(target[0]+.5-p.x,target[1]+.5-p.y,target[2]+.5-p.z)
      await waitUntil(()=>matches(bot.blockAt(center),target),'exact baked Firecrest '+id,16000)
      await bot.lookAt(center,true)
      await waitUntil(()=>matches(bot.blockAtCursor(27),target),from+' first eye ray hits '+id,5000)
      hit.push(id)
    }
    witnesses.push({from,position:stance,firstHitParts:hit})
  }
  try {
    await observe(PAD,'arrivalPad')
    command(`tp ${NAME} ${COURT.join(' ')}`)
    await observe(COURT,'forecourt')
  } finally {
    command(`tp ${NAME} ${PAD.join(' ')}`)
    await waitUntil(()=>near(bot.entity?.position,PAD)&&bot.entity.onGround,'reset fixture to real sanctuary pad')
  }
  return {nativeArrivalFirstView:true,witnesses,forecourtFixturePlacement:true,renderedScreenshot:false}
}
