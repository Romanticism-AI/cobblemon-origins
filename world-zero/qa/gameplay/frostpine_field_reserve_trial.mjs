import {professionTalent} from './profession_talent.mjs'

const N='origins_private_frostpine_reserve'
const FIELD=[-1253.5,105,-439.5]
const FACES=[
  ['shoulder',[-1252.5,107,-433.5],[-1252.19,107,-433.5]],
  ['kettle',[-1293.5,102,-420.5],[-1293.5,102,-420.19]],
  ['outwash',[-1250.5,101,-376.5],[-1250.19,101,-376.5]],
]
const sleep=ms=>new Promise(r=>setTimeout(r,ms))
const model=i=>i?.componentMap?.get('custom_model_data')?.data
const timber=i=>i?.name==='stick'&&model(i)===423211&&i.componentMap?.get('custom_data')?.data?.value?.stillwing?.value?.timber?.value===1
const grade=i=>i.componentMap?.get('custom_data')?.data?.value?.stillwing?.value?.quality?.value
const near=(p,v)=>p&&Math.hypot(p.x-v[0],p.y-v[1],p.z-v[2])<.18

export async function frostpineFieldReserve({client,home,command,enable,score,check,waitUntil,confirmStance}) {
  const {bot}=client, user=bot.username
  const read=o=>score(user,o)
  const amount=(items=bot.inventory.items())=>items.filter(timber).reduce((n,i)=>n+i.count,0)
  const q1=()=>amount(bot.inventory.items().filter(i=>timber(i)&&grade(i)===1))
  const state=async()=>await read('owxfr_state')??0
  const wear=()=>read('owze_dur')
  const progression=()=>Promise.all(['owzp_lv','owzp_xp','owzp_pt','owxw_r1','owz_realm','owze_lvl'].map(read))
  const place=async position=>{
    command('tp '+user+' '+position.join(' '))
    await waitUntil(()=>bot.entity.onGround&&near(bot.entity.position,position),'actual grounded reserve waypoint')
    await confirmStance(user,position)
    await sleep(350)
  }
  const order=async(n,wanted)=>{
    const seen=[]
    const listener=m=>seen.push(String(m))
    bot.on('messagestr',listener)
    try {
      bot.chat('/trigger owxfr_order set '+n)
      await waitUntil(()=>seen.some(m=>m.includes(wanted)),wanted)
    } finally {bot.off('messagestr',listener)}
    await sleep(250)
  }
  check(await score('#armed','owxfr_gate')===0,'initial reserve gate OFF')
  const service=await professionTalent({bot,command,enable,score,check,waitUntil,
    capacityControl:false,talentControl:false})
  check(service.paidService&&await wear()===12&&amount()===1&&await state()===0,'legitimate paid first service')
  const baseline=JSON.stringify(await progression())
  await enable(N+':operator/arm')
  async function harvest(face,n) {
    const [key,feet,position]=face
    await place(feet)
    await waitUntil(async()=>await score('#ft_'+key,'owxft_due')===0,'naturally renewed rooted cut',65000)
    const mark=()=>Object.values(bot.entities).find(e=>e.name==='interaction'&&near(e.position,position))
    await waitUntil(mark,'real foreground resource proxy')
    const before=await wear(), previous=q1()
    for(let i=1;i<=3;i++){
      const marker=mark()
      check(marker,'exact root still observed')
      await bot.lookAt(marker.position.offset(0,.58,0),true)
      bot.attack(marker)
      await waitUntil(async()=>await wear()===before-i,'native accepted hit '+i+' at '+key)
      if(i<3)await sleep(1150) // deliberately slower than the 8–14 tick grade bonus, within the 100-tick lease.
    }
    await waitUntil(()=>q1()===previous+1&&amount()===n,'new authentic Q1 Frostpine Timber')
  }
  try {
    await place(home)
    await order(1,'Frostpine Field Reserve: after your first service')
    await order(2,'nothing spent')
    check(amount()===1&&await state()===0&&await wear()===12,'short stock is preserved')
    await harvest(FACES[0],2)
    await harvest(FACES[1],3)
    await place(FIELD)
    await order(2,'only at the Stillwing workbench')
    check(amount()===3&&await state()===0,'wrong venue pays nothing')
    await place(home)
    await order(2,'One Q1 Timber paid')
    check(amount()===2&&await state()===1&&await wear()===6,'one native Q1 prepaid, no early wear change')
    await order(2,'already funded or used')
    await order(3,'Draw at the Upper Tree Bank trail turnout')
    check(amount()===2&&await state()===1&&await wear()===6,'replay and wrong claim venue preserve reserve')
    await place(FIELD)
    await order(3,'reserve retained')
    check(amount()===2&&await state()===1&&await wear()===6,'healthy axe does not consume reserve')
    await harvest(FACES[2],3)
    await place(FIELD)
    await order(3,'three working blows restored')
    check(amount()===3&&await state()===2&&await wear()===6,'one funded 3→6 draw')
    await order(3,'No funded reserve remains')
    await place(home)
    await order(2,'already funded or used')
    check(amount()===3&&await state()===2&&await wear()===6,'one-time deposit/claim replay denied')
    check(JSON.stringify(await progression())===baseline,'no new XP, rank, class or realm receipts')
    return {paidService:service.paidService,organicQ1Collected:3,inventoryDebitedQ1:1,
      recruitedReserve:true,wearAtDraw:[3,6],shortAndWrongVenuePreserved:true,healthyPreserved:true,
      replayDenied:true,unchangedProgression:true,operatorWaypointSetup:true}
  } finally {
    await enable(N+':operator/disarm')
    check(await score('#armed','owxfr_gate')===0,'disarmed private field reserve')
  }
}
