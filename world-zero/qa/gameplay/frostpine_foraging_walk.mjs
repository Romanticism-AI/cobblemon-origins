// Exact hosted native starter: ordinary sanctuary selection, a genuine
// Stillwing tool, a real three-hit harvest and the reciprocal walk home.
import { walkDryTrail } from './archive_hike.mjs'
const pause=ms=>new Promise(ok=>setTimeout(ok,ms))
const TOOL='custom_model_data'
const TIMBER=423211

export async function frostpineForagingWalk({bot,command,enable,score,check,waitUntil,confirmStance,plan}) {
  const actor=bot.username, tools=()=>bot.inventory.items().filter(i=>i.name==='wooden_axe')
  const timber=()=>bot.inventory.items().filter(i=>i.name==='stick'&&i.componentMap?.get(TOOL)?.data===TIMBER)
    .reduce((a,i)=>a+i.count,0)
  const stock=()=>bot.inventory.items().filter(i=>i.name==='stick').reduce((a,i)=>a+i.count,0)
  const wear=()=>score(actor,'owze_dur')
  check(actor==='QAArticuno'&&!tools().length&&!stock(),'fresh Articuno worker without tools or materials')
  await enable('origins_canonical_tool_issue:operator/arm')
  await enable('origins_canonical_frostpine:operator/arm')
  try {
    await pause(400) // ordinary sanctuary trigger becomes available on a game tick.
    bot.chat('/trigger owxt_tool set 1')
    await waitUntil(async()=>tools().length===1&&await wear()===12,'native issued axe')
    check(tools()[0].componentMap?.get(TOOL)?.data===423210,'exact issued model')
    await bot.equip(tools()[0],'hand')
    const via=await walkDryTrail({bot,command,score,check,waitUntil,confirmStance,
      realm:'articuno',rows:plan.route,setupPlacement:false,setupLabel:'native Stillwing sanctuary pad',
      atOutlook:async()=>{
        check(!stock()&&await wear()===12,'walk supplied no wood and cost no wear')
        const node=()=>Object.values(bot.entities).find(e=>e.name==='interaction'&&Math.hypot(e.position.x+1252.19,e.position.y-107,e.position.z+433.5)<.15)
        await waitUntil(node,'native rooted Upper Tree Bank node')
        for(let hit=1;hit<=3;hit++) {
          const target=node()
          check(target,'only the exact rooted interaction')
          await bot.lookAt(target.position.offset(0,.58,0),true)
          bot.attack(target)
          await waitUntil(async()=>await wear()===12-hit,'native harvest debit '+hit)
          if(hit<3) {
            check(!stock(),'partial harvest cannot pay Timber')
            await pause(375)
          }
        }
        await waitUntil(()=>timber()===1,'authentic Frostpine Timber delivered')
        check(stock()===1,'no other stick was delivered')
        return {rootedNode:'Upper Tree Bank',positiveNativeHits:3,authenticTimber:1}
      }})
    check(await wear()===9&&timber()===1,'home return retained the exact earned material and wear')
    return {...via,scope:'Stillwing Sanctuary to Upper Tree Bank harvest and back',
      noOperatorPlacement:true,returnedWithAuthenticTimber:1,woodenAxeUsesRemaining:9}
  } finally {
    await enable('origins_canonical_frostpine:operator/disarm')
    await enable('origins_canonical_tool_issue:operator/disarm')
  }
}
