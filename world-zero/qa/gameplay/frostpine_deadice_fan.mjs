import {walkDryTrail} from './archive_hike.mjs'

const start=[-1292,96,-323], end=[-1271,98,-323], outlook=[-1326,106,-267]
const erratic=[-1321,110,-268], crown=[-1341,114,-268]
const eq=(a,b)=>b.every((n,i)=>a[i]===n)
const states='minecraft:spruce_leaves[persistent=true,waterlogged=false]'

export async function frostpineDeadice(ctx) {
  const {bot,command,check,waitUntil,consoleLine,logIndex,plan}=ctx
  const [west,east]=plan
  for(const [path,count,from] of [[west,95,start],[east,146,end]]) {
    check(path.length===count&&eq(path[0],from)&&eq(path.at(-1),outlook),'reviewed Dead-ice Fan trail match')
    for(let i=1;i<count;i++) {
      const [x,y,z]=path[i],[a,b,c]=path[i-1]
      check(Math.abs(x-a)+Math.abs(z-c)===1&&Math.abs(y-b)<=1,'adjacent, dry mapped tread')
    }
  }
  async function observe(cmd,match,label) {
    const from=logIndex()
    command(cmd)
    return consoleLine(from,match,label,7500)
  }
  const gametime=async()=>Number((await observe('time query gametime',
    l=>/The time is \d+/.test(l),'native gametime')).match(/The time is (\d+)/)[1])
  async function atOutlook() {
    const p=()=>bot.entity.position
    const hit=b=>b?.name==='calcite'&&eq(b.position.toArray(),erratic)
    const [x,y,z]=erratic
    await bot.lookAt(p().offset(x+.5-p().x,y+.5-p().y,z+.5-p().z),true)
    check(hit(bot.blockAtCursor(8)),'natural sightline hits glacial erratic first')
    await bot.lookAt(p().offset(p().x-x-.5,1.62,p().z-z-.5),true)
    check(!hit(bot.blockAtCursor(8)),'look-away misses glacial erratic')
    async function witness(label) {
      await observe(`execute if block ${crown.join(' ')} ${states} run say ${label}`,
        l=>l.endsWith('[Server] '+label),'native persistent canopy witness')
    }
    await witness('QA_FAN_LEAF_FIRST')
    const tick=await gametime()
    await waitUntil(async()=>await gametime()>=tick+80,'canopy loaded with player through game ticks',20000)
    await witness('QA_FAN_LEAF_LATER')
    return {erratic,firstHit:true,lookAwayRejected:true,persistentDryCrownCell:crown,elapsedGameTicks:(await gametime())-tick}
  }
  const {scope,fullArchiveToSanctuaryVerified,...trail}=await walkDryTrail({...ctx,
    rows:west,returnRows:[...east].reverse(),realm:'articuno',setupLabel:'old west Outwash Shelf seam',atOutlook})
  return {scope:'Old west Outwash Shelf to the fan outlook and back via its separate east seam',...trail}
}
