// Dedicated exact private scope. Do not route this through normal rehearsal or production launch.
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {createHash} from 'node:crypto';
import {existsSync,lstatSync,readFileSync,readdirSync,realpathSync,writeFileSync} from 'node:fs';
import {createServer} from 'node:net';
import {basename,join,resolve} from 'node:path';
import {createInterface} from 'node:readline';
import {setTimeout as sleep} from 'node:timers/promises';
import {earnedGuardianSlice,requireGuardianSlice} from './guardian_earned_slice.mjs';
const [rootArg,reportArg,mode,...extra]=process.argv.slice(2);
assert.ok(rootArg&&reportArg&&extra.length===0&&['--dry-stage','--accept-eula-for-this-fixture'].includes(mode),
  'Require a freshly staged exact private Guardian root and explicit mode');
const root=realpathSync(rootArg), report=resolve(reportArg), world='ORIGINS-Private-Rehearsal';
assert.ok(basename(root).startsWith('origins-guardian-six-private-')&&!existsSync(report)
  &&!existsSync(join(root,'eula.txt')), 'not a fresh private fixture');
const hash=data=>createHash('sha256').update(data).digest('hex');
const bytes=p=>{
  const f=join(root,p); assert.ok(lstatSync(f).isFile()&&realpathSync(f)===f,'not an exact regular fixture file: '+p);
  return readFileSync(f);
};
const manifest=JSON.parse(bytes('Private-Legacy-Guardian-Dry.json'));
requireGuardianSlice(manifest);
assert.equal(bytes('source.sha256').toString().trim(),manifest.exact_base_sha256);
const pins=JSON.parse(readFileSync(new URL('./guardian_earned_slice_pins.json',import.meta.url)));
const packs=world+'/datapacks';
assert.deepEqual(readdirSync(join(root,packs)).sort(),Object.keys(pins).sort());
for(const [name,sha] of Object.entries(pins)) assert.equal(hash(bytes(packs+'/'+name)),sha,name);
const levelSha='e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0';
assert.equal(hash(bytes(world+'/level.dat')),levelSha);
const serverSha='e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb';
assert.equal(hash(bytes('server.jar')),serverSha);
const regionPins=JSON.parse(readFileSync(new URL('./guardian_earned_slice_regions.json',import.meta.url)));
assert.deepEqual(readdirSync(join(root,world,'region')).sort(),Object.keys(regionPins).sort());
for(const [name,sha] of Object.entries(regionPins)) assert.equal(hash(bytes(world+'/region/'+name)),sha,name);
assert.equal(Object.keys(regionPins).length,42);
if(mode==='--dry-stage') {
  writeFileSync(report,JSON.stringify({status:'dry-verified',regions:42,packCount:20,manifest},null,2),{flag:'wx'});
} else {
  const mineflayer=(await import('mineflayer')).default;
  const host='127.0.0.1', socket=createServer();
  await new Promise((ok,fail)=>socket.once('error',fail).listen(0,host,ok));
  const port=socket.address().port;
  await new Promise((ok,fail)=>socket.close(err=>err?fail(err):ok()));
  writeFileSync(join(root,'server.properties'),[
    'server-ip='+host,'server-port='+port,'online-mode=false','white-list=false',
    'enforce-secure-profile=false','enable-rcon=false','enable-query=false',
    'enable-command-block=false','gamemode=adventure','force-gamemode=true',
    'level-name='+world,'max-players=2','view-distance=5','simulation-distance=3',
  ].join('\n')+'\n');
  writeFileSync(join(root,'eula.txt'),'eula=true\n',{flag:'wx'});
  const java=spawn('java',['-Xms512m','-Xmx2048m','-jar','server.jar','nogui'],{cwd:root});
  let error, exit, checks, scenarioError;
  const lines=[], players=[];
  const log=report+'.log';
  const closed=new Promise(ok=>java.on('close',(code,signal)=>{exit={code,signal};ok(exit);}));
  java.on('error',e=>{error=e;});
  java.stdin.on('error',e=>{error=e;});
  for(const stream of [java.stdout,java.stderr]) createInterface({input:stream}).on('line',l=>lines.push(l));
  const absoluteDeadline=Date.now()+240000;
  async function waitUntil(predicate,label,ms=16000) {
    const end=Math.min(absoluteDeadline,Date.now()+ms);
    do {
      if(error||exit) throw Error(label+': '+String(error??JSON.stringify(exit)));
      const result=await predicate();
      if(result) return result;
      await sleep(50);
    }while(Date.now()<end);
    throw Error('Timeout: '+label);
  }
  const logIndex=()=>lines.length;
  const consoleLine=(from,fn,label)=>waitUntil(()=>lines.slice(from).find(fn),label);
  function command(line) {
    assert.ok(!error&&!exit&&!/[\r\n]/.test(line));
    // No operator gear, XP, classes, effects, or combat. Only inert capacity filler / exact one-slot removal.
    if(/(?:^| run )(?:give|clear|item|xp|experience|effect|damage)\b/.test(line))
      assert.match(line,/^(execute unless items entity QAGuardian (?:hotbar|inventory)\.\d+ \* run item replace entity QAGuardian (?:hotbar|inventory)\.\d+ with minecraft:cobblestone 64|item replace entity QAGuardian inventory\.\d+ with minecraft:air|clear QAGuardian minecraft:cobblestone)$/);
    assert.doesNotMatch(line,/(?:^| run )scoreboard players (?:set|add|remove|reset|operation) (?!#)\S/);
    java.stdin.write(line+'\n');
  }
  let readQueue=Promise.resolve();
  function score(who,objective) {
    const result=readQueue.then(async()=>{
      assert.match(who,/^[#a-zA-Z0-9_]+$/); assert.match(objective,/^[a-zA-Z0-9_]+$/);
      const from=logIndex();
      command(`scoreboard players get ${who} ${objective}`);
      const prefix=who+' has ', missing="Can't get value of "+objective+' for '+who;
      const line=await consoleLine(from,l=>l.includes(missing)||
        (l.includes(prefix)&&l.endsWith(' ['+objective+']')),'score '+who+' '+objective);
      if(line.includes(missing)) return null;
      const value=Number(line.split(prefix).at(-1).split(' ')[0]);
      assert.ok(Number.isInteger(value),line);
      return value;
    });
    readQueue=result.catch(()=>{});
    return result;
  }
  try{
    await waitUntil(()=>lines.some(l=>l.includes('Done (')),'native boot',85000);
    const from=logIndex();
    command('datapack list enabled');
    await consoleLine(from,l=>Object.keys(pins).every(name=>l.includes('[file/'+name+' (world)')),
      'all exact scoped addons enabled');
    command('function origins_canonical_discovery:entry/prepare');
    await waitUntil(async()=>{
      command('function origins_canonical_discovery:entry/arm');
      return await score('#armed','owca_gate')===1;
    },'canonical Entry and Class armed');
    assert.equal(await score('#armed','owpa_gate'),1);
    command('function origins_canonical_arrival:operator/set_entry_spawn');
    const joined=[];
    for(const username of ['QAGuardian','QAGuardAlly']) {
      const bot=mineflayer.createBot({host,port,username,auth:'offline',version:'1.21.1'});
      const spawned=new Promise((ok,fail)=>{bot.once('spawn',ok);bot.once('error',fail);bot.once('kicked',r=>fail(Error(String(r))));});
      bot.on('error',e=>{error=e;});
      players.push(bot); joined.push(spawned);
    }
    await waitUntil(()=>players.every(p=>p.entity&&p.game.gameMode==='adventure'),'two ordinary connected bots');
    await Promise.all(joined);
    checks=await earnedGuardianSlice({manifest,guardian:{bot:players[0]},ally:{bot:players[1]},command,score,waitUntil,logIndex,consoleLine});
  }catch(e){scenarioError=String(e.stack??e);}
  finally{
    for(const bot of players) bot.quit();
    if(!exit) {
      try {command('stop');} catch {java.kill('SIGTERM');}
    }
    const timer=setTimeout(()=>java.kill('SIGKILL'),25000);
    await closed; clearTimeout(timer);
    const clean=exit.code===0&&lines.some(l=>l.includes('All dimensions are saved'));
    writeFileSync(log,lines.join('\n')+'\n',{flag:'wx'});
    writeFileSync(report,JSON.stringify({status:checks&&clean?'pass':'failed',checks,scenarioError,
      exit,clean,authenticationTested:false,source:manifest.exact_base_sha256},null,2),{flag:'wx'});
    if(!checks||!clean) process.exitCode=1;
  }
}
