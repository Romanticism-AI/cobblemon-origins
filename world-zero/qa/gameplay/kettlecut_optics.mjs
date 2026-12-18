// Standard look packets and read-only server Rotation, not direct protocol/state writes.
// Mineflayer blockAtCursor uses body height and has an exact-zero-pitch guard.
// We use the actual standing eye and unfiltered first collision in native loaded blocks.
export const GAUGE_TARGET=Object.freeze([-1923,94,-1378])
export const GAUGE_AIM=Object.freeze([-1922.95,94.4,-1377.5])
export const GAUGE_AWAY=Object.freeze([-1927.5,94.4,-1377.5])
const degrees=180/Math.PI
const angular=(a,b)=>Math.abs(((a-b+540)%360+360)%360-180)

export function minecraftLook(direction) {
  const [x,y,z]=direction
  return [180-Math.atan2(-x,-z)*degrees,-Math.atan2(y,Math.hypot(x,z))*degrees]
}

export function lookVector([yaw,pitch]) {
  yaw=Math.PI-yaw/degrees
  pitch=-pitch/degrees
  const c=Math.cos(pitch)
  return [-Math.sin(yaw)*c,Math.sin(pitch),-Math.cos(yaw)*c]
}

const coordinates=block=>block?.position.toArray()??null
const solid=block=>block?{position:coordinates(block),material:block.name}:null
const matches=b=>b?.name==='calcite'&&coordinates(b).every((n,i)=>n===GAUGE_TARGET[i])

export async function kettlecutGaugeReading({bot,check,command,waitUntil,logIndex,consoleLine}) {
  const feet=bot.entity.position.clone()
  const stance=feet.toArray()
  const eyeHeight=bot.entity.eyeHeight
  const sameStance=()=>bot.entity.onGround&&bot.entity.eyeHeight===eyeHeight&&
    stance.every((n,i)=>Math.abs(n-bot.entity.position.toArray()[i])<.04)
  const point=([x,y,z])=>feet.offset(x-feet.x,y-feet.y,z-feet.z)
  const eye=feet.offset(0,eyeHeight,0)
  check(sameStance()&&eyeHeight===1.62&&stance[1]===93&&Math.floor(stance[0])===-1924&&Math.floor(stance[2])===-1378,
    'Actual standing eye on signed Kettlecut inspection spur')
  check(matches(bot.blockAt(point(GAUGE_TARGET))),'Actual loaded gauge calcite')
  async function observe(aim) {
    const expected=minecraftLook(point(aim).minus(eye).toArray())
    // Normal camera control waits for the client to update movement/look.
    await bot.lookAt(point(aim))
    const rotation=await waitUntil(async()=>{
      const from=logIndex()
      command('data get entity '+bot.username+' Rotation')
      const line=await consoleLine(from,l=>l.includes(bot.username+' has the following entity data: ['),
        'read-only Kettlecut server Rotation',4000)
      const nums=line.match(/\[([-+\d.eE]+)f?,\s*([-+\d.eE]+)f?\]$/)
      check(nums,'Unexpected native Rotation output: '+line)
      const got=nums.slice(1).map(Number)
      return angular(expected[0],got[0])<.25&&Math.abs(expected[1]-got[1])<.25?got:null
    },'Actual Kettlecut camera rotation at the signed pose',6500)
    check(sameStance(),'Unexpected stance movement while aiming at the gauge')
    const direction=lookVector(rotation)
    return {rotation,expected,direction,hit:bot.world.raycast(eye,feet.offset(...direction).minus(feet),6),
      legacyCursor:solid(bot.blockAtCursor(6))}
  }
  const toward=await observe(GAUGE_AIM)
  const detail=r=>({...r,hit:solid(r.hit)})
  check(matches(toward.hit),'Actual signed standing-eye first hit missed gauge '+JSON.stringify({
    feet:stance,eye:eye.toArray(),aim:GAUGE_AIM,...detail(toward)}))
  const away=await observe(GAUGE_AWAY)
  const dot=toward.direction.reduce((s,a,i)=>s+a*away.direction[i],0)
  check(dot<-.5&&!matches(away.hit),'Actual deliberate look-away must miss gauge '+JSON.stringify(detail(away)))
  return {feet:stance,eye:eye.toArray(),target:GAUGE_TARGET,aim:GAUGE_AIM,awayAim:GAUGE_AWAY,
    toward:detail(toward),away:detail(away),firstHit:true,lookAwayRejected:true}
}
