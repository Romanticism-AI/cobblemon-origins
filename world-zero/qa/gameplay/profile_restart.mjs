import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { lstatSync, readFileSync, realpathSync } from 'node:fs'
import { basename, dirname, join, resolve } from 'node:path'
import { tmpdir } from 'node:os'

export const EXACT_REHEARSAL='edf83174c81ecc372ed3e0a6c9a34b5420af8883395c769edaf7422c8fac02cf'
const REVIEWED_RESTARTS=Object.values(JSON.parse(readFileSync(
  new URL('./reviewed_rehearsals.json',import.meta.url),'utf8'))).map(r=>r.archive_sha256)

export const PLAYER='QAArticuno'
const TUPLE=Object.freeze({owz_realm:1,owzp_class:3,owpa_slot1:1,owzp_lv:3,owzp_xp:3,owzp_pt:1,
  owzp_t2:1,owzp_t4:0,owzp_t7:0,owzp_t10:0,owxw_r1:4,owxw_xp_step:3,owze_dur:12})
const GATES=Object.freeze({
  arrival:['#armed','owca_gate'],classes:['#armed','owpa_gate'],talents:['#talents','owtal_gate'],
  discovery:['#armed','owdsc_gate'],service:['#articuno','owxw_gate'],room:['#armed','ocs_ctl']
})
const sum=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
const uuid=bot=>bot.player?.uuid ?? bot.players[PLAYER]?.uuid ?? bot.entity?.uuid
const serial=st=>({dev:st.dev,ino:st.ino,uid:st.uid})
const plainDirectory=dir=>{
  const st=lstatSync(dir)
  assert.ok(st.isDirectory()&&!st.isSymbolicLink()&&st.uid===process.getuid(), 'fixture must be an owned local directory')
  return serial(st)
}

// Only the caller that passed the standard fresh gate can mint and retain the
// in-memory continuation. No resume argument, external token, score write,
// user save selection, or bypass of the normal validator is provided.
export function ownedRestart(root,world,hash) {
  assert.ok(REVIEWED_RESTARTS.includes(hash),'only reviewed Five Roles source rehearsals')
  assert.equal(world,'ORIGINS-Private-Rehearsal')
  const parent=dirname(root)
  assert.equal(realpathSync(root),root,'no symlinked fixture paths')
  assert.equal(dirname(parent),realpathSync(tmpdir()),'only a launcher-owned temp directory is supported')
  assert.match(basename(parent),/^origins-profile-restart\.[A-Za-z0-9]+$/)
  assert.equal(basename(root),'fresh')
  assert.equal(lstatSync(parent).mode&0o777,0o700)
  const expected=[plainDirectory(parent),plainDirectory(root),plainDirectory(join(root,world))]
  const source=join(root,'source.sha256')
  const jar=join(root,'server.jar')
  const jarSha=sum(jar)
  let captured=false
  return function verifySave({firstPid,firstCleanStop,before}) {
    assert.ok(!captured&&firstCleanStop&&Number.isInteger(firstPid)&&before?.player===PLAYER,
      'same invocation must complete the fresh scenario and a clean native stop first')
    captured=true
    assert.match(before.uuid,/^[a-f0-9-]{36}$/)
    const checkRoot=()=>{
      assert.equal(realpathSync(root),root)
      assert.deepEqual([plainDirectory(parent),plainDirectory(root),plainDirectory(join(root,world))],expected)
      assert.equal(readFileSync(source,'utf8').trim(),hash)
      assert.equal(sum(jar),jarSha)
    }
    const files={'scoreboard.dat':join(root,world,'data','scoreboard.dat'),
      'player.dat':join(root,world,'playerdata',before.uuid+'.dat'),'level.dat':join(root,world,'level.dat')}
    const read=()=>Object.fromEntries(Object.entries(files).map(([key,file])=>{
      assert.ok(lstatSync(file).isFile()&&realpathSync(file)===file,'native disk artifact must be a regular same-copy file')
      return [key,sum(file)]
    }))
    checkRoot()
    const savedDigests=read()
    return ()=>{checkRoot();assert.deepEqual(read(),savedDigests,'native save files must not be edited between boots');return savedDigests}
  }
}

