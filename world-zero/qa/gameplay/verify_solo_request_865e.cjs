// Explicitly scoped to a separately approved, already EULA-configured disposable 865e loopback.
// Never accepts EULA, provisions credentials, sets participant ticket scores or manufactures boss proof.
const mf=require(process.argv[2]),{spawn}=require('node:child_process'),fs=require('node:fs'),a=require('node:assert/strict')
const dir=process.argv[3],receipt=process.argv[4]
a.equal(fs.readFileSync(dir+'/source.sha256','utf8').trim(),
 '865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6','exact staged source archive required')
const sha=require('node:crypto').createHash('sha256').update(fs.readFileSync(dir+'/server.jar')).digest('hex')
a.equal(sha,'e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb')
a.match(fs.readFileSync(dir+'/eula.txt','utf8'),/^eula=true\s*$/m,'existing test-instance acceptance is required')
const p=fs.readFileSync(dir+'/server.properties','utf8')
a.match(p,/^server-ip=127\.0\.0\.1$/m);a.match(p,/^online-mode=false$/m);a.match(p,/^level-name=ORIGINS-Private-Rehearsal$/m)
const port=Number(p.match(/^server-port=(\d+)$/m)?.[1]); a.ok(port>=1024&&port<65535)
const j=spawn('java',['-Xms512m','-Xmx1650m','-jar','server.jar','nogui'],{cwd:dir,stdio:['pipe','pipe','pipe']})
let log='', m=[], bot, passed=false, result={}
j.stdout.on('data',d=>log+=d);j.stderr.on('data',d=>log+=d)
const sleep=ms=>new Promise(r=>setTimeout(r,ms));const n='SoloProbe'
function c(x){j.stdin.write(x+'\n')}
async function wait(t,why,max=8000){for(let i=0;i<max;i+=100){if(t())return;await sleep(100)}throw Error(why+'\n'+log.slice(-3300)+'\n'+m.slice(-10).join('\n'))}
async function get(obj,value,who=n){const i=log.length;c('scoreboard players get '+who+' '+obj);await wait(()=>log.slice(i).includes(who+' has '+value+' ['+obj+']'),obj+' '+value)}
async function ask(value,expected){const i=m.length;bot.chat('/trigger osa_enter set '+value);await wait(()=>m.slice(i).some(e=>e.includes(expected)),expected)}
function set(obj,value,who=n){c('scoreboard players set '+who+' '+obj+' '+value)}
;(async()=>{
 await wait(()=>log.includes('Done ('),'server started',90000)
 bot=mf.createBot({host:'127.0.0.1',port,username:n,version:'1.21.1',auth:'offline'})
 bot.on('error',()=>{});bot.on('messagestr',x=>m.push(String(x)))
 await new Promise((r,e)=>{bot.once('spawn',r);setTimeout(()=>e(Error('join timeout')),20000).unref()})
 c('gamemode adventure '+n)
 // Clearly synthetic operator fixture: establishes profile, not admission, stage, guardian or journal.
 for(const [obj,value] of Object.entries({owpa_home:1,owz_realm:1,owzp_class:3,owpa_slot1:1,owca_death:0,owzp_lv:2,owz_entry_safe:0}))set(obj,value)
 for(const [obj,value] of Object.entries({owca_gate:1,owpa_gate:1,ocs_ctl:1}))set(obj,value,'#armed')
 set('ocs_ctl',1,'#geometry');set('ocs_ctl',1,'#room_moraine')
 c('tp '+n+' -1790.5 84 -1103.5')
 await wait(()=>Math.abs(bot.entity.position.x+1790.5)<.2&&bot.entity.onGround,'at exact Moraine entrance')
 await ask(1,'You cannot trigger')
 c('function origins_solo:operator/bootstrap');await get('osa_state',99,'#high')
 c('function origins_solo:operator/arm');await get('osa_state',1,'#armed')
 await ask(1,'Dungeon survey unavailable');await get('osa_state',99,'#high')
 set('owzp_lv',3);set('owz_realm',2);await get('owz_realm',2)
 await ask(1,'Dungeon survey unavailable');await get('osa_state',99,'#high')
 set('owz_realm',1);await get('owz_realm',1)
 await ask(2,'Triggered');await sleep(300);await get('osa_state',99,'#high')
 const Vec3=require(require.resolve('vec3',{paths:[process.argv[2]]})).Vec3
 const floor=[-1791,-1790,-1792].map(x=>bot.blockAt(new Vec3(x,83,-1104))?.name??null)
 const clear=[-1791,-1790,-1792].every(x=>[84,85].every(y=>bot.blockAt(new Vec3(x,y,-1104))?.name==='air'))
 const exact=JSON.stringify(floor)===JSON.stringify(['andesite','andesite','tuff'])&&clear
 await ask(1,exact?'Dungeon survey admitted':'Dungeon survey unavailable')
 await get('osa_state',exact?100:99,'#high')
 if(exact){await get('ocs_stage',0);await get('ocs_nonce',100);await get('ocs_size',1)
   await ask(1,'Dungeon survey unavailable');await get('osa_state',100,'#high')}
 c('function origins_solo:operator/disarm');await get('osa_state',0,'#armed')
 await ask(1,'You cannot trigger')
 result={passes:true,scope:'exact disposable 865e; operator flags/profile synthetic; no admission/ticket scores written by fixture',microsoftAuthenticated:false,cobblemonBoss:false,witnessFloor:floor,witnessAir:clear,uq:exact?'admitted-and-repeat-denied':'geometry-negative-only',deniedDormant:true,deniedUnderLevel:true,deniedForeignRealm:true,invalidPayloadNoNonce:true,deniedAfterDisarm:true}
 passed=true
})().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{
 bot?.quit();c('stop');await new Promise(r=>{if(j.exitCode!==null)return r();j.once('exit',r);setTimeout(()=>{j.kill();r()},10000).unref()})
 fs.writeFileSync(receipt+'.log',log)
 if(passed){a.ok(log.includes('All dimensions are saved'));fs.writeFileSync(receipt,JSON.stringify(result,null,2)+'\n')}
})
