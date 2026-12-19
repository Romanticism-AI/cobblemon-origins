import mineflayer from 'mineflayer'
import { spawn } from 'node:child_process'
import { mkdtempSync,writeFileSync,mkdirSync,rmSync,readFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import {join,resolve} from 'node:path'
import {createInterface} from 'node:readline'
import {createHash} from 'node:crypto'
import {createServer} from 'node:net'
import assert from 'node:assert/strict'
const [arg,mode]=process.argv.slice(2)
assert.equal(mode,'--accept-eula-for-this-synthetic-loopback-fixture')
const jar=resolve(arg)
assert.equal(createHash('sha256').update(readFileSync(jar)).digest('hex'),'e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb')
const source=process.env.WORKSHOP_FUNCTION_FIXTURE
assert.equal(createHash('sha256').update(readFileSync(source)).digest('hex'),'88b23e9264bf96b1bfa3e8a34584c49c10e0d2f678854992e646c6eb1e21df13')
const host='127.0.0.1', socket=createServer()
await new Promise(r=>socket.listen(0,host,r))
const port=socket.address().port
await new Promise(r=>socket.close(r))
const dir=mkdtempSync(join(tmpdir(),'origins-workshop-flat-'))
const pak=join(dir,'world','datapacks','fixture')
const file=(k,v)=>{const p=join(pak,k);mkdirSync(resolve(p,'..'),{recursive:true});writeFileSync(p,v)}
const p='data/fixture/function/'
const tool='minecraft:wooden_pickaxe[custom_model_data=423232,custom_data={origins_realm_harvest:{realm:3,tier:1,tool:1b}}]'
const part='minecraft:copper_ingot[custom_model_data=423244,custom_data={origins_craft:{key:"cistern_fitting",quality:1}}]'
const name='QAWorkshop'
file('pack.mcmeta','{"pack":{"pack_format":48,"description":"Synthetic Workshop QA"}}')
const {execFileSync}=await import('node:child_process')
execFileSync('python3',['-B','-c','import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])',source,pak])
file('data/origins_professions/item_modifier/consume_one.json',JSON.stringify([{function:'minecraft:set_count',count:-1,add:true}]))
file('data/minecraft/tags/function/load.json',JSON.stringify({values:['origins_professions:load','fixture:init']}))
file(p+'init.mcfunction','scoreboard objectives add owca_gate dummy\nscoreboard objectives add owz_realm dummy\nscoreboard objectives add owz_entry_safe dummy\nscoreboard objectives add owrh_uses3 dummy\n')
file('data/minecraft/tags/function/tick.json',JSON.stringify({values:['origins_professions:tick']}))
writeFileSync(join(dir,'eula.txt'),'eula=true\n')
writeFileSync(join(dir,'server.properties'),`server-ip=${host}\nserver-port=${port}\nonline-mode=false\nlevel-type=minecraft:flat\ngenerate-structures=false\nview-distance=3\nsimulation-distance=3\nspawn-protection=0\n`)
const proc=spawn('java',['-Xms256m','-Xmx1200m','-jar',jar,'nogui'],{cwd:dir})
const lines=[]
for(const s of [proc.stdout,proc.stderr])createInterface({input:s}).on('line',l=>{lines.push(l);console.log(l)})
const done=new Promise(r=>proc.on('exit',r))
let bot
const wait=async(f,n=15000)=>{for(let i=0;i<n/50;i++){const v=f();if(v)return v;await new Promise(r=>setTimeout(r,50))}throw Error('native witness timed out')}
const command=s=>proc.stdin.write(s+'\n')
try{
 await wait(()=>lines.some(l=>l.includes('Done (')),70000)
 bot=mineflayer.createBot({host,port,username:name,auth:'offline',respawn:false,version:'1.21.1'})
 await new Promise((r,j)=>{bot.once('spawn',r);bot.once('error',j)})
 command('gamemode adventure '+name)
 command('forceload add -896 673')
 await new Promise(r=>setTimeout(r,1200))
 command('setblock -896 103 673 minecraft:stone')
 await wait(()=>lines.some(l=>l.includes('Changed the block at -896, 103, 673')))
 command('tp '+name+' -895.5 104 673.5')
 command('scoreboard players set #armed owca_gate 1')
 command('scoreboard players set #moltres owrp_gate 1')
 command('scoreboard players set '+name+' owz_realm 3')
 command('scoreboard players set '+name+' owz_entry_safe 0')
 command('tag '+name+' add owrh.issued3')
 command('scoreboard players set '+name+' owrh_uses3 1')
 command('item replace entity '+name+' weapon.offhand with '+part)
 await wait(()=>bot.inventory.slots[45]?.name==='copper_ingot')
 const msgs=[];bot.on('message',m=>msgs.push({text:m.toString(),raw:JSON.stringify(m.json)}))
 async function hold(authentic){
   command('item replace entity '+name+' weapon.mainhand with '+(authentic?tool:tool.replace('423232','423230')))
   await wait(()=>bot.heldItem?.componentMap?.get('custom_model_data')?.data===(authentic?423232:423230))
 }
 async function request(code,text){
   const from=msgs.length
   await new Promise(r=>setTimeout(r,200))
   bot.chat('/trigger owrp_input set '+code)
   const result=await wait(()=>msgs.slice(from).find(m=>m.text.includes(text)))
   return {result,messages:msgs.slice(from)}
 }
 async function wear(n){
   const from=lines.length
   command('scoreboard players get '+name+' owrh_uses3')
   await wait(()=>lines.slice(from).some(l=>l.endsWith(name+' has '+n+' [owrh_uses3]')))
 }
 await hold(false)
 let m=await request(8,'Hold the matching tool in your main hand.')
 assert.ok(!m.messages.some(m=>m.raw?.includes('/trigger owrp_input set 91')))
 assert.equal(bot.inventory.slots[45]?.count,1);await wear(1)
 console.log('FIELD_KIT_WRONG_MODEL_PREVIEW_DENIED_NO_COST')
 await hold(true)
 m=await request(8,'[Use Cistern Fitting Q1]')
 assert.ok(m.result.raw?.includes('/trigger owrp_input set 91'),JSON.stringify(m.result))
 assert.equal(bot.inventory.slots[45]?.count,1);await wear(1)
 await hold(false)
 await request(91,'Hold the matching tool in your main hand.')
 assert.equal(bot.inventory.slots[45]?.count,1);await wear(1)
 console.log('FIELD_KIT_READY_PREVIEW_AND_STALE_CLICK_RECHECK_NO_COST')
 await hold(true)
 await request(91,'Used one prepared item.')
 await wait(()=>!bot.inventory.slots[45]);await wear(11)
 console.log('FIELD_KIT_POSITIVE_EXACT_ONE_DEBIT_AND_TEN_USES')
}finally{
 bot?.quit()
 command('stop')
 const limit=setTimeout(()=>proc.kill('SIGKILL'),20000)
 const code=await done;clearTimeout(limit)
 rmSync(dir,{recursive:true,force:true})
 assert.equal(code,0)
 assert.ok(lines.some(l=>l.includes('All dimensions are saved')))
}