async function snapshot(score) {
  const profile={}
  const gates={}
  for(const field of Object.keys(TUPLE)) profile[field]=await score(PLAYER,field)
  for(const [name,[holder,field]] of Object.entries(GATES)) gates[name]=await score(holder,field)
  return {profile,gates}
}
const OFF={arrival:0,classes:0,talents:0,discovery:0,service:0,room:0}
const ON={arrival:1,classes:1,talents:1,discovery:1,service:1,room:0}
function inventory(bot) {
  return Object.fromEntries(['wooden_axe','stick','paper'].map(name=>[name,
    bot.inventory.items().filter(i=>i.name===name).reduce((n,i)=>n+i.count,0)]))
}

export async function earnedBeforeStop({bot,score,service,waitUntil}) {
  assert.equal(bot.username,PLAYER)
  assert.ok(service.paidService&&service.treesHarvested===3&&service.talentL2==='A'&&!service.fullInventory,
    'fresh service with real extraction, repair and talent, without inventory filler')
  const state=await snapshot(score)
  assert.deepEqual(state.profile,TUPLE)
  assert.deepEqual(state.gates,ON,'these gates were live immediately before the ordinary server stop')
  await waitUntil(()=>Boolean(uuid(bot)), 'native offline player UUID')
  const items=inventory(bot)
  assert.deepEqual(items,{wooden_axe:1,stick:1,paper:0})
  await waitUntil(()=>bot.health===20,'native health packet at the intact saved home')
  return {player:PLAYER,uuid:uuid(bot).toLowerCase(),...state,items,health:bot.health,earnedService:service}
}

export async function profileAfterRestart({before,score,joinBot,quitBot,home,near,enable,armEntry}) {
  const offline=await snapshot(score)
  assert.deepEqual(offline.profile,before.profile,'native scoreboard reopened the same earned values with no client online')
  assert.deepEqual(offline.gates,OFF,'boot reset global gates to OFF without an operator disarm in phase one')
  async function reconnect(label) {
    const client=joinBot(PLAYER)
    const {bot,awaiting,spawned}=client
    await awaiting(()=>spawned()&&near(bot,home)&&bot.game.gameMode==='adventure'&&Boolean(uuid(bot)),
      label,25000)
    assert.equal(uuid(bot).toLowerCase(),before.uuid)
    await awaiting(()=>JSON.stringify(inventory(bot))===JSON.stringify(before.items),'vanilla inventory readback after clean restart')
    await awaiting(()=>bot.health===before.health,'same native health on the saved Articuno player')
    return client
  }
  async function use({bot,awaiting,messages},text,expected) {
    const from=messages.length
    bot.chat(text)
    await awaiting(()=>expected.every(piece=>messages.slice(from).some(l=>String(l).toLowerCase().includes(piece.toLowerCase()))),
      'restart native response '+expected.join(' / '),7500)
  }
  const locked=await reconnect('same UUID at persisted Stillwing home while gates are OFF')
  assert.deepEqual(await snapshot(score),offline,'joining with gates OFF did not change durable progression')
  await use(locked,'/trigger owtal_tree',['cannot trigger this objective yet'])
  assert.deepEqual(await snapshot(score),offline,'closed menu attempt did not spend or mutate the saved profile')
  // The existing operator entry-arm interface requires an empty server.
  await quitBot(locked.bot,PLAYER)
  await armEntry()
  await enable('origins_canonical_talents:operator/arm')
  const ready=await reconnect('same UUID at Stillwing after explicit operator rearm')
  await ready.awaiting(async()=>await score(PLAYER,'owtal_tree')===0,'rearmed talent trigger available to this real player')
  await use(ready,'/trigger owtal_tree',['Level 2: A selected.','Unspent points: 1'])
  await use(ready,'/trigger owtal_tree set 22',['already chosen','no points spent'])
  await use(ready,'/trigger owpa_pick set 2',['Your class is already bound.'])
  const end=await snapshot(score)
  assert.deepEqual(end.profile,before.profile,'player actions are read-only after the same profile reload')
  assert.deepEqual(end.gates,{...OFF,arrival:1,classes:1,talents:1,discovery:1})
  await quitBot(ready.bot,PLAYER)
  await enable('origins_canonical_talents:operator/disarm')
  return {sameUuid:true,returnedToOriginalStillwingHome:true,persistedInventory:before.items,
    profileReadOfflineBeforeRearm:offline.profile,gatesOffOnReload:offline.gates,gatesExplicitlyRearmed:end.gates,
    healthOff:locked.bot.health,healthAfterRearm:ready.bot.health,
    lockedTalentDeniedAfterRestart:true,menuReadEarnedLevel2BranchA:true,replayAndClassReselectDenied:true,
    profileUnchangedAfterMenuAndReplay:true}
}
