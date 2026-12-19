// A scoped replay, not a server setup utility. Never writes EULA or authentication settings.
const a=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path')
const {createHash}=require('node:crypto'), {spawn}=require('node:child_process')
const [mfPath,dir,archive,out]=process.argv.slice(2)
const mf=require(mfPath)
function digest(file){return createHash('sha256').update(fs.readFileSync(file)).digest('hex')}
a.equal(digest(archive),'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6','exact disposable archive required')
a.equal(fs.readFileSync(path.join(dir,'source.sha256'),'utf8').trim(),digest(archive),'staged exact archive required')
const overlayDigest=digest(path.join(dir,'ORIGINS-Private-Rehearsal','datapacks','ORIGINS-Canonical-Room-Authority-OFF.zip'))
a.equal(overlayDigest,'316ec9ba0f61e5abec6d7695375afad4d6bed1c12af27785064cae30f9d61837')
a.equal(digest(path.join(dir,'server.jar')),'e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb','exact Vanilla jar required')
a.match(fs.readFileSync(path.join(dir,'eula.txt'),'utf8'),/^eula=true[ \t]*$/m,'existing scoped acceptance required')
const properties=fs.readFileSync(path.join(dir,'server.properties'),'utf8')
a.match(properties,/^server-ip=127\.0\.0\.1$/m)
a.match(properties,/^online-mode=false$/m)
a.match(properties,/^level-name=ORIGINS-Private-Rehearsal$/m)
const port=Number(properties.match(/^server-port=(\d+)$/m)?.[1]); a.ok(port>1023&&port<65536)
const j=spawn('java',['-Xms600m','-Xmx2300m','-jar','server.jar','nogui'],{cwd:dir,stdio:['pipe','pipe','pipe']})
const sleep=ms=>new Promise(r=>setTimeout(r,ms)); const bots=[]; let log='',diagnostics,transportCoverage
const terminated=new Promise(resolve=>j.once('close',(code,signal)=>resolve({code,signal})))
j.stdout.on('data',d=>log+=d);j.stderr.on('data',d=>log+=d)
const command=line=>j.stdin.write(line+'\n')
async function wait(pred,label,max=8000){for(let i=0;i<max;i+=75){if(pred())return;await sleep(75)}throw Error(label+'\n'+log.slice(-2600))}
async function score(who,obj,val){const i=log.length;command('scoreboard players get '+who+' '+obj)
 await wait(()=>log.slice(i).includes(who+' has '+val+' ['+obj+']'),obj+' '+who+' '+val)}
async function absent(who,obj){const i=log.length;command('scoreboard players get '+who+' '+obj)
 await wait(()=>log.slice(i).includes("Can't get value of "+obj+' for '+who),obj+' should be absent for '+who)}
async function chat(p,obj,val,want){const i=p.messages.length;p.bot.chat('/trigger '+obj+' set '+val)
 await wait(()=>p.messages.slice(i).some(x=>x.includes(want)),p.name+' '+obj+' '+val+' '+want+' '+p.messages.slice(-3))}
