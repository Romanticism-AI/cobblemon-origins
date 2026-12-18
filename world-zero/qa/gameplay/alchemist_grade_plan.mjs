import assert from 'node:assert/strict'

// Exact 865e after native first service: all three first fibers were Q3 and
// one Q3 Fiber remains after two went to the mandatory Q1 service Wrap.
export const INITIAL={uses:11,fiber:1,wraps:[0,0,0],poultices:[0,0,0],artisan:1,alchemist:0}
export const PLAN='H H H W1 W2 R2 H H H H W1 W3 R3 H H H H P1 P1 W3 R3 H H H H W2 W3 R3 H H H H P2 W3 R3 H H W3 P3'.split(' ')
const mastery=[0,1,3]
const repair=[8,10,12]
export function outcome(old,action) {
  const s=structuredClone(old)
  assert.match(action,/^(H|[WRP][123])$/)
  const [op,q]=action, i=Number(q)-1
  if(op==='H') {
    assert.ok(s.uses>=3,'requires full three uses')
    s.uses-=3;s.fiber++
  }
  if(op==='W') {
    assert.ok(s.artisan>=mastery[i]&&s.fiber>=2,'rank and two authentic fibers')
    s.fiber-=2;s.wraps[i]++;s.artisan++
  }
  if(op==='R') {
    assert.ok(s.wraps[i]>=1&&s.uses<=12-repair[i],'exact known wrap and real wear headroom')
    s.wraps[i]--;s.uses+=repair[i]
  }
  if(op==='P') {
    assert.ok(s.alchemist>=mastery[i]&&s.fiber>=1,'Alchemist rank and real fiber')
    const pay=s.wraps.findIndex((n,j)=>j>=i&&n>0)
    assert.ok(pay!==-1,'authentic eligible wrap')
    s.wraps[pay]--;s.fiber--;s.poultices[i]++;s.alchemist++
    assert.ok(s.wraps.some(n=>n>0)||s.fiber+Math.floor(s.uses/3)>=2,'post-order physical repair reserve')
  }
  return s
}
