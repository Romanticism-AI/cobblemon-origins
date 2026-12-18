/* Assert exact staged native route proof without creating a bot or server. */
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {verifyGustbreakTread} from './gustbreak_native_walk.mjs'
const [fixture]=process.argv.slice(2)
assert.ok(fixture,'usage: node test_gustbreak_preflight.mjs EXACT_STAGED_DRY_FIXTURE')
const raw=readFileSync(join(fixture,'Gustbreak-Moor-Tread.json'))
const p=verifyGustbreakTread(()=>raw,assert.ok)
const altered=Buffer.from(raw)
altered.write('x',17)
assert.throws(()=>verifyGustbreakTread(()=>altered,assert.ok),/exact staged Gustbreak/)
console.log(JSON.stringify({validExactTread:true,alteredRejected:true,realm:p.realm,
  highEdges:p.out.length-1,lowEdges:p.back.length-1,realTargetContract:p.targets,
  nativeWalkVerified:false,serverStarted:false},null,2))
