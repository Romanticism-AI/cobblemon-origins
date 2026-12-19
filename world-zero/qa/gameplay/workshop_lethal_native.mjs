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
assert.equal(createHash('sha256').update(readFileSync(source)).digest('hex'),'2ddc34a73b89c5f30d6d7b86dcfbf31bbe1484f27ef54074b8b71a00bb3fe9df')
const host='127.0.0.1', socket=createServer()
await new Promise(r=>socket.listen(0,host,r))
const port=socket.address().port
await new Promise(r=>socket.close(r))
const dir=mkdtempSync(join(tmpdir(),'origins-workshop-flat-'))
const pak=join(dir,'world','datapacks','fixture')
const file=(k,v)=>{const p=join(pak,k);mkdirSync(resolve(p,'..'),{recursive:true});writeFileSync(p,v)}
const p='data/fixture/function/'
const give='minecraft:string[custom_model_data=423231,custom_data={origins_realm_harvest:{realm:2,gather:1b,quality:1}}]'
const wrap='minecraft:paper[custom_model_data=423241,custom_data~{origins_craft:{key:"stormfern_wrap",quality:1}}]'
const name='QAWorkshop'
file('pack.mcmeta','{"pack":{"pack_format":48,"description":"Synthetic Workshop QA"}}')
const {execFileSync}=await import('node:child_process')
execFileSync('python3',['-B','-c','import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])',source,pak])
file('data/origins_professions/item_modifier/consume_one.json',JSON.stringify([{function:'minecraft:set_count',count:-1,add:true}]))
file('data/minecraft/tags/function/load.json',JSON.stringify({values:['origins_professions:load','fixture:init']}))
file(p+'init.mcfunction','scoreboard objectives add owca_gate dummy\nscoreboard objectives add owz_realm dummy\nscoreboard objectives add owz_entry_safe dummy\nscoreboard objectives add qaw dummy\n')
for(const lethal of [false,true]){
 const one=lethal?'dead':'alive'
 file(p+one+'.mcfunction',[
  'give @s '+give+' 2',
  'scoreboard players set @s owrp_input 21',
  'execute store result score @s owrp_seen run time query gametime',
  ...(lethal?['damage @s 100 minecraft:generic_kill']:[]),
  'execute store result score #hp qaw run data get entity @s Health','execute store result score #dt qaw run data get entity @s DeathTime',
  'function origins_professions:tick',
  'execute store result score #fiber qaw run clear @s '+give+' 0',
  'execute store result score #wrap qaw run clear @s '+wrap+' 0',
  'say DONE_'+one,
 ].join('\n')+'\n')
}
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
 command('gamerule keepInventory true')
 command('gamemode adventure '+name)
 command('forceload add 672 290')
 await new Promise(r=>setTimeout(r,1000))
 command('setblock 672 78 290 minecraft:stone')
 await wait(()=>lines.some(l=>l.includes('Changed the block at 672, 78, 290')))
 command('tp '+name+' 672.5 79 290.5')
 command('scoreboard players set #armed owca_gate 1')
 command('scoreboard players set #zapdos owrp_gate 1')
 command('scoreboard players set '+name+' owz_realm 2')
 command('scoreboard players set '+name+' owz_entry_safe 0')
 for(const lethal of [false,true]){
  const tag=lethal?'dead':'alive',start=lines.length
  command('execute as '+name+' at @s run function fixture:'+tag)
  await wait(()=>lines.slice(start).some(l=>l.endsWith('DONE_'+tag)))
  for(const [holder,n] of [['#hp',lethal?0:20],['#dt',0],['#fiber',lethal?2:0],['#wrap',1]]){
   command('scoreboard players get '+holder+' qaw')
   await wait(()=>lines.slice(start).some(l=>l.endsWith(holder+' has '+n+' [qaw]')))
  }
  command('scoreboard players get '+name+' owrp_2_art')
  await wait(()=>lines.slice(start).some(l=>l.endsWith(name+' has 1 [owrp_2_art]')))
  command('scoreboard players get '+name+' owrp_input')
  await wait(()=>lines.slice(start).some(l=>lethal?l.endsWith('of owrp_input for '+name+'; none is set'):l.endsWith(name+' has 0 [owrp_input]')))

 }
 console.log('WORKSHOP_NATIVE_ALIVE_AND_LETHAL_PASS')
}finally{
 bot?.quit()
 command('stop')
 const limit=setTimeout(()=>proc.kill('SIGKILL'),20000)
 const code=await done;clearTimeout(limit)
 rmSync(dir,{recursive:true,force:true})
 assert.equal(code,0)
 assert.ok(lines.some(l=>l.includes('All dimensions are saved')))
}
