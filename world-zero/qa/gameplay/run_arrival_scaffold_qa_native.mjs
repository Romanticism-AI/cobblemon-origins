#!/usr/bin/env node
import assert from 'node:assert/strict'
import {spawn,execFileSync} from 'node:child_process'
import {mkdtempSync,mkdirSync,readFileSync,writeFileSync,rmSync,existsSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
import {createInterface} from 'node:readline'
import {createServer} from 'node:net'
import {setTimeout as waitMs} from 'node:timers/promises'
import mineflayer from 'mineflayer'
import {inspectArrivalInputs,WORLD,ARRIVAL,digest} from './arrival_wayfinding_preflight.mjs'
import {nativeScaffoldReturns} from './arrival_qa_scaffold_trial.mjs'
import {protocolDiagnostics,transportCoverage} from './protocol_diagnostics.mjs'
import {serialConsole} from './arrival_serial_console.mjs'
import {SOLO,SOLO_SHA,INERT_UNKNOWN,PACK_LIST_ENABLED,verifyEnabledNames,loadedScoreResponse,verifySoloObjectiveAbsent,ABSENT_SKINNING,verifySkinningHolderAbsent} from './arrival_wayfinding_inert_solo.mjs'

const args=process.argv.slice(2)
const selected=args[0]==='--living-guard-exact'
const living=selected?args.splice(0,2)[1]:null
const LIVING='80e03f553a8aa69e397b3f6e175590de228c1f5ac221234cd157ef26a1b525a4'
assert.ok(!selected||living,'private living guard requires explicit exact candidate path')
const dry=args.length===4&&args[3]==='--dry-only'
const authorized=args.length===6&&args[4]==='--run-disposable-qa-scaffold'&&args[5]==='--accept-eula-for-this-fixture'
assert.ok(dry||authorized,'usage: EXACT_DRY_TWELVE EXACT_4BEE EXACT_QA_OVERLAY --dry-only | EXACT_DRY_TWELVE EXACT_4BEE EXACT_QA_OVERLAY NEW_RECEIPT --run-disposable-qa-scaffold --accept-eula-for-this-fixture')
const [source,candidate,overlay,output]=args
const {m,read,receipt:proof}=inspectArrivalInputs(source,candidate)
if(selected){
  assert.equal(digest(readFileSync(living)),LIVING)
  execFileSync('python3',['-B',fileURLToPath(new URL('./audit_arrival_qa_living_guard.py',import.meta.url)),candidate,living])
}
const geometryHash='a3a6e15e999dba2ce3f8e6965e92231b6c221a261a99447db81a670c2f03da70'
const expected=Object.freeze({
  'region/r.-3.-1.mca':'ae923d623bcc5696873e73b7182015bdbf545f647d376caaf64434f9df32bb84',
  'region/r.1.0.mca':'16f1f4e786f83266193b5c2e58816f83e13ac6f18f4cfd62eadb52de2e9e9955',
  'region/r.-2.1.mca':'6dde83a474deaec70b518fc8eb2dcc103d40512fd65de446f266ad2ee1d39dea',
})
assert.equal(digest(readFileSync(overlay)),geometryHash,'exact distinct QA-only geometry required')
const extract=name=>execFileSync('python3',['-B','-c',
  'import sys,zipfile; sys.stdout.buffer.write(zipfile.ZipFile(sys.argv[1]).read(sys.argv[2]))',overlay,name],
  {maxBuffer:16_000_000})
const qaProof=JSON.parse(extract('geometry-receipt.json'))
assert.equal(qaProof.sourceGeometry,proof.terrainSha256)
assert.equal(qaProof.unchangedHistoricalRegionCount,39)
assert.equal(qaProof.noWorldMetadataOrPacks,true)
assert.equal(qaProof.neverDeploy,true)
assert.deepEqual(Object.keys(qaProof.regions).sort(),Object.keys(expected).sort())
for(const [n,h] of Object.entries(expected)) {
  assert.equal(qaProof.exactChanges[n].before,m.regions[n])
  assert.equal(qaProof.exactChanges[n].newStates,57)
  assert.equal(digest(extract(n)),h)
}
const survey=JSON.parse(execFileSync('python3',['-B',fileURLToPath(new URL('./arrival_natural_fall_survey.py',import.meta.url)),source],
  {encoding:'utf8'}))
assert.equal(survey.geometry,proof.terrainSha256)
assert.equal(survey.gameplayVerified,false)
const scaffolds=Object.fromEntries(Object.entries(survey.worlds).map(([r,v])=>{
  assert.equal(v.candidates.length,0);assert.equal(v.scaffold.length,1)
  return [r,v.scaffold[0]]
}))
const bootstrap=JSON.parse(readFileSync(new URL('./arrival_wayfinding_bootstrap_gates.json',import.meta.url),'utf8'))
const gateAudit=JSON.parse(execFileSync('python3',['-B',fileURLToPath(new URL('./arrival_wayfinding_bootstrap_gate_audit.py',import.meta.url)),source],{encoding:'utf8'}))
assert.deepEqual(gateAudit.explicitZeroBootstrapGates.map(row=>[row.holder,row.objective]),bootstrap.initializedZero)
assert.deepEqual([gateAudit.exactAbsentHolder.holder,gateAudit.exactAbsentHolder.objective],bootstrap.intentionallyUninitializedHolder)
assert.equal(gateAudit.exactAbsentHolder.hasNativeProducer,false)

assert.equal(m.packs[SOLO],SOLO_SHA)
const soloStatic=JSON.parse(execFileSync('python3',['-B',fileURLToPath(new URL('./arrival_wayfinding_inert_solo.py',import.meta.url)),source],
  {encoding:'utf8'}))
assert.deepEqual(soloStatic,{soloSha256:SOLO_SHA,stockEnabled:true,emptyLoadAndTick:true,
  earlyReturnsBeforeWork:true,crossPackInitializer:false})

if(dry) {
  console.log(JSON.stringify({...proof,separateRunner:true,authorizedLaunch:false,inertSoloStatic:soloStatic,qaOnlyGeometry:geometryHash,qaRegions:expected,signedScaffolds:Object.keys(scaffolds),...(selected?{privateArrivalLivingGuardSha256:LIVING}:{}),bootstrapGateAudit:{explicitZero:gateAudit.explicitZeroBootstrapGates.length,
      exactAbsentHolder:gateAudit.exactAbsentHolder}}))
  process.exit(0)
}
assert.equal(process.platform,'linux','isolated process check requires Linux')
const requireFreeSlot=()=>assert.ok(!execFileSync('ps',['-eo','comm='],{encoding:'utf8'}).split('\n').some(x=>x.trim()==='java'),
  'another Java process is active; no local game slot or test dynamically granted')
requireFreeSlot()
const path=resolve(output)
assert.ok(!existsSync(path),'never replace a receipt')
const root=mkdtempSync(join(tmpdir(),'origins-twelve-scaffold-qa-disposable-'))
const place=(name,bytes)=>writeFileSync(join(root,name),bytes,{flag:'wx',mode:0o600})
const host='127.0.0.1', NS='origins_canonical_arrival'
const receipt={...proof,scope:'twelve-only-disposable-physical-scaffold-respawn',qaOnly:true,qaOverlaySha256:geometryHash,runtime:'vanilla-java-1.21.1',transport:'disposable loopback offline',
  ...(selected?{privateArrivalLivingGuardSha256:LIVING}:{}),authenticatedPlayersVerified:false,cobblemonLoaded:false,checkpoints:{},passes:false}
const clients=new Set(), lines=[], packets=protocolDiagnostics(), nativeObservers=new Set()
let java, completion, ended, processError
const save=(key,value)=>{receipt.checkpoints[key]=value}
const final=(doc)=>writeFileSync(path,JSON.stringify(doc,null,2)+'\n',{flag:'wx',mode:0o600})
const timeout=async (predicate,label,ms=15000)=>{
  const end=Date.now()+ms
  do {
    if (processError) throw processError
    if (ended) throw Error('disposable JVM exited before '+label)
    const value=await predicate()
    if(value)return value
    await waitMs(50)
  } while(Date.now()<end)
  throw Error('Timeout: '+label)
}
const consoleLine=(start,f,label,ms)=>timeout(()=>lines.slice(start).find(f),label,ms)
const command=line=>java.stdin.write(line+'\n') // Only private fixed operations below.
const query=serialConsole({logIndex:()=>lines.length,send:command,observe:consoleLine})
const fn=async name=>{
  assert.ok(['preload','arm','disarm','set_entry_spawn'].includes(name))
  const result=await query('function '+NS+':operator/'+name,
    l=>l.includes('Function '+NS+':operator/'+name+' returned '),name)
  return result.endsWith(' returned 1')
}
const score=async(name,obj)=>{
  assert.match(name,/^[A-Za-z0-9_#]+$/);assert.match(obj,/^[a-z0-9_]+$/)
  const pattern=new RegExp(name+' has (-?\\d+) \\['+obj+'\\]$')
  const missing='Can\'t get value of '+obj+' for '+name+';'
  const line=await query('scoreboard players get '+name+' '+obj,l=>pattern.test(l)||l.includes(missing)||
    l.endsWith("Unknown scoreboard objective '"+obj+"'"),'score '+obj)
  return loadedScoreResponse(line,name,obj)
}
const nameOf=actor=>{
  assert.match(actor.name,/^QAArrival(?:Deny|R[1-3])$/);return actor.name
}
const nbt=async(actor,key)=>{
  assert.ok(['Pos','Health','DeathTime','Rotation','SpawnX','SpawnY','SpawnZ','SpawnDimension','SpawnAngle','Inventory'].includes(key))
  const name=nameOf(actor), prefix=name+' has the following entity data: '
  const line=await query('data get entity '+name+' '+key,
    l=>l.includes(prefix)||l.endsWith('Found no elements matching '+key),'native NBT '+key)
  return line.includes(prefix)?line.split(prefix).at(-1):null
}
const postFaultRead=async(actor)=>{
  const name=nameOf(actor)
  const get=async key=>{
    assert.ok(['Health','DeathTime','Pos','Rotation'].includes(key))
    const prefix=name+' has the following entity data: '
    const row=await query('data get entity '+name+' '+key,l=>l.includes(prefix),'read-only post-fault '+key,1500)
    return row.split(prefix).at(-1)
  }
  const hop=async objective=>{
    assert.ok(['owca_death','owz_entry_safe'].includes(objective))
    const row=await query('scoreboard players get '+name+' '+objective,l=>l.includes(name+' has ')&&
      l.endsWith('['+objective+']'),'read-only post-fault '+objective,1500)
    return Number(row.slice(row.indexOf(name+' has ')+name.length+5).split(' ')[0])
  }
  const health=numeric(await get('Health')), marker=await hop('owca_death'),
    protection=await hop('owz_entry_safe'), deathTime=Number((await get('DeathTime')).replace(/s$/,''))
  return {health,marker,protection,deathTime,pos:listNumbers(await get('Pos'),3),rotation:listNumbers(await get('Rotation'),2),
    timing:'serialized post-fault samples, not instantaneous'}
}
const numeric=text=>{
  assert.match(text,/^-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?[fd]?$/)
  return Number(text.replace(/[fd]$/,''))
}
const listNumbers=(text,size)=>{
  assert.match(text,/^\[[^\]]+\]$/)
  const parts=text.slice(1,-1).split(',').map(x=>numeric(x.trim()))
  assert.equal(parts.length,size)
  return parts
}
const xP=actor=>actor.bot.entity?.position
const dist=(p,coords)=>p?Math.hypot(p.x-coords[0],p.y-coords[1],p.z-coords[2]):Infinity
const settle=async actor=>{await waitMs(850);if(actor.error)throw actor.error}
const profileKeys=['owpa_home','owpa_slot1','owzp_class','owzp_lv','owzp_xp','owzp_pt','owze_dur','owxw_r1','owpa_gate']
const spawnProof=async actor=>({
  spawn:await Promise.all(['SpawnX','SpawnY','SpawnZ'].map(async k=>{const v=await nbt(actor,k);return v===null?null:numeric(v)})),
  angle:await nbt(actor,'SpawnAngle'),dimension:await nbt(actor,'SpawnDimension'),
})
const snapshot=async a=>({
  realm:await score(nameOf(a),'owz_realm'),death:await score(nameOf(a),'owca_death'),
  home:await spawnProof(a),
  invariant:{scores:await Promise.all(profileKeys.map(obj=>score(nameOf(a),obj))),inventory:await nbt(a,'Inventory')},
})
const home=async a=>{
  const native=await spawnProof(a)
  assert.notEqual(native.angle,null);assert.notEqual(native.dimension,null)
  return {native:{...native,angle:numeric(native.angle),dimension:JSON.parse(native.dimension),
      pos:listNumbers(await nbt(a,'Pos'),3),rotation:listNumbers(await nbt(a,'Rotation'),2)},
    client:{pos:[xP(a).x,xP(a).y,xP(a).z],rotation:[180-a.bot.entity.yaw*180/Math.PI,-a.bot.entity.pitch*180/Math.PI]}}
}
const checkGates=async on=>{
  for(const [holder,obj] of bootstrap.initializedZero) {
    const expected=holder==='#armed'&&obj==='owca_gate'&&on?1:0
    assert.equal(await score(holder,obj),expected,'loaded bootstrap gate missing or not in exact state: '+holder+' '+obj)
  }
  const row=await query('scoreboard players get #skinning owrp_gate',l=>l.endsWith(ABSENT_SKINNING)||
    /#skinning has -?\d+ \[owrp_gate\]$/.test(l)||l.endsWith("Unknown scoreboard objective 'owrp_gate'"),
    'exact unregistered Skinning holder only')
  verifySkinningHolderAbsent(row)
  save(on?'gatesWithArrivalOnly':'gatesOff',{
    explicitZero:bootstrap.initializedZero.length-(on?1:0),arrivalArmed:on,exactSkinningHolderAbsent:true})
}
const armArrival=async()=>{
  await checkGates(false)
  assert.equal(clients.size,0)
  assert.equal(await fn('preload'),true)
  await timeout(()=>fn('arm'),'exact pads begin loaded under canonical tickets',9000)
}
const quit=async actor=>{
  const start=lines.length
  actor.bot.quit()
  await consoleLine(start,l=>l.includes(nameOf(actor)+' left the game'),'ordinary disconnect')
  clients.delete(actor)
}
const request=async(actor,value,ack,semantic)=>{
  assert.ok([1,10,20,30].includes(value)&&ack)
  await timeout(async()=>await score(nameOf(actor),'owca_input')===0,'native idle arrival trigger')
  const start=lines.length, window=actor.messages.length
  actor.bot.chat('/trigger owca_input set '+value)
  await consoleLine(start,l=>l.endsWith('['+nameOf(actor)+': Triggered [owca_input] (set value to '+value+')]'),'ordinary accepted arrival input')
  await timeout(()=>actor.messages.slice(window).some(m=>m.includes(semantic)),'ordinary arrival semantic response')
}
const withNativeLog=(actor,record)=>{
  const name=nameOf(actor)
  const f=l=>{if(l.endsWith(name+' fell from a high place')||l.endsWith(name+' hit the ground too hard'))record(l)}
  nativeObservers.add(f);return ()=>nativeObservers.delete(f)
}
const routeLogIndex=new Map()
const markStart=actor=>routeLogIndex.set(nameOf(actor),lines.length)
const noWarnings=actor=>{
  const name=nameOf(actor)
  assert.ok(!lines.slice(routeLogIndex.get(name)).some(l=>l.includes(name+' moved too quickly!')||
    l.includes(name+' moved wrongly!')), 'native movement warning during ordinary route')
}
const checkRules=async()=>{
  for(const [rule,normal] of [['fallDamage','true'],['doImmediateRespawn','false']]) {
    const reply=await query('gamerule '+rule,l=>l.includes('Gamerule '+rule+' is currently set to:'),'stock native '+rule)
    assert.ok(reply.endsWith(': '+normal),'no gameplay-rule surgery')
  }
}
const noneOfEffects=async actor=>{
  const name=nameOf(actor), marker='QA_NO_HOME_FALL_EFFECTS_'+name
  await query('execute unless data entity '+name+' active_effects[{}] run say '+marker,
    l=>l.endsWith('[Server] '+marker),'exact native no active effects, including Resistance and Slow Falling')
}
const confirmFloorDeath=async(actor,[x,y,z])=>{
  const name=nameOf(actor)
  await consoleLine(routeLogIndex.get(name),
    l=>l.endsWith(name+' fell from a high place')||l.endsWith(name+' hit the ground too hard'),
    'native stock fall death message')
  const air='QA_UNEXPECTED_AIR_LANDING_'+name
  await query('execute in minecraft:overworld unless block '+[x,y-1,z].join(' ')+' minecraft:air run say SOLID_'+air,
    l=>l.endsWith('[Server] SOLID_'+air),'native non-air floor inside exact read-only landing footprint')
}

let success=false
try {
  // Copy only verified inputs, not the source directory, runtime state or server.properties.
  for(const dir of [WORLD,WORLD+'/region',WORLD+'/datapacks']) mkdirSync(join(root,dir),{mode:0o700})
  const copy=(name,hash)=>{
    const bytes=read(name)
    assert.equal(digest(bytes),hash)
    place(name,bytes)
  }
  for(const [name,h] of Object.entries(m.regions)) {
    if(!Object.hasOwn(expected,name))copy(WORLD+'/'+name,h)
    else {
      const b=extract(name)
      assert.equal(digest(b),expected[name])
      place(WORLD+'/'+name,b)
    }
  }
  for(const [name,h] of Object.entries(m.packs)) {
    if(name!==ARRIVAL) copy(WORLD+'/datapacks/'+name,h)
    else {
      const bytes=readFileSync(selected?living:candidate)
      assert.equal(digest(bytes),selected?LIVING:proof.textOnlyCandidateSha256)
      place(WORLD+'/datapacks/'+name,bytes)
    }
  }
  copy(WORLD+'/level.dat','e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0')
  copy('server.jar','e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb')
  const socket=createServer()
  await new Promise((ok,fail)=>socket.once('error',fail).listen(0,host,ok))
  const port=socket.address().port
  await new Promise((ok,fail)=>socket.close(err=>err?fail(err):ok()))
  const settings={'server-ip':host,'server-port':port,'online-mode':false,'white-list':false,'enforce-whitelist':false,
    'enforce-secure-profile':false,'enable-command-block':false,'enable-rcon':false,'enable-query':false,'gamemode':'adventure',
    'force-gamemode':true,'level-name':WORLD,'max-players':3,'view-distance':5,'simulation-distance':3}
  place('server.properties',Object.entries(settings).map(([k,v])=>k+'='+v).join('\n')+'\n')
  requireFreeSlot()
  place('eula.txt','eula=true\n')
  java=spawn('java',['-Xms600m','-Xmx2300m','-jar','server.jar','nogui'],{cwd:root,stdio:['pipe','pipe','pipe']})
  receipt.nativeServerStarted=true
  receipt.candidateMounted=true
  completion=new Promise(ok=>java.once('close',(code,signal)=>{ended={code,signal};ok(ended)}))
  java.on('error',error=>{processError=error})
  java.stdin.on('error',error=>{if(!ended)processError=error})
  for(const stream of [java.stdout,java.stderr]) createInterface({input:stream}).on('line',line=>{lines.push(line);for(const f of nativeObservers)f(line)})
  await consoleLine(0,l=>l.includes('Done (')&&l.includes('For help'),'exact disposable server ready',75000)
  assert.ok(!lines.some(l=>l.includes('Failed to load function')))
  const enabled=await query('datapack list enabled',l=>PACK_LIST_ENABLED.test(l),'actual native enabled-pack list')
  verifyEnabledNames(enabled,Object.keys(m.packs))
  // Exactly this case is expected to be Unknown. Ordinary score() always
  // throws for unknown objectives, even if the calling gate would want 0.
  const inert=await query('scoreboard players get #armed osa_state',l=>l.endsWith(INERT_UNKNOWN)||/\[osa_state\]$/.test(l)||
    l.includes("Can't get value of osa_state for #armed;"),'exact inert Solo objective witness')
  verifySoloObjectiveAbsent(inert)
  save('inertSolo',{...soloStatic,exactNativeEnabledList:true,osaStateNativelyAbsent:true})

  const joinActor=async(name,coords)=>{
    const a={name,messages:[],error:null,spawned:false};nameOf(a)
    const bot=a.bot=mineflayer.createBot({host,port,username:name,auth:'offline',version:'1.21.1',respawn:false,checkTimeoutInterval:30000})
    clients.add(a)
    packets.observe(bot._client)
    bot.on('messagestr',line=>a.messages.push(String(line)))
    bot.on('error',error=>{a.error=error})
    bot.on('kicked',reason=>{a.error=Error('ordinary protocol test client rejected: '+reason)})
    bot.once('spawn',()=>{a.spawned=true})
    await timeout(()=>{
      if(a.error)throw a.error
      return a.spawned&&dist(xP(a),coords)<.35
    },'actual native arrival/rejoin location')
    assert.equal(bot.game.gameMode,'adventure')
    return a
  }
  receipt.witness=await nativeScaffoldReturns({join:joinActor,quit,armArrival,disarmArrival:async()=>assert.equal(await fn('disarm'),true),
    setEntry:async()=>assert.equal(await fn('set_entry_spawn'),true),checkGates,wait:timeout,snapshot,home,request,settle,save,
    readProtection:actor=>score(nameOf(actor),'owz_entry_safe'), markStart,noWarnings,withNativeLog,postFaultRead,
    readHealth:async actor=>numeric(await nbt(actor,'Health')),readDeath:actor=>score(nameOf(actor),'owca_death'),
    position:async actor=>listNumbers(await nbt(actor,'Pos'),3),checkRules,noneOfEffects,confirmFloorDeath,
    scaffolds})
  success=true
} catch(error) {
  receipt.error=String(error)
  console.error(error)
  console.error(lines.slice(-40).join('\n'))
} finally {
  for(const a of clients)a.bot.quit()
  if(java) {
    const mark=lines.length
    const requested=!ended&&!processError
    if(requested)command('stop')
    let deadlineElapsed=false
    const deadline=setTimeout(()=>{deadlineElapsed=true;java.kill('SIGKILL')},25000)
    const result=await completion
    clearTimeout(deadline)
    const allDimensionsSaved=lines.slice(mark).some(l=>l.includes('All dimensions are saved'))
    receipt.shutdown={...result,requested,deadlineElapsed,allDimensionsSaved}
    receipt.cleanStop=requested&&result.code===0&&!deadlineElapsed&&allDimensionsSaved
  } else receipt.cleanStop=false
  receipt.protocol=transportCoverage(packets.snapshot())
  receipt.passes=success&&receipt.cleanStop&&receipt.protocol.unexpectedPartialReads===0
  // Always delete the staging path, even after a failed proof or unclean game
  // shutdown. The process exit was awaited; raw evidence remains outside it.
  try {
    rmSync(root,{recursive:true,force:true})
    receipt.disposableWorldRemoved=!existsSync(root)
  } catch(error) {
    receipt.cleanupError=String(error)
    receipt.disposableWorldRemoved=false
  }
  receipt.passes=receipt.passes&&receipt.disposableWorldRemoved
  final(receipt)
  if(!receipt.passes)process.exitCode=1
}
