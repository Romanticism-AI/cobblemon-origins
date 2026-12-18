import assert from 'node:assert/strict'
import {test} from 'node:test'
import {Vec3} from 'vec3'
import {GAUGE_AIM,GAUGE_TARGET,GAUGE_AWAY,kettlecutGaugeReading,minecraftLook,lookVector} from './kettlecut_optics.mjs'

const feet=new Vec3(-1923.3,93,-1377.479749925935)
const length=vec=>Math.hypot(...vec)
test('Kettlecut camera conversion round-trips exact V2 stance and signed opposing aims',()=>{
  const e=feet.offset(0,1.62,0)
  for(const aim of [GAUGE_AIM,GAUGE_AWAY]) {
    const d=new Vec3(...aim).minus(e).toArray()
    const v=lookVector(minecraftLook(d))
    assert.ok(v.every((n,i)=>Math.abs(n-d[i]/length(d))<1e-12))
  }
})

function controls(returnFrontBlock='calcite') {
  let rotation
  const looks=[]
  const commands=[]
  const gazeTests=[]
  const specimen={name:'calcite',position:new Vec3(...GAUGE_TARGET)}
  const bot={username:'QAArticuno',entity:{position:feet.clone(),onGround:true,eyeHeight:1.62},
    lookAt:async(...args)=>{
      assert.equal(args.length,1,'Normal look without direct rotation write')
      const target=args[0]
      looks.push(target.toArray())
      rotation=minecraftLook(target.minus(feet.offset(0,1.62,0)).toArray())
    },
    blockAt:()=>specimen,blockAtCursor:()=>null,
    world:{raycast:(origin,unit,max)=>{
      gazeTests.push([origin.toArray(),unit.toArray(),max])
      assert.deepEqual(origin.toArray(),feet.offset(0,1.62,0).toArray())
      assert.equal(max,6)
      if(unit.x>0) return returnFrontBlock==='calcite'?specimen:{name:returnFrontBlock,position:feet.floored()}
      return null
    }},
  }
  const ctx={bot,check:assert.ok,command:cmd=>commands.push(cmd),waitUntil:f=>f(),
    logIndex:()=>0,
    consoleLine:async(_i,f)=>{
      const l='QAArticuno has the following entity data: ['+rotation.map(a=>a+'f').join(', ')+']'
      assert.ok(f(l))
      return l
    }}
  return {ctx,looks,commands,gazeTests}
}

test('Offline adapter checks normal look, read-only rotation, unfiltered standing-eye rays and a real opposing direction',async()=>{
  const {ctx,looks,commands,gazeTests}=controls()
  const reading=await kettlecutGaugeReading(ctx)
  assert.deepEqual(looks.map(a=>a.map(n=>+n.toFixed(5))),[GAUGE_AIM,GAUGE_AWAY])
  assert.deepEqual(commands,['data get entity QAArticuno Rotation','data get entity QAArticuno Rotation'])
  assert.equal(gazeTests.length,2)
  assert.equal(reading.toward.legacyCursor,null)
  assert.equal(reading.toward.hit.material,'calcite')
  assert.equal(reading.away.hit,null)
})

test('Offline adapter rejects real target if nearer foreground blocks the camera',async()=>{
  await assert.rejects(kettlecutGaugeReading(controls('andesite').ctx),/Actual signed standing-eye first hit missed gauge/)
})
