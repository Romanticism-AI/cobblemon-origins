const assert=require('node:assert/strict')
const {spawn}=require('node:child_process')
const { mkdtempSync, writeFileSync, readFileSync, rmSync }=require('node:fs')
const { join,resolve }=require('node:path')
const { tmpdir }=require('node:os')
const { createServer }=require('node:net')
const {createHash}=require('node:crypto')
const {execFileSync}=require('node:child_process')
const mineflayer=require('mineflayer')
const [base,jar,pack,mode]=process.argv.slice(2)
assert.equal(mode,'--accept-eula-for-this-fixture')
const hash=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
assert.equal(hash(base),'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
assert.equal(hash(jar),'e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb')
assert.equal(hash(pack),'2df19f4219b93cdfc66aa4dcf0e75d78128f9e96686e6a4e98b452170307579a')
const name='QABuckler'
const tool='minecraft:wooden_pickaxe[custom_model_data=423232,custom_data={origins_realm_harvest:{realm:3,tier:1,tool:1b}}]'
const copper='minecraft:raw_copper[custom_model_data=423233,custom_data={origins_realm_harvest:{realm:3,gather:1b,quality:1}}]'
const delay=ms=>new Promise(r=>setTimeout(r,ms))
async function main(){
 const {protocolDiagnostics,transportCoverage}=await import('./protocol_diagnostics.mjs')
 const diagnostics=protocolDiagnostics()
 const socket=createServer()
 await new Promise(r=>socket.listen(0,'127.0.0.1',r))
 const port=socket.address().port
 await new Promise(r=>socket.close(r))
 const temp=mkdtempSync(join(tmpdir(),'origins-buckler-offer-'))
 const d=join(temp,'run')
 let server,bot,exit
 let log=''
 const chat=[]
 const wait=async(f,label,max=10000)=>{for(let i=0;i<max;i+=50){const v=f();if(v)return v;await delay(50)} throw Error(label+'\n'+log.slice(-2600)+'\n'+chat.slice(-8).map(x=>x.text).join('\n'))}
 const command=s=>server.stdin.write(s+'\n')
 try{
  execFileSync('python3',[join(__dirname,'prepare.py'),resolve(base),d,'--server-jar',resolve(jar)])
  writeFileSync(join(d,'ORIGINS-Private-Rehearsal','datapacks','Buckler-Offer-OFF.zip'),readFileSync(pack))
  const props=readFileSync(join(d,'server.properties'),'utf8')
  assert.match(props,/server-ip=127\.0\.0\.1/)
  writeFileSync(join(d,'server.properties'),props.replace(/^(online-mode|white-list|enforce-whitelist|enforce-secure-profile)=.*/gm,'$1=false').replace(/^server-port=.*/m,'server-port='+port))
  writeFileSync(join(d,'eula.txt'),'eula=true\n')
  server=spawn('java',['-Xms256m','-Xmx1250m','-jar','server.jar','nogui'],{cwd:d})
  exit=new Promise(r=>server.once('exit',r))
  for(const s of [server.stdout,server.stderr])s.on('data',x=>log+=x)
  await wait(()=>log.includes('Done ('),'server startup',90000)
  bot=mineflayer.createBot({host:'127.0.0.1',port,username:name,version:'1.21.1',auth:'offline'})
  diagnostics.observe(bot._client)
  let connectionError
  bot.on('error',err=>{connectionError=err})
  bot.on('message',m=>chat.push({text:m.toString(),raw:JSON.stringify(m.json)}))
  await wait(()=>bot.entity,'connected non-op player',24000)
  const score=async(o,v,p=name)=>{
   const from=log.length
   command('scoreboard players get '+p+' '+o)
   await wait(()=>log.slice(from).includes(p+' has '+v+' ['+o+']'),o+' '+v)
  }
  const hold=async(auth)=>{
   const model=auth?423232:423230
   command('item replace entity '+name+' weapon.mainhand with '+tool.replace('423232',String(model)))
   await wait(()=>bot.heldItem?.componentMap?.get('custom_model_data')?.data===model,'tool received')
  }
  const setupStock=async(n)=>{
   command('item replace entity '+name+' hotbar.2 with '+copper+' '+n)
   await wait(()=>stock()===n,'authentic fixture copper')
  }
  const stock=()=>bot.inventory.items().filter(x=>x.componentMap?.get('custom_model_data')?.data===423233).reduce((n,x)=>n+x.count,0)
  const shields=()=>bot.inventory.items().filter(x=>x.componentMap?.get('custom_model_data')?.data===423279).length
  const trigger=async(k,text)=>{
   const from=chat.length;await delay(250);bot.chat('/trigger owcb_order set '+k)
   const r=await wait(()=>chat.slice(from).find(x=>x.text.includes(text)),text)
   return r
  }
  await score('owcb_gate',0,'#armed')
  command('gamemode adventure '+name)
  for(const [p,o,v] of [['#armed','owca_gate',1],['#armed','owpa_gate',1],['#armed','owxt_gate',1],['#moltres','owrp_gate',1]])command('scoreboard players set '+p+' '+o+' '+v)
  for(const [o,v] of Object.entries({owz_realm:3,owpa_home:3,owca_death:0,owzp_class:2,owpa_slot1:1,owzp_lv:3,owxw_r3:4,owz_entry_safe:0,owrh_uses3:1,owrh_id:123,owrp_3_black:1}))command('scoreboard players set '+name+' '+o+' '+v)
  for(const t of ['owxt.issued','owrh.issued3'])command('tag '+name+' add '+t)
  command('tp '+name+' -895.5 104 673.5')
  await wait(()=>Math.abs(bot.entity.position.x+895.5)<.25&&bot.entity.onGround,'grounded at exact Emberwell pad')
  command('function origins_private_cistern_buckler:operator/arm')
  await score('owcb_gate',1,'#armed')
  const hint=await wait(()=>chat.find(x=>x.text.includes('[View Cistern Buckler]')),'court hint')
  assert.match(hint.raw,/\/trigger owcb_order set 2/)
  await hold(false)
  await setupStock(3)
  assert.doesNotMatch((await trigger(2,'Hold your Ashford Pick')).raw,/\[Forge\]/)
  await hold(true)
  assert.doesNotMatch((await trigger(2,'Need four genuine Copper')).raw,/\[Forge\]/)
  await trigger(1,'Need four genuine Copper')
  assert.equal(stock(),3);assert.equal(shields(),0)
  await setupStock(4)
  const filler=[...Array.from({length:9},(_,i)=>'hotbar.'+i).filter((_,i)=>i!==0&&i!==2),
                ...Array.from({length:27},(_,i)=>'inventory.'+i)]
  for(const slot of filler)command('item replace entity '+name+' '+slot+' with minecraft:cobblestone 64')
  await wait(()=>bot.inventory.items().length===36,'36 occupied normal slots')
  assert.doesNotMatch((await trigger(2,'Open a normal inventory slot')).raw,/\[Forge\]/)
  await trigger(1,'Open a normal inventory slot')
  assert.equal(stock(),4);assert.equal(shields(),0)
  command('item replace entity '+name+' inventory.26 with minecraft:air')
  await wait(()=>bot.inventory.items().length===35,'one confirmed empty normal slot')
  assert.match((await trigger(2,'[Forge]')).raw,/\/trigger owcb_order set 1/)
  assert.equal(stock(),4);assert.equal(shields(),0)
  await hold(false)
  await trigger(1,'Hold your Ashford Pick')
  assert.equal(stock(),4);assert.equal(shields(),0)
  await hold(true)
  await trigger(1,'Cistern Buckler forged')
  await wait(()=>stock()===3&&shields()===1,'one exact shield paid for, three copper retained')
  await score('owrh_uses3',1);await score('owrp_3_black',1)
  await trigger(1,'already made for this profile')
  assert.equal(stock(),3);assert.equal(shields(),1)
  command('function origins_private_cistern_buckler:operator/disarm')
  await score('owcb_gate',0,'#armed')
  assert.ifError(connectionError)
  const transport=transportCoverage(diagnostics.snapshot())
  assert.equal(transport.unexpectedPartialReads,0)
  assert.equal(transport.unlistedPartialReads,0)
  console.log('BUCKLER_OFFER_NATIVE_PASS: staged profile; wrong tool, shortage and full inventory denied; quote charged nothing; stale click denied; success one shield/one Copper; replay refused')
 }finally{
  bot?.quit()
  if(server){
   command('stop')
   const kill=setTimeout(()=>server.kill('SIGKILL'),25000)
   const code=await exit;clearTimeout(kill)
   assert.equal(code,0)
   assert.ok(log.includes('All dimensions are saved'))
  }
  rmSync(temp,{recursive:true,force:true})
 }
}
main().catch(e=>{console.error(e);process.exitCode=1})
