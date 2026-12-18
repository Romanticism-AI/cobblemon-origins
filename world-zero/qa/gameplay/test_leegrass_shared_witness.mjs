import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import {readLeegrassSharedPlan} from './leegrass_shared_bank.mjs';
test('Moss Fold proof refuses a synthetic witness',()=>{
  assert.throws(()=>readLeegrassSharedPlan(Buffer.from('{}')),/exact standalone Moss Fold witness/);
});
test('signed trail and signed Moss Fold are distinct and not interchangeable',(t)=>{
  const scope=process.env.LEEGRASS_SHARED_DRY_ROOT;
  if(!scope) return t.skip('exact private dry scope not supplied');
  const bytes=name=>readFileSync(join(scope,name));
  const ordinary=bytes('Leegrass-Ordinary-Walk-Plan.json');
  assert.deepEqual(JSON.parse(ordinary).stand,[761,71,405]);
  assert.throws(()=>readLeegrassSharedPlan(ordinary),/exact standalone Moss Fold witness/);
  const proof=readLeegrassSharedPlan(bytes('Leegrass-Moss-Fold-Proof.json'));
  assert.deepEqual(proof.feet,[779,73,419]);
  assert.deepEqual(proof.branchToOriginalTrail.at(-1),[779,72,410]);
});
