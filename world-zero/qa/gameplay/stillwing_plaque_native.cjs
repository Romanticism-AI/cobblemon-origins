const assert=require('node:assert/strict')
const {spawn,execFileSync}=require('node:child_process')
const { mkdtempSync, writeFileSync, readFileSync, rmSync }=require('node:fs')
const { join,resolve }=require('node:path')
const { tmpdir }=require('node:os')
const { createServer }=require('node:net')
const {createHash}=require('node:crypto')
const mineflayer=require('mineflayer')

const [base,jar,pack,report,scope]=process.argv.slice(2)
assert.equal(scope,'--accept-eula-for-this-fixture')
const sha=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
const source=sha(base), plaque=sha(pack)
assert.equal(source,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
assert.equal(sha(jar),'e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb')
assert.equal(plaque,'5168a7e2fea90a866bf8dc6544a876b28034737c073b98e9a08308a8f3f27a1b')
const world='ORIGINS-Private-Rehearsal', region='38e6fa59c53dbeb7f860bb6b46997c17cf72fc5de69c6b4880d5725f33972b40'
const ns='origins_stillwing_lookout_private'
const marked='@e[type=minecraft:text_display,tag=origins.stillwing.lookout.court.v1]'
const unrelated='@e[type=minecraft:text_display,tag=qa.stillwing.neighbor]'
const name='QAPlaque'
const sleep=ms=>new Promise(r=>setTimeout(r,ms))
async function main(){
 const {protocolDiagnostics,transportCoverage}=await import('./protocol_diagnostics.mjs')
 const diagnostics=protocolDiagnostics(), portReservation=createServer()
 await new Promise(r=>portReservation.listen(0,'127.0.0.1',r))
 const port=portReservation.address().port
 await new Promise(r=>portReservation.close(r))
 const temp=mkdtempSync(join(tmpdir(),'origins-stillwing-plaque-')),dir=join(temp,'run')
 let java,exit,bot,log='',passed
 const wait=async(f,label,ms=12000)=>{
  for(let i=0;i<ms;i+=50){const result=f();if(result)return result;await sleep(50)}
  throw Error(label+'\n'+log.slice(-2300))
 }
 const command=s=>java.stdin.write(s+'\n')
 const said=async(condition,label)=>{
  const from=log.length
  command('execute in minecraft:overworld '+condition+' run say '+label)
  await wait(()=>log.slice(from).includes('[Server] '+label),label)
 }
 try{
  execFileSync('python3',[join(__dirname,'prepare.py'),resolve(base),dir,'--server-jar',resolve(jar)])
  assert.equal(sha(join(dir,world,'region','r.-3.-1.mca')),region,'exact original plaque wall region is required')
  writeFileSync(join(dir,world,'datapacks','Stillwing-Lookout-Court-Plaque-OFF.zip'),readFileSync(pack))
  writeFileSync(join(dir,'server.properties'),[
   'server-ip=127.0.0.1','server-port='+port,'online-mode=false','white-list=false','enforce-whitelist=false',
   'enforce-secure-profile=false','enable-command-block=false','enable-rcon=false','enable-query=false',
   'gamemode=adventure','force-gamemode=true','level-name='+world,'view-distance=5','simulation-distance=3','',
  ].join('\n'))
  writeFileSync(join(dir,'eula.txt'),'eula=true\n',{flag:'wx'})
  java=spawn('java',['-Xms600m','-Xmx2300m','-jar','server.jar','nogui'],{cwd:dir})
  exit=new Promise(r=>java.once('close',(code,signal)=>r({code,signal})))
  for(const s of [java.stdout,java.stderr])s.on('data',d=>log+=d)
  await wait(()=>log.includes('Done ('),'server started',90000)
  bot=mineflayer.createBot({host:'127.0.0.1',port,username:name,auth:'offline',version:'1.21.1'})
  diagnostics.observe(bot._client)
  let issue
  bot.on('error',e=>{issue=e})
  let plaquePacket=false
  bot._client.on('entity_metadata',m=>{
   if(JSON.stringify(m,(_,v)=>typeof v==='bigint'?String(v):v).includes('COURT >'))plaquePacket=true
  })
  await wait(()=>bot.entity,'ordinary non-operator present',20000)
  // One disclosed setup placement at the exact reverse eye position.
  command('tp '+name+' -1189.5 116 -485.5 180 0')
  await wait(()=>bot.entity.onGround&&Math.abs(bot.entity.position.x+1189.5)<.2&&Math.abs(bot.entity.position.z+485.5)<.2,'exact reverse stance')
  await said('if block -1190 117 -492 minecraft:polished_tuff if block -1190 117 -491 minecraft:air','QA_PLAQUE_ORIGINAL_FACE')
  await said('positioned -1189.5 117.32 -490.998 unless entity '+marked,'QA_PLAQUE_OFF')
  command('setblock -1190 117 -491 minecraft:stone')
  await said('if block -1190 117 -491 minecraft:stone','QA_PLAQUE_BLOCKED_FACE')
  command('function '+ns+':place')
  await said('positioned -1189.5 117.32 -490.998 unless entity '+marked,'QA_PLAQUE_REFUSED_BLOCKED_FACE')
  command('setblock -1190 117 -491 minecraft:air')
  await said('if block -1190 117 -491 minecraft:air','QA_PLAQUE_RESTORED_AIR')
  command('function '+ns+':place')
  await said('positioned -1189.5 117.32 -490.998 if entity '+marked,'QA_PLAQUE_PLACED')
  await wait(()=>plaquePacket,'ordinary client received native text-display metadata')
  command('function '+ns+':place')
  command('scoreboard objectives add qa_plq dummy')
  command('execute store result score #mount qa_plq if entity '+marked)
  await said('if score #mount qa_plq matches 1','QA_PLAQUE_PLACE_ONCE')
  command('summon minecraft:text_display -1187.5 117.32 -490.998 {Tags:["qa.stillwing.neighbor"],text:\'{"text":"Control"}\'}')
  await said('positioned -1189.5 117.32 -490.998 if entity '+unrelated,'QA_PLAQUE_UNRELATED_BEFORE')
  command('function '+ns+':remove')
  command('function '+ns+':remove')
  await said('positioned -1189.5 117.32 -490.998 unless entity '+marked+' if entity '+unrelated,'QA_PLAQUE_EXACT_REMOVAL')
  command('kill '+unrelated)
  await said('if block -1190 117 -492 minecraft:polished_tuff if block -1190 117 -491 minecraft:air','QA_PLAQUE_TERRAIN_PRESERVED')
  assert.ifError(issue)
  const transport=transportCoverage(diagnostics.snapshot())
  assert.equal(transport.unexpectedPartialReads,0)
  passed={sourceSha256:source,plaqueSha256:plaque,exactStillwingRegionSha256:region,
   scope:'disposable Vanilla; scripted mount, blocker, neighbor and player position; native text metadata observed',
   microsoftAuthenticated:false,cobblemonLoaded:false,nativePanelRendered:false,
   dormantOnLoad:true,blockedFaceRefused:true,exactTextDeliveredToClient:true,
   idempotentPlace:true,idempotentExactRemoval:true,unrelatedDisplayPreserved:true,terrainRestored:true,
   protocolDiagnostics:transport}
 }finally{
  try{
   bot?.quit()
   if(java){
    command('stop')
    const timer=setTimeout(()=>java.kill('SIGKILL'),45000)
    const status=await exit;clearTimeout(timer)
    assert.deepEqual(status,{code:0,signal:null})
    assert.ok(log.includes('All dimensions are saved'))
   }
   if(passed)writeFileSync(report,JSON.stringify({...passed,cleanStop:true,allDimensionsSaved:true},null,2)+'\n',{flag:'wx'})
  } finally {rmSync(temp,{recursive:true,force:true})}
 }
}
main().catch(err=>{console.error(err);process.exitCode=1})
