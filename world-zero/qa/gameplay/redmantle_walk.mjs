import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'

import {walkDryTrail} from './archive_hike.mjs'
const MARKER='Redmantle-Vanilla-Walk.json', TREAD='Redmantle-Lower-Dry-Tread.json'
const pin=(buf)=>createHash('sha256').update(buf).digest('hex')
export function verifyRedmantle({selected,rootHash,world,exists,read,list}) {
  assert.equal(exists(MARKER),selected,'exact Redmantle marker only in its own scope')
  assert.equal(exists(TREAD),selected,'exact tread only in its own scope')
  if(!selected)return null
  assert.equal(rootHash,'55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453')
  for(const [name,expected] of Object.entries({
    'Trial-Verification.json':'08e5d73557c144f8302e39a41cbf0ec9eb8f441dde5ae8b31e8e1657a4ad7b5d',
    'Region-Preview-Verification.json':'02f82c6e075a558084a5359cf0fcf9161c14429fbb65763ac251ceff847a7c9e',
    'World-Region-SHA256.json':'168a28991b1fe7dd16d4b58410466be994242b43ecd63fae241cf9aa6db5bb81',
    [world+'/level.dat']:'e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0',
    'server.jar':'e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb',
  })) assert.equal(pin(read(name)),expected,'changed Redmantle base member: '+name)
  const raw=read(MARKER)
  assert.equal(pin(raw),'756c553205c8ca40e7bec365bd4d1e2087ea0dd3694fc6425651cb5530ee7382')
  const m=JSON.parse(raw)
  assert.equal(m.geometry,'2133b3bc46ba7038c3a30267c30eb8d48e1ee3af8ca611bd6a0b5a490c21a03e')
  assert.equal(pin(read(TREAD)),m.tread)
  assert.equal(Object.keys(m.packs).length,17)
  assert.equal(Object.keys(m.regions).length,42)
  assert.deepEqual(list(world+'/region').map(n=>'region/'+n).sort(),Object.keys(m.regions).sort())
  assert.deepEqual(list(world+'/datapacks').sort(),Object.keys(m.packs).sort())
  for(const [n,h] of Object.entries(m.regions))assert.equal(pin(read(world+'/'+n)),h,'changed terrain: '+n)
  for(const [n,h] of Object.entries(m.packs))assert.equal(pin(read(world+'/datapacks/'+n)),h,'changed pack: '+n)
  const t=JSON.parse(read(TREAD))
  assert.equal(t.rows.length,172)
  assert.equal(t.edges,171)
  return {...m,rows:t.rows.map(([x,y,z,m])=>[x,y,z,m.replace(/^minecraft:/,'')])}
}

export async function redmantleWalk(ctx) {
  const {bot,score,check}=ctx
  const gates=()=>Promise.all([['#armed','ocs_ctl'],['#survey','owsuv_gate'],['#articuno','owxw_gate'],['#moltres','owxw_gate']].map(a=>score(...a)))
  const baseline=await gates()
  check(baseline.every(x=>x===0),'no dungeon, expedition or workshop authority')
  let placement=0
  const command=line=>{
    if(line.startsWith('tp ')) { check(++placement===1,'only one fixture setup placement') }
    else check(/^execute .* run say /.test(line),'read-only footing markers after setup')
    ctx.command(line)
  }
  const result=await walkDryTrail({...ctx,command,realm:'moltres',setupLabel:'old north Redmantle terracotta road',
    settleTolerance:.22,expectedIdentity:{username:bot.username,profile:[3,3,4,1,0]}})
  check(placement===1&&result.outward.walkedEdges===171&&result.returned.walkedEdges===171,'both traversals exact')
  check(JSON.stringify(await gates())===JSON.stringify(baseline),'no changed progress gates')
  return {...result,scope:'Redmantle old road to old road and reverse via Quench Draw',actualAuthentication:false}
}
