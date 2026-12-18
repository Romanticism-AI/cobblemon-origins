import {walkDryTrail} from './archive_hike.mjs'
// Mineflayer blockAtCursor uses entity.height (body height), whereas lookAt
// and Minecraft anchored eyes use eyeHeight. Trace actual loaded blocks
// from the same standing eyes/orientation sent to the server.
function actualEyeHit(bot, observed) {
  const {position,eyeHeight}=bot.entity
  const yaw=observed ? Math.PI-observed[0]*Math.PI/180 : bot.entity.yaw
  const pitch=observed ? -observed[1]*Math.PI/180 : bot.entity.pitch
  const c=Math.cos(pitch)
  const direction=position.offset(-Math.sin(yaw)*c,Math.sin(pitch),-Math.cos(yaw)*c).minus(position)
  return bot.world.raycast(position.offset(0,eyeHeight,0),direction,12)
}
const NS='origins_outwash_survey:'
const key=p=>p.slice(0,3).join(',')
const court='-896,104,673'
const targets=new Map([
  ['-799,108,752',{name:'High Rim',target:[-806,111,757],mat:'blackstone',step:3,bit:'oows_high'}],
  ['-864,87,757',{name:'Split Weir',target:[-866,90,759],mat:'copper_block',step:2,bit:'oows_low'}]
])
const profile=['owz_realm','owpa_home','owzp_class','owzp_lv','owzp_xp','owpa_slot1','owzp_pt']
export async function outwashSurveyWalk(ctx) {
  let {bot}=ctx
  const {command,enable,score,check,waitUntil,rows,logIndex,consoleLine,rejoin}=ctx
  const name=bot.username
  const val=o=>score(name,o)
  const gate=()=>score('#armed','oows_ctl')
  const snapshot=async()=>({profile:await Promise.all(profile.map(val)),
    vanillaXP:bot.experience.points,items:bot.inventory.items().map(i=>[i.name,i.count]).sort()})
  const before=await snapshot(), readings=[]
  const courtGrounded=()=>bot.entity.position.distanceTo(bot.entity.position.offset(-895.5-bot.entity.position.x,104-bot.entity.position.y,673.5-bot.entity.position.z))<.27&&bot.entity.onGround
  let marker=0
  async function confirmStance(who,[x,y,z]) {
    const from=logIndex(), label='QA_OUTWASH_SURVEY_GROUNDED_'+(++marker)
    command(`execute if entity @a[name=${who},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.45,nbt={OnGround:1b}] run say ${label}`)
    await consoleLine(from,l=>l.endsWith('[Server] '+label),'server-grounded survey checkpoint',8000)
  }
  async function press(n,text) {
    let saw=false; const seen=[]
    const b=bot, hear=m=>{seen.push(String(m));if(String(m).toLowerCase().includes(text.toLowerCase())) saw=true}
    b.on('messagestr',hear)
    try {
      b.chat('/trigger oows_survey set '+n)
      await waitUntil(()=>saw,'native survey feedback: '+text,8500).catch(err=>{throw Error(err.message+'; received '+JSON.stringify(seen.slice(-8)),{cause:err})})
    } finally { b.off('messagestr',hear) }
  }
  const angular=(x,y)=>Math.abs(((x-y+540)%360+360)%360-180)
  async function rotation() {
    const start=logIndex()
    command('data get entity '+bot.username+' Rotation')
    const line=await consoleLine(start,l=>l.includes(bot.username+' has the following entity data: ['),'read-only server Rotation',4000)
    const result=line.match(/\[([-+\d.eE]+)f?,\s*([-+\d.eE]+)f?\]$/)
    check(result,'server rotation has numeric yaw and pitch: '+line)
    return result.slice(1).map(Number)
  }
  async function settleLook(p) {
    // Normal look task waits for protocol orientation interpolation. Verify
    // the actual server orientation before any public trigger is submitted.
    await bot.lookAt(p)
    const expected=[180-bot.entity.yaw*180/Math.PI,-bot.entity.pitch*180/Math.PI]
    return waitUntil(async()=>{
      const observed=await rotation()
      return angular(expected[0],observed[0])<.25&&Math.abs(expected[1]-observed[1])<.25 ? observed : null
    },'actual server look packet settled before the trigger',6500)
  }
  async function awaitFlag(o,v) { await waitUntil(async()=>await val(o)===v,'native survey '+o+' = '+v,12000) }
  check(JSON.stringify(before.profile.slice(0,6))==='[3,3,4,1,0,1]'&&await gate()===0,'ordinary admitted Moltres Mage, no injected scores, pack OFF')
  await waitUntil(courtGrounded,'original Emberwell arrival tile',12000)
  await press(1,'cannot trigger')
  check(!(await val('oows_age')),'OFF trigger cannot create a draft')
  await enable(NS+'operator/arm')
  try {
    await awaitFlag('oows_guide',1)
    await press(2,'Begin a draft at Emberwell Court first.')
    await press(1,'Split Weir: use the lower overflow tread')
    check((await val('oows_age'))>0,'native draft opted in')
    await press(4,'Record Split Weir before submitting.')
    await press(9,'Draft discarded.')
    check(!(await val('oows_age'))&&!(await val('oows_done')),'manual cancel clears draft only')
    await press(1,'Split Weir: use the lower overflow tread')
    check((await val('oows_age'))>0,'native draft before reconnect')
    bot=await rejoin(bot)
    await waitUntil(courtGrounded,'grounded old court after reconnect',15000)
    await waitUntil(async()=>!(await val('oows_age'))&&await val('oows_guide')===1,'logout makes prior draft stale',15000)
    await press(4,'There is no live survey draft')
    await press(1,'Split Weir: use the lower overflow tread')
    check((await val('oows_age'))>0,'new native draft')
    async function checkpoint(row) {
      const cue=targets.get(key(row));if(!cue)return
      const [x,y,z]=cue.target, p=()=>bot.entity.position
      const matches=b=>b?.name===cue.mat&&key(b.position.toArray())===key(cue.target)
      const awayRotation=await settleLook(p().offset(p().x-x-.5,1.62,p().z-z-.5))
      check(!matches(actualEyeHit(bot,awayRotation)),'native look-away misses '+cue.name)
      await press(cue.step,'face the real target block')
      check(!await val(cue.bit),'look-away refusal has no reading flag')
      check(bot.entity.onGround&&bot.entity.eyeHeight===1.62,'actual standing signed sightline')
      let aim=null,observed=null
      // Every probe is interior to the identical pinned target block.
      for(const [u,h,v] of [[.5,.5,.5],[.5,.78,.5],[.5,.24,.5],[.5,.5,.1],[.2,.78,.1],[.2,.78,.5]]) {
        const q=[x+u,y+h,z+v]
        const angles=await settleLook(p().offset(q[0]-p().x,q[1]-p().y,q[2]-p().z))
        if(matches(actualEyeHit(bot,angles))) {aim=q;observed=angles;break}
      }
      check(aim!==null,'client standing-eye first hit exact '+cue.name+' feet '+p().toArray()+' actual '+actualEyeHit(bot)?.position.toArray())
      await press(cue.step,cue.name+' recorded')
      await awaitFlag(cue.bit,1)
      await press(cue.step,'already in your draft')
      readings.push({name:cue.name,target:cue.target,aim,material:cue.mat,feet:p().toArray(),serverRotation:observed,awayServerRotation:awayRotation,
        wrongAngleRefused:true,duplicateRefused:true,firstHit:true})
      if(readings.length===1)await press(4,'Record Split Weir before submitting.')
      if(readings.length===2)await press(4,'Walk back and stand centered')
    }
    const walked=await walkDryTrail({...ctx,bot,realm:'moltres',rows:[...rows.back].reverse(),returnRows:[...rows.out].reverse(),
      setupPlacement:false,setupLabel:'ordinary selected Emberwell home; no test placement',settleTolerance:.22,
      confirmStance,checkpoints:new Set([court,'-879,104,673','-905,104,682','-847,99,701','-911,95,725',...targets.keys()]),
      atCheckpoint:checkpoint})
    check(readings.map(r=>r.name).join(',')==='High Rim,Split Weir'&&walked.forcedCorrections===0
      &&walked.outward.walkedEdges===520&&walked.returned.walkedEdges===316,'physical signed loop and high-first order')
    await press(4,'Outwash Maintenance Survey filed')
    await awaitFlag('oows_done',1)
    await press(4,'already logged')
    const after=await snapshot()
    check(JSON.stringify(before)===JSON.stringify(after),'no XP/item/progression changes')
    bot=await rejoin(bot)
    await waitUntil(courtGrounded,'court after filing and reconnect',15000)
    await awaitFlag('oows_guide',1)
    check(await val('oows_done')===1&&!(await val('oows_age')),'filed persistent with no running draft')
    await press(1,'already logged')
    return {bot,evidence:{order:readings.map(r=>r.name),readings,walked,before,after,normalMoltresAdmission:true,
      offDenied:true,noDraftDenied:true,incompleteDenied:true,cancelVerified:true,staleAfterReconnect:true,
      rejectedRemoteFiling:true,duplicateFileDenied:true,persistentFiledAfterReconnect:true,noXPItemsOrProgression:true}}
  } finally { await enable(NS+'operator/disarm') }
}
