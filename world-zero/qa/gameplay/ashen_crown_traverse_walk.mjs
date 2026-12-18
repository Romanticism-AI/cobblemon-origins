import {createHash} from 'node:crypto'
import {walkDryTrail} from './archive_hike.mjs'

const NS='origins_crown_traverse:'
const reader=[129,162,2126], vault=[158,164,2140], egg=[193,161,2142], exit=[105,165,2160]
const calcite=[131,161,2128], rib=[160,172,2140]
const key=p=>p.slice(0,3).join(',')
const center=([x,y,z])=>[x+.5,y,z+.5]

export function verifyCrownTraverseTread(read,check) {
  const raw=read('Ashen-Crown-Traverse-Tread.json')
  check(createHash('sha256').update(raw).digest('hex')==='0aabadf89be8253fe2d217e61943bbf9a18708115c718082b9794785b068553a',
    'exact Ashen Crown native tread and distinct rim')
  const {out,back}=JSON.parse(raw)
  check(out.length===38&&back.length===143&&key(out[0])===key(vault)&&key(out.at(-1))===key(egg)
    &&key(back[0])===key(egg)&&key(back.at(-1))===key(exit),'exact Vault, Observatory and original rim mouth')
  return {out,back}
}

export async function crownTraverse(ctx) {
  const {holder,runner,command,enable,score,check,waitUntil,confirmStance,rows:{out,back}}=ctx
  const pair=[holder,runner]
  const obj=['owz_realm','owpa_home','owzp_class','owzp_lv','owzp_xp','owzp_pt','owsuv_step','owxw_r3']
  const snapshot=()=>Promise.all(pair.map(b=>Promise.all(obj.map(o=>score(b.username,o)))))
  const authority=()=>Promise.all([score('#armed','ocs_ctl'),score('#survey','owsuv_gate'),
    ...pair.flatMap(b=>['ocs_nonce','ocs_stage','ocs_seen'].map(o=>score(b.username,o)))])
  const before=await snapshot(),authBefore=await authority()
  check(JSON.stringify(before)===JSON.stringify([[3,3,4,10,45,9,7,4],[3,3,4,10,45,9,7,4]])
    &&authBefore.every(v=>v===0||v===null),'two legitimately earned L10 Moltres Mages; no active dungeon or survey authority')
  const phase=()=>score('#phase','owct_ctl')
  const global=k=>score('#'+k,'owct_ctl')
  const role=b=>score(b.username,'owct_role')
  const near=(b,[x,y,z])=>Math.hypot(b.entity.position.x-x,b.entity.position.y-y,b.entity.position.z-z)<.24&&b.entity.onGround
  async function place(b,p) {
    const q=center(p)
    command(`tp ${b.username} ${q.join(' ')}`)
    await waitUntil(()=>near(b,q),'declared isolated placement and grounded stance '+b.username,18000)
    await confirmStance(b.username,q)
  }
  async function look(b,target,material) {
    const p=b.entity.position,[x,y,z]=target
    const match=h=>h?.name===material&&key(h.position.toArray())===key(target)
    for(const offset of [[.5,.5,.5],[.5,.82,.5],[.82,.5,.82],[.18,.5,.18]]) {
      await b.lookAt(p.offset(x+offset[0]-p.x,y+offset[1]-p.y,z+offset[2]-p.z),true)
      if(match(b.blockAtCursor(12))) return
    }
    throw Error('Native Crown camera did not reach first exact '+material+' at '+target+
      ' feet='+p.toArray()+' first='+b.blockAtCursor(12)?.position.toArray())
  }
  async function away(b,target) {
    const p=b.entity.position
    await b.lookAt(p.offset(p.x-target[0]-.5,1.62,p.z-target[2]-.5),true)
    const hit=b.blockAtCursor(12)
    check(!hit||key(hit.position.toArray())!==key(target),'actual look-away misses expected bearing')
  }
  async function press(b,n,message) {
    let seen=false
    const hear=s=>{if(String(s).includes(message))seen=true}
    if(message) b.on('messagestr',hear)
    try {
      b.chat('/trigger owct_input set '+n)
      if(message) await waitUntil(()=>seen,'real public trigger feedback '+message,7000)
    } finally { if(message)b.off('messagestr',hear) }
  }
  check(await global('armed')===0,'overlay loaded OFF')
  await place(holder,reader);await place(runner,vault)
  await enable(NS+'operator/arm')
  try {
    await waitUntil(async()=>await global('armed')===1&&
      await score(holder.username,'owct_guide')===1&&await score(runner.username,'owct_guide')===1,
      'both rightful participants saw the native guide and had their public trigger enabled',9000)
    await away(holder,calcite)
    await press(holder,1,'aim downward')
    check(await phase()===0&&!(await role(holder)),'wrong actual angle cannot establish a lease')
    await look(holder,calcite,'calcite')
    await press(holder,1,'Bearing open')
    await waitUntil(async()=>await phase()===1&&await global('held')===1,'live held native ray')
    await press(holder,2)
    await waitUntil(async()=>await score(holder.username,'owct_input')===0,'same-player trigger consumed')
    check(await phase()===1&&await role(holder)===1&&!(await role(runner)),'one person cannot fill both roles')
    await look(runner,rib,'blackstone')
    await press(runner,2,'Bearing carried')
    await waitUntil(async()=>await phase()===2&&await role(runner)===2,'ordinary second player captures lease')
    const firstNonce=await global('serial')
    await away(holder,calcite)
    await waitUntil(async()=>await phase()===0&&!(await role(runner))&&!(await role(holder)),
      'observer lapse cancels both roles without rewards',6500)
    await press(runner,3)
    await waitUntil(async()=>await score(runner.username,'owct_input')===0,'post-lapse replay trigger consumed')
    check(await phase()===0&&!(await role(runner)),'stale runner cannot finish after lapse')
    await look(holder,calcite,'calcite')
    await press(holder,1,'Bearing open')
    await waitUntil(async()=>await global('held')===1,'fresh live bearing')
    await look(runner,rib,'blackstone')
    await press(runner,2,'Bearing carried')
    check((await global('serial'))>firstNonce&&await role(holder)===1&&await role(runner)===2,'fresh distinct lease')
    const walked=await walkDryTrail({...ctx,bot:runner,realm:'moltres',expectedIdentity:{
      username:runner.username,profile:[3,3,4,10,45]},rows:out,returnRows:back,setupPlacement:false,
      settleTolerance:.22,setupLabel:'Feather Vault predeclared runner stance',
      checkpoints:new Set([key(vault),key(egg),key(exit)]),
      atOutlook:async()=>{
        check(await phase()===2&&await global('held')===1&&near(holder,center(reader)),
          'observer held actual sightline throughout the separate runner traversal')
        await press(runner,3,'Traverse noted.')
        await waitUntil(async()=>await phase()===0&&!(await role(holder))&&!(await role(runner)),
          'private completion reset does not retain ticket')
        return {privateAcknowledgement:true}
      }})
    check(walked.setupTeleport===null&&walked.forcedCorrections===0&&walked.outward.walkedEdges===37
      &&walked.returned.walkedEdges===142,'ordinary Vault→Observatory→independent old rim mouth')
    const after=await snapshot()
    check(JSON.stringify(after)===JSON.stringify(before)&&JSON.stringify(await authority())===JSON.stringify(authBefore),
      'no XP, levels, recognition, class or dungeon authority changes')
    return {twoEarnedL10:true,onePersonCannotFillTwoRoles:true,wrongBearingDenied:true,observerLapseReleasedBoth:true,
      staleFinishDenied:true,freshNonce:true,setupPositions:{holder:reader,runner:vault},walked,before,after,authBefore}
  } finally { await enable(NS+'operator/disarm') }
}
