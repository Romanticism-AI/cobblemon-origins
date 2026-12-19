import { spawn, execFileSync } from 'node:child_process'
import { mkdtempSync, writeFileSync, mkdirSync, rmSync, readFileSync, copyFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { createInterface } from 'node:readline'
import { createHash } from 'node:crypto'
import { createServer } from 'node:net'
import assert from 'node:assert/strict'

const [jarArg,packArg,mode,...extra]=process.argv.slice(2)
assert.equal(extra.length,0)
assert.ok(['--check-pins-only','--accept-eula-for-this-legacy-frostiron-synthetic-fixture'].includes(mode))
const [jar,pack]=[jarArg,packArg].map(p=>resolve(p))
const digest=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
assert.equal(digest(jar),'e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb')
assert.equal(digest(pack),'d3bdbd123aeb8242dfe1e586564e1291bd6c9985dbe59430bc820c2d79672ca1')
if(mode==='--check-pins-only'){
  console.log('Exact synthetic pack and Java 1.21.1 JAR pins passed; no temporary world or EULA created.')
  process.exit(0)
}
assert.doesNotMatch(execFileSync('ps',['-eo','comm='],{encoding:'utf8'}),/^\s*java\s*$/m,'Another Java process is active')
const {default:mineflayer}=await import('mineflayer')
const host='127.0.0.1', socket=createServer()
await new Promise((r,j)=>{socket.once('error',j);socket.listen(0,host,r)})
const port=socket.address().port
await new Promise((r,j)=>socket.close(e=>e?j(e):r()))
const dir=mkdtempSync(join(tmpdir(),'origins-legacy-frostiron-flat-'))
const pak=join(dir,'world','datapacks')
mkdirSync(pak,{recursive:true})
copyFileSync(pack,join(pak,'origin-legacy-forge-QA.zip'))
writeFileSync(join(dir,'eula.txt'),'eula=true\n')
writeFileSync(join(dir,'server.properties'),`server-ip=${host}\nserver-port=${port}\nonline-mode=false\nlevel-type=minecraft:flat\ngenerate-structures=false\nview-distance=3\nsimulation-distance=3\nspawn-protection=0\n`)
const proc=spawn('java',['-Xms256m','-Xmx1200m','-jar',jar,'nogui'],{cwd:dir})
const lines=[]
for(const stream of [proc.stdout,proc.stderr])createInterface({input:stream}).on('line',l=>{lines.push(l);console.log(l)})
const done=new Promise((r,j)=>{proc.on('exit',r);proc.on('error',j)})
const name='QALegacyForge'
const ore=(q,model=423213)=>`minecraft:raw_iron[custom_model_data=${model},custom_data={origins_forge:{realm:1,quality:${q},ore:1b}}]`
const ingot=q=>`minecraft:iron_ingot[custom_model_data=423214,custom_data={origins_forge:{realm:1,quality:${q},ingot:1b}}]`
const filler=[...Array.from({length:4},(_,i)=>'hotbar.'+(i+5)),...Array.from({length:27},(_,i)=>'inventory.'+i)]
const wait=async(f,n=12000)=>{const deadline=Date.now()+n;while(Date.now()<deadline){const v=f();if(v)return v;await new Promise(r=>setTimeout(r,50))}throw Error('native witness timed out')}
const command=s=>proc.stdin.write(s+'\n')
async function out(s,accept){
 const from=lines.length;command(s)
 return wait(()=>lines.slice(from).find(accept))
}
let bot
try{
 await wait(()=>lines.some(l=>l.includes('Done (')),70000)
 bot=mineflayer.createBot({host,port,username:name,auth:'offline',respawn:false,version:'1.21.1'})
 await new Promise((r,j)=>{
   const timeout=setTimeout(()=>j(Error('native client spawn timed out')),20000)
   bot.once('spawn',()=>{clearTimeout(timeout);r()})
   bot.once('error',e=>{clearTimeout(timeout);j(e)})
 })
 await out('gamemode adventure '+name,l=>l.includes('Adventure Mode'))
 await out('forceload add 0 0',l=>l.includes('Marked chunk'))
 await out('setblock 0 103 0 minecraft:stone',l=>l.includes('Changed the block at 0, 103, 0'))
 await out('tp '+name+' 0.5 104 0.5',l=>l.includes('Teleported '+name))
 command('scoreboard players set #build owz_state 2')
 command('scoreboard players set '+name+' owz_realm 1')
 command('scoreboard players set '+name+' owzf_mining 1')
 command('scoreboard players set '+name+' owzf_id 1')
 command('scoreboard players set '+name+' owzf_uses 1')
 command('scoreboard objectives add qastock dummy')
 command('tag '+name+' add owzf.qualified')
 const place=(slot,item)=>command('item replace entity '+name+' '+slot+' with '+item)
 place('hotbar.0','minecraft:stone_pickaxe[custom_model_data=423215,custom_data={origins_forge:{tier:2}}]')
 place('hotbar.1',ore(1));place('hotbar.2',ore(2));place('hotbar.3',ore(3));place('hotbar.4',ore(1,423215))
 filler.forEach(slot=>place(slot,'minecraft:cobblestone'))
 const msgs=[];bot.on('message',m=>msgs.push(m.toString()))
 async function request(code,text){
   const from=msgs.length
   await new Promise(r=>setTimeout(r,200))
   bot.chat('/trigger owzf_work set '+code)
   await wait(()=>msgs.slice(from).find(m=>m.includes(text)))
 }
 async function score(target,obj,n){
   await out('scoreboard players get '+target+' '+obj,l=>l.endsWith(target+' has '+n+' ['+obj+']'))
 }
 async function count(item,n){
   command('execute store result score #qa qastock run clear '+name+' '+item+' 0')
   await score('#qa','qastock',n)
 }
 async function stocks(ores,output){
   for(const q of [1,2,3]){
     await count(ore(q),ores[q-1])
     await count(ingot(q),q===1?output:0)
   }
   await count(ore(1,423215),1)
 }
 await count('minecraft:cobblestone',31)
 await request(8,'Make room for the finished ingot. Nothing spent.')
 await stocks([1,1,1],0);await score(name,'owzf_uses',1)
 console.log('LEGACY_FROSTIRON_FULL_NO_DEBIT')
 // Remove only our known inert filler from its dedicated slot.
 place(filler.at(-1),'minecraft:air')
 await count('minecraft:cobblestone',30)
 await request(8,'Recovery smelt: two Frostiron Ore spent for one Q1 Ingot.')
 await stocks([0,0,1],1);await score(name,'owzf_uses',1)
 console.log('LEGACY_FROSTIRON_MIXED_TO_ONE_Q1_ONLY')
 await request(8,'Need two genuine Frostiron Ore of any grades. Nothing spent.')
 await stocks([0,0,1],1)
 await request(5,'A matching ingot restored work uses.')
 await stocks([0,0,1],0);await score(name,'owzf_uses',9)
 await request(8,'Recovery smelting is for a Moraine Pick with fewer than three uses.')
 await stocks([0,0,1],0);await score(name,'owzf_uses',9)
 console.log('LEGACY_FROSTIRON_REPLAY_DENIED_AND_REAL_REPAIR_1_TO_9')
}finally{
 try{
   bot?.quit()
   command('stop')
   const timeout=setTimeout(()=>proc.kill('SIGKILL'),20000)
   const code=await done;clearTimeout(timeout)
   assert.equal(code,0)
   assert.ok(lines.some(l=>l.includes('All dimensions are saved')))
 }finally{rmSync(dir,{recursive:true,force:true})}
}
