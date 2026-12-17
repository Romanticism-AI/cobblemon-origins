import assert from 'node:assert/strict'
import test from 'node:test'
import {groupHike,readBorderHike} from './archive_hike.mjs'
import {parseScenario} from './scenarios.mjs'

test('an observed border keeps both sides as separate physical walk targets',()=>{
  const rows=[[221,75,-99],[222,75,-99],[223,75,-99],[224,75,-99],[225,75,-99],[225,76,-98],[225,75,-97]]
  // Use a valid orthogonal example when exercising vertical leg isolation.
  rows[5]=[225,76,-98]
  const g=groupHike(rows,18,new Set([2,3]))
  assert.deepEqual(g.map(q=>[q.start,q.end]),[[0,2],[2,3],[3,4],[4,5],[5,6]])
  assert.deepEqual(g.map(q=>q.dir[1]),[0,0,0,1,-1])
})

test('the reviewed route scope cannot be silently widened or selected from unreviewed data',()=>{
  assert.throws(()=>readBorderHike({},'a','b',{realm:'central',full:true}),/unknown/)
  assert.throws(()=>readBorderHike({},'a','b',{realm:'moltres'}),/unknown/)
  assert.throws(()=>readBorderHike(null,'a','b',{realm:'moltres',full:true}),/unexpected/)
  for(const realm of ['Articuno','Zapdos','Moltres']){
    const f=parseScenario(['/tmp/fresh','/tmp/report','--archive-walk-to-'+realm.toLowerCase()+'-home-only'])
    assert.ok(f.archiveHikeOnly&&f['archiveFull'+realm+'HikeOnly'])
    assert.equal(Object.keys(f).filter(k=>k.startsWith('archiveFull')&&f[k]).length,1)
  }
})