async function join(name){
 const bot=mf.createBot({host:'127.0.0.1',port,username:name,version:'1.21.1',auth:'offline'})
 diagnostics.observe(bot._client)
 bots.push(bot);const p={name,bot,messages:[]};bot.on('error',()=>{});bot.on('messagestr',m=>p.messages.push(String(m)))
 bot._client.on('action_bar',data=>p.messages.push(JSON.stringify(data)))
 await new Promise((resolve,reject)=>{bot.once('spawn',resolve);setTimeout(()=>reject(Error('join '+name)),20000).unref()})
 await wait(()=>bot.inventory&&bot.entity,name+' spawned')
 return p
}
function set(who,obj,val){command('scoreboard players set '+who+' '+obj+' '+val)}
const foot={mouth:[-1790.5,84,-1103.5], exit:[-1784.5,81,-1109.5]}
async function place(p,at){
 const [x,y,z]=foot[at];command('tp '+p.name+' '+x+' '+y+' '+z)
 const local=()=>Math.abs(p.bot.entity.position.x-x)<.2&&Math.abs(p.bot.entity.position.y-y)<.15
   &&Math.abs(p.bot.entity.position.z-z)<.2&&p.bot.entity.onGround
 await wait(local,p.name+' client grounded at '+at)
 // A client can reuse the pre-teleport ground bit until the real server
 // processes its movement. A read-only native witness must independently agree.
 for(let k=0;k<35;k++){
   const from=log.length
   command(`execute in minecraft:overworld if entity @a[name=${p.name},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.22,nbt={OnGround:1b}] run data get entity ${p.name} OnGround`)
   await sleep(150)
   if(local()&&log.slice(from).includes(p.name+' has the following entity data: 1b'))return
 }
 throw Error(p.name+' never grounded on native '+at+' witness\n'+log.slice(-1800))
}
const bag=p=>JSON.stringify(p.bot.inventory.slots.map(x=>x&&[x.name,x.count,x.metadata]))
const receipt={scope:'Vanilla 1.21.1 loopback; scripted Adventure profiles, exact gate flags, staged party admissions and stage 4, explicit placements independently grounded by native readback; ordinary player triggers only for stamps/close',runtime:'vanilla-java-1.21.1',microsoftAuthenticated:false,cobblemonLoaded:false,guardianVictory:false,overlayDigest,rounds:[]}
async function round(firstRole,nonce){
 const players=[await join('DuoR'+nonce+'A'),await join('DuoR'+nonce+'B')]
 for(let i=0;i<players.length;i++){
   const role=i+1,p=players[i]
   command('gamemode adventure '+p.name)
   const staged={owz_realm:1,owpa_home:1,owzp_class:3,owzp_lv:3,owz_entry_safe:0,
    ocs_nonce:nonce,ocs_seen:nonce,ocs_group:nonce,ocs_bg:nonce,ocs_role:role,ocs_br:role,
    ocs_size:2,ocs_bz:2,ocs_site:1,ocs_bs:1,ocs_level:3,ocs_min:3,ocs_bw:1,
    ocs_deaths:0,ocs_dm:0,ocs_stage:4,ocs_exp:2147483000}
   for(const [o,v] of Object.entries(staged))set(p.name,o,v)
 }
 set('#r'+nonce,'ocs_live',1)
 for(const p of players)await score(p.name,'ocs_stage',4)
 const [first,second]=firstRole===1?players:players.slice().reverse()
 await place(first,'mouth')
 await chat(first,'ocs_request',5,'Busca la salida física')
 await chat(first,'ocs_request',3,'confirm')
 await getNoStamp(first); await score('#r'+nonce,'ocs_live',1)
 await place(first,'exit')
 for(const p of players)await wait(()=>p.bot.experience.level===0,p.name+' baseline XP')
 const inv=players.map(bag),xps=players.map(p=>p.bot.experience.points)
 await chat(first,'ocs_request',5,'Salida física registrada')
 await score(first.name,'ocs_exit',nonce);await score(first.name,'ocj_moraine',1)
 await chat(first,'ocs_request',3,'El otro integrante conserva')
 await absent(first.name,'ocs_nonce');await score(second.name,'ocs_nonce',nonce)
 await score('#r'+nonce,'ocs_live',1);await getNoStamp(second)
 await score('#r'+nonce+'_'+firstRole,'ocs_ret',1)
 await absent('#r'+nonce+'_'+(3-firstRole),'ocs_ret')
 await chat(first,'ocs_request',3,'cannot trigger')
 await score('#r'+nonce,'ocs_live',1)
 // Do not stack the two collision boxes on the one-block exit witness.
 await place(first,'mouth');await place(second,'exit')
 await chat(second,'ocs_request',5,'Salida física registrada')
 await score(second.name,'ocs_exit',nonce);await score(second.name,'ocj_moraine',1)
 await chat(second,'ocs_request',3,'Intento cerrado')
 await absent(second.name,'ocs_nonce');await score('#r'+nonce,'ocs_live',0)
 for(const role of [1,2])await absent('#r'+nonce+'_'+role,'ocs_ret')
 for(let i=0;i<players.length;i++){
   const p=players[i];await chat(p,'ocs_journal',1,'Moraine Intake (nivel 3): salida registrada.')
   await score(p.name,'owzp_lv',3);a.equal(bag(p),inv[i]);a.equal(p.bot.experience.points,xps[i]);p.bot.quit()
 }
 receipt.rounds.push({firstRole,wrongPositionDenied:true,earlyCloseDenied:true,repeatDenied:true,
   secondLeaseSurvived:true,distinctReturnStamps:true,closedAfterBoth:true,temporarySeatMarksPurged:true,inventoryAndXpUnchanged:true})
}
const getNoStamp=p=>absent(p.name,'ocj_moraine')
let passed=false
;(async()=>{
 const protocol=await import('./protocol_diagnostics.mjs')
 diagnostics=protocol.protocolDiagnostics();transportCoverage=protocol.transportCoverage
 await wait(()=>log.includes('Done ('),'server ready',90000)
 for(const obj of ['owca_gate','owpa_gate','ocs_ctl'])set('#armed',obj,1)
 set('#geometry','ocs_ctl',1);set('#room_moraine','ocs_ctl',1)
 await score('#journal','ocs_ctl',1)
 await round(1,950)
 await round(2,951)
 const from=log.length
 command('list')
 await wait(()=>log.slice(from).includes('There are 0 of a max of 3 players online'),'both fixtures disconnected before save',15000)
 const save=log.length
 command('save-all flush')
 await wait(()=>log.slice(save).includes('Saved the game'),'confirmed explicit full save before shutdown',90000)
 passed=true
})().catch(err=>{console.error(err);process.exitCode=1}).finally(async()=>{
 if(!passed) for(const bot of bots) if(bot.entity)bot.quit()
 command('stop')
 const deadline=setTimeout(()=>j.kill('SIGKILL'),passed?90000:45000)
 const exit=await terminated;clearTimeout(deadline)
 fs.writeFileSync(out+'.log',log)
 if(passed){
   a.deepEqual(exit,{code:0,signal:null},'native process must stop cleanly');a.ok(log.includes('All dimensions are saved'),'disposable world must stop cleanly')
   receipt.explicitSaveCompleted=true
   receipt.allDimensionsSaved=true
   receipt.cleanStop=true
   receipt.protocolDiagnostics=transportCoverage(diagnostics.snapshot())
   a.equal(receipt.protocolDiagnostics.unexpectedPartialReads,0)
   a.equal(receipt.protocolDiagnostics.unlistedPartialReads,0)
   fs.writeFileSync(out,JSON.stringify(receipt,null,2)+'\n',{flag:'wx'})
 }
 // The scoped Java child is closed. Stop any remaining bot event timers.
 process.exit(process.exitCode||0)
})
