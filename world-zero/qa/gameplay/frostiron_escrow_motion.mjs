import assert from 'node:assert/strict'
export const MAX_TICKS=120, WALL_MS=8000, MIN_INTERVAL=3, REQUIRED=5
const MAX_DELTA=.012, MAX_SPAN=.025
const uuidPattern=/^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/
export function positionQuery(uuid){
  assert.match(uuid,uuidPattern)
  return 'data get entity '+uuid+' Pos'
}
export function parseNativePosition(line){
  const m=String(line).match(/has the following entity data: \[([^\]]+)\]$/)
  if(!m)return null
  const xyz=m[1].split(/, */)
  if(xyz.length!==3||!xyz.every(x=>/^-?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?[dD]$/.test(x)))return null
  const [x,y,z]=xyz.map(n=>Number(n.slice(0,-1)))
  return [x,y,z].every(Number.isFinite)?{x,y,z}:null
}
export const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z)
export function stableFrames(uuid,start,inFootprint){
  assert.match(uuid,uuidPattern)
  assert.ok(Number.isSafeInteger(start)&&start>=0)
  let prev=start-1, row=[]
  return s=>{
    if(!s||s.uuid!==uuid||!Number.isSafeInteger(s.tick)||s.tick<start||s.tick-start>MAX_TICKS)
      throw Error('wrong entity or native tick window expired')
    if(s.tick<prev)throw Error('native escrow tick regressed')
    if(s.tick-prev<MIN_INTERVAL)return null
    prev=s.tick
    if(!inFootprint(s.pos)){row=[];return null}
    const value={tick:s.tick,pos:{...s.pos}}
    if(row.length&&(distance(row.at(-1).pos,s.pos)>MAX_DELTA||row.some(r=>distance(r.pos,s.pos)>MAX_SPAN)))row=[]
    row.push(value)
    return row.length===REQUIRED?row.slice():null
  }
}
