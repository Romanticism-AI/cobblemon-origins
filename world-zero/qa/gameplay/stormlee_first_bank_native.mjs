import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {spawn,execFileSync} from 'node:child_process'
import {mkdtempSync,readFileSync,writeFileSync,rmSync} from 'node:fs'
import {createServer} from 'node:net'
import {tmpdir} from 'node:os'
import {join,dirname,resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
import mineflayer from 'mineflayer'
import {walkDryTrail} from './archive_hike.mjs'
import {protocolDiagnostics,transportCoverage} from './protocol_diagnostics.mjs'

const q=dirname(fileURLToPath(import.meta.url))
const [archive,overlay,jar,report,mode]=process.argv.slice(2)
assert.equal(mode,'--accept-eula-for-this-fixture')
const sha=bytes=>createHash('sha256').update(bytes).digest('hex')
assert.equal(sha(readFileSync(jar)),'e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb')
const world='ORIGINS-Private-Rehearsal'
const name='QAZapdos'
const temp=mkdtempSync(join(tmpdir(),'origins-stormlee-bank-proof-'))
const d=join(temp,'run')
const diagnostics=protocolDiagnostics(), pause=ms=>new Promise(r=>setTimeout(r,ms))
let server,exit,bot,log='',state,proof
const command=(v)=>server.stdin.write(v+'\n')
const waitUntil=async(f,label,ms=12000)=>{
 for(let i=0;i<ms;i+=50){ if(state)throw Error('native JVM stopped: '+label)
  const r=await f();if(r)return r;await pause(50)}
 throw Error(label+'\n'+log.slice(-3300))
}
const score=async(actor,obj)=>{
 const from=log.length
 command('scoreboard players get '+actor+' '+obj)
 const row=await waitUntil(()=>log.slice(from).split('\n').find(l=>l.includes(actor+' has ')&&l.includes('['+obj+']')),
                           'signed player score '+obj)
 return Number(row.split(actor+' has ')[1].split(' ')[0])
}
let count=0
async function confirmStance(actor,[x,y,z]){
 const label='QA_STORMLEE_BANK_GROUNDED_'+(++count)
 const from=log.length
 await waitUntil(async()=>{
  command(`execute in minecraft:overworld if entity @a[name=${actor},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.3,nbt={OnGround:1b}] run say ${label}`)
  await pause(50)
  return log.slice(from).includes('[Server] '+label)
 },'real server grounded witness '+label,5500)
}
try{
 const plan=join(temp,'route.json')
 execFileSync('python3',[join(q,'stormlee_first_bank_route.py'),resolve(archive),resolve(overlay),plan])
 const raw=readFileSync(plan)
 assert.equal(sha(raw),'40c402e1455d832f53993d9cfb849ab6e4929a1aa7c6a54a4340f63daf8f1709')
 const route=JSON.parse(raw)
 execFileSync('python3',[join(q,'prepare.py'),resolve(archive),d,'--server-jar',resolve(jar)])
 const region=join(d,world,'region','r.1.0.mca')
 assert.equal(sha(readFileSync(region)),route.originalRegion)
 const bank=execFileSync('unzip',['-p',resolve(overlay),'region/r.1.0.mca'],{maxBuffer:6000000})
 assert.equal(sha(bank),route.candidateRegion)
 writeFileSync(region,bank)
 const socket=createServer()
 await new Promise(r=>socket.listen(0,'127.0.0.1',r))
 const port=socket.address().port
 await new Promise(r=>socket.close(r))
 writeFileSync(join(d,'server.properties'),[
  'server-ip=127.0.0.1','server-port='+port,'online-mode=false','white-list=false','enforce-whitelist=false',
  'enforce-secure-profile=false','enable-command-block=false','enable-rcon=false','enable-query=false',
  'gamemode=adventure','force-gamemode=true','level-name='+world,'view-distance=5','simulation-distance=3','',
 ].join('\n'))
 writeFileSync(join(d,'eula.txt'),'eula=true\n',{flag:'wx'})
 server=spawn('java',['-Xms600m','-Xmx2300m','-jar','server.jar','nogui'],{cwd:d})
 exit=new Promise(r=>server.once('close',(code,signal)=>{state={code,signal};r(state)}))
 for(const s of [server.stdout,server.stderr])s.on('data',v=>log+=v)
 await waitUntil(()=>log.includes('Done ('),'native server ready',90000)
 bot=mineflayer.createBot({host:'127.0.0.1',port,username:name,auth:'offline',version:'1.21.1'})
 diagnostics.observe(bot._client)
 let clientError
 bot.on('error',e=>{clientError=e})
 await waitUntil(()=>bot.entity&&bot.inventory,'ordinary unprivileged test client joined',18000)
 for(const [key,v] of Object.entries({owz_realm:2,owpa_home:2,owzp_class:2,owzp_lv:1,owzp_xp:0}))
  command('scoreboard players set '+name+' '+key+' '+v)
 // The canonical test profile is staged. Only walking after one initial placement is counted.
 const profile=[2,2,2,1,0]
 for(const [i,objective] of ['owz_realm','owpa_home','owzp_class','owzp_lv','owzp_xp'].entries())
  assert.equal(await score(name,objective),profile[i])
 const inventory=()=>JSON.stringify([bot.experience.points,bot.inventory.slots.map(i=>i&&[i.name,i.count])])
 const before=inventory()
 const walk=await walkDryTrail({bot,realm:'zapdos',rows:route.cells,command,score,check:assert.ok,waitUntil,confirmStance,
   setupLabel:'exact old Stormlee rim anchor',settleTolerance:.22,expectedIdentity:{username:name,profile}})
 assert.ifError(clientError)
 assert.equal(walk.forcedCorrections,0)
 assert.equal(walk.outward.walkedEdges,55)
 assert.equal(walk.returned.walkedEdges,55)
 assert.equal(inventory(),before)
 const network=transportCoverage(diagnostics.snapshot())
 assert.equal(network.unexpectedPartialReads,0)
 proof={source:route.host,overlay:route.bank,candidateRegion:route.candidateRegion,routeSha256:sha(raw),
        scope:'Vanilla staged profile and one rim placement; actual old rim onto candidate bank and back',
        fullWalkFromSanctuary:false,microsoftAuthenticated:false,cobblemonLoaded:false,nativeGraphics:false,
        outward:walk.outward,returned:walk.returned,forcedCorrections:walk.forcedCorrections,
        inventoryXpAndProfileUnchanged:true,protocolDiagnostics:network}
}finally{
 try{
  bot?.quit()
  if(server){
   command('stop')
   const kill=setTimeout(()=>server.kill('SIGKILL'),45000)
   const status=await exit;clearTimeout(kill)
   assert.deepEqual(status,{code:0,signal:null})
   assert.ok(log.includes('All dimensions are saved'))
  }
  if(proof)writeFileSync(report,JSON.stringify({...proof,cleanStop:true},null,2)+'\n',{flag:'wx'})
 }finally{rmSync(temp,{recursive:true,force:true})}
}
