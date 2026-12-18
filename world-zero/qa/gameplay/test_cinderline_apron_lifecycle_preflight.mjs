/* Explicit retained private cassette and candidate inputs; no launch. */
import assert from 'node:assert/strict';
import {execFileSync,spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const [cassette, pack, wrong]=process.argv.slice(2);
assert.equal(process.argv.length,5,'usage: test...mjs CASSETTE EXACT_PACK WRONG_ZIP');
const main=fileURLToPath(new URL('./cinderline_apron_lifecycle_preflight.mjs',import.meta.url));
const call=(...args)=>execFileSync(process.execPath,[main,...args],{encoding:'utf8'});
const first=call(cassette,pack);
assert.equal(first,call(cassette,pack));
const p=JSON.parse(first);
assert.equal(p.dryOnly,true);
assert.equal(p.serverStarted,false);
assert.equal(p.allTerrainRegions,42);
assert.equal(p.canonicalPacks,18);
const commands=p.phases.map(x=>x.command);
assert.deepEqual(commands.filter(s=>s.startsWith('function ')),[
  'function origins_cinderline_apron_private:place','function origins_cinderline_apron_private:place',
  'function origins_cinderline_apron_private:remove']);
assert.equal(commands.filter(s=>s.includes('limit=1,nbt={UUID:')).length,16);
for(const phase of p.phases) if('expectCount' in phase) assert.ok(!phase.command.includes('limit='));
for(const phase of p.phases) if(phase.command.includes('limit=1')) {
  assert.match(phase.command, /positioned -1786\.002 91\.27 1254\.5 (?:if data entity|run data get entity)/);
  assert.match(phase.command, /type=minecraft:text_display,tag=origins\.cinderline\.apron\.v1\.91bc,distance=\.\.0\.012,limit=1,nbt=\{UUID:\[I;-1849941547,-1126216975,-1965264229,-1833847974\]\}/);
}
const bad=spawnSync(process.execPath,[main,cassette,wrong],{encoding:'utf8'});
assert.notEqual(bad.status,0);
assert.equal(bad.stdout,'');
assert.match(bad.stderr,/62c44cc12bc7c1e2ef5add0cd20523eaa034c2b98846b494e17c1fab403f91ac/);
console.log('Exact repeated dry plan, command ownership and actual wrong-archive rejection passed');
