#!/usr/bin/env node
import assert from 'node:assert/strict'
import {spawn,execFileSync} from 'node:child_process'
import {mkdtempSync,mkdirSync,readFileSync,writeFileSync,rmSync,existsSync,lstatSync,readdirSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
import {createInterface} from 'node:readline'
import {createServer} from 'node:net'
import {setTimeout as waitMs} from 'node:timers/promises'
import mineflayer from 'mineflayer'
import {WORLD,ARRIVAL,digest} from './arrival_wayfinding_preflight.mjs'
import {verifyWaterworks} from './waterworks_native.mjs'
import {emberwellPlinthTrial,verifyPlinthTread} from './emberwell_plinth_trial.mjs'
import {protocolDiagnostics,transportCoverage} from './protocol_diagnostics.mjs'
import {serialConsole} from './arrival_serial_console.mjs'
import {SOLO,SOLO_SHA,INERT_UNKNOWN,PACK_LIST_ENABLED,verifyEnabledNames,loadedScoreResponse,verifySoloObjectiveAbsent,ABSENT_SKINNING,verifySkinningHolderAbsent} from './arrival_wayfinding_inert_solo.mjs'

const args=process.argv.slice(2)
const dry=args.length===5&&args[4]==='--dry-only'
const authorized=args.length===7&&args[5]==='--run-disposable'&&args[6]==='--accept-eula-for-this-fixture'
assert.ok(dry||authorized,'usage: EXACT_DRY_TWELVE PLINTH_ZIP SIGNED_COURT_PROOF CODEC_LOG --dry-only | those four inputs + NEW_RECEIPT --run-disposable --accept-eula-for-this-fixture')
const [source,candidate,signed,codecs,output]=args
const exists=name=>{
  try {lstatSync(join(source,name));return true}
  catch(error){if(error.code==='ENOENT')return false;throw error}
}
const read=name=>{
  const target=join(source,name)
  assert.ok(lstatSync(target).isFile(),'exact staged regular file required: '+name)
  return readFileSync(target)
}
const list=name=>{
  const target=join(source,name)
  assert.ok(lstatSync(target).isDirectory(),'staged regular directory required: '+name)
  return readdirSync(target)
}
for(const name of ['eula.txt','logs','mods','versions','libraries','config',WORLD+'/playerdata',WORLD+'/session.lock'])
  assert.equal(exists(name),false,'refuse a dirty gameplay fixture')
const m=verifyWaterworks({selected:true,rootHash:read('source.sha256').toString().trim(),world:WORLD,exists,read,list})
assert.equal(m.packs[ARRIVAL],'872386680739b16559e9d842c11d1b74400a7dce45331df92d269098bb06c97b','stock Arrival only, no text replacement')
const plinthArgs=['-B',fileURLToPath(new URL('./emberwell_plinth_tread.py',import.meta.url)),source,candidate,signed,codecs]
const tread=JSON.parse(execFileSync('python3',plinthArgs,{encoding:'utf8'}))
verifyPlinthTread(tread)
assert.equal(m.regions['region/r.-2.1.mca'],tread.originalRegion)
const proof={terrainSha256:m.geometry,geometryOnlySha256:tread.geometryOnlySha256,exactVanillaPacks:18,
  priorRegionsUnchanged:41,geometryAdditions:45,changedRegion:tread.changedRegion,
  stockArrival:m.packs[ARRIVAL],hintCandidateMounted:false,nativeServerStarted:false,
  signedTreadEdges:tread.nativeEdges,officialCodecLogSha256:tread.pinnedOfficialCodecLog}
const bootstrap=JSON.parse(readFileSync(new URL('./arrival_wayfinding_bootstrap_gates.json',import.meta.url),'utf8'))
const gateAudit=JSON.parse(execFileSync('python3',['-B',fileURLToPath(new URL('./arrival_wayfinding_bootstrap_gate_audit.py',import.meta.url)),source],{encoding:'utf8'}))
assert.deepEqual(gateAudit.explicitZeroBootstrapGates.map(row=>[row.holder,row.objective]),bootstrap.initializedZero)
assert.deepEqual([gateAudit.exactAbsentHolder.holder,gateAudit.exactAbsentHolder.objective],bootstrap.intentionallyUninitializedHolder)
assert.equal(m.packs[SOLO],SOLO_SHA)
const soloStatic=JSON.parse(execFileSync('python3',['-B',fileURLToPath(new URL('./arrival_wayfinding_inert_solo.py',import.meta.url)),source],
  {encoding:'utf8'}))
assert.deepEqual(soloStatic,{soloSha256:SOLO_SHA,stockEnabled:true,emptyLoadAndTick:true,
  earlyReturnsBeforeWork:true,crossPackInitializer:false})

if(dry) {
  console.log(JSON.stringify({...proof,separateRunner:true,authorizedLaunch:false,inertSoloStatic:soloStatic,bootstrapGateAudit:{explicitZero:gateAudit.explicitZeroBootstrapGates.length,
      exactAbsentHolder:gateAudit.exactAbsentHolder}}))
  process.exit(0)
}
assert.equal(process.platform,'linux','isolated process check requires Linux')
const requireFreeSlot=()=>assert.ok(!execFileSync('ps',['-eo','comm='],{encoding:'utf8'}).split('\n').some(x=>x.trim()==='java'),
  'another Java process is active; no local game slot or test dynamically granted')
requireFreeSlot()
const path=resolve(output)
assert.ok(!existsSync(path),'never replace a receipt')
const root=mkdtempSync(join(tmpdir(),'origins-emberwell-plinth-disposable-'))
const place=(name,bytes)=>writeFileSync(join(root,name),bytes,{flag:'wx',mode:0o600})
const host='127.0.0.1', NS='origins_canonical_arrival'
const receipt={...proof,scope:'emberwell-plinth-stock-arrival-north-gate-only',runtime:'vanilla-java-1.21.1',transport:'disposable loopback offline',
  authenticatedPlayersVerified:false,cobblemonLoaded:false,checkpoints:{},passes:false}
const clients=new Set(), lines=[], packets=protocolDiagnostics()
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
  assert.ok(['Pos','Rotation','OnGround','SpawnX','SpawnY','SpawnZ','SpawnDimension','SpawnAngle','Inventory'].includes(key))
  const name=nameOf(actor), prefix=name+' has the following entity data: '
  const line=await query('data get entity '+name+' '+key,
    l=>l.includes(prefix)||l.endsWith('Found no elements matching '+key),'native NBT '+key)
  return line.includes(prefix)?line.split(prefix).at(-1):null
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
  assert.ok(actor.name==='QAArrivalR3'&&[1,30].includes(value)&&ack,'only ordinary Moltres admission requests')
  await timeout(async()=>await score(nameOf(actor),'owca_input')===0,'native idle arrival trigger')
  const start=lines.length, window=actor.messages.length
  actor.bot.chat('/trigger owca_input set '+value)
  await consoleLine(start,l=>l.endsWith('['+nameOf(actor)+': Triggered [owca_input] (set value to '+value+')]'),'ordinary accepted arrival input')
  await timeout(()=>actor.messages.slice(window).some(m=>m.includes(semantic)),'ordinary arrival semantic response')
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
  const changed='region/r.-2.1.mca'
  for(const [name,h] of Object.entries(m.regions)) if(name!==changed) copy(WORLD+'/'+name,h)
  const sealedPath=join(root,WORLD,changed)
  const staged=JSON.parse(execFileSync('python3',[...plinthArgs,'--extract',sealedPath],{encoding:'utf8'}))
  assert.deepEqual(staged,tread,'launched region/tread must match immutable dry witness')
  assert.equal(digest(readFileSync(sealedPath)),tread.changedRegion)
  for(const [name,h] of Object.entries(m.packs)) copy(WORLD+'/datapacks/'+name,h)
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
  receipt.geometryCandidateMounted=true
  completion=new Promise(ok=>java.once('close',(code,signal)=>{ended={code,signal};ok(ended)}))
  java.on('error',error=>{processError=error})
  java.stdin.on('error',error=>{if(!ended)processError=error})
  for(const stream of [java.stdout,java.stderr]) createInterface({input:stream}).on('line',line=>lines.push(line))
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
    const bot=a.bot=mineflayer.createBot({host,port,username:name,auth:'offline',version:'1.21.1',checkTimeoutInterval:30000})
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
  receipt.witness=await emberwellPlinthTrial({join:joinActor,quit,armArrival,disarmArrival:async()=>assert.equal(await fn('disarm'),true),
    setEntry:async()=>assert.equal(await fn('set_entry_spawn'),true),checkGates,wait:timeout,snapshot,home,request,settle,save,score,nbt,tread,
    readProtection:actor=>score(nameOf(actor),'owz_entry_safe')})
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
  try {final(receipt)}
  finally {if(!java||receipt.cleanStop)rmSync(root,{recursive:true,force:true})}
  if(!receipt.passes)process.exitCode=1
}
