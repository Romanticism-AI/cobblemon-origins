import test from 'node:test'
import assert from 'node:assert/strict'
import {SOLO,PACK_LIST_ENABLED,verifyEnabledNames,verifySoloObjectiveAbsent,loadedScoreResponse,verifyLoadedGateOff} from './arrival_wayfinding_inert_solo.mjs'

const A='ORIGINS-Canonical-Arrival-OFF.zip', B='ORIGINS-Canonical-Class-OFF.zip'
const native=list=>'[Server thread/INFO]: There are '+list.length+' data pack(s) enabled: '+list.join(', ')
const vanilla='[vanilla (built-in)]', file=(name)=>'[file/'+name+' (world)]'

test('native pack enablement requires exact list and specifically the inert, enabled Solo ZIP',()=>{
  const exact=[vanilla,file(A),file(SOLO),file(B)]
  verifyEnabledNames(native(exact),[A,B,SOLO])
  for(const wrong of [
    native([vanilla,file(A),file(B)]),
    native([vanilla,file(A),file(SOLO),file(A)]),
    native([vanilla,file(A),file(SOLO),file(B),file('other.zip')]),
    native([vanilla,file(A),'[file/'+SOLO+' (disabled)]',file(B)]),
    native(exact).replace('There are 4','There are 3'),
    native(exact).replace('pack(s)','packs'),
    '[User chat] '+native(exact),
    'list enabled output missing',
  ]) assert.throws(()=>verifyEnabledNames(wrong,[A,B,SOLO]))
})

test('only the exact inert objective may be unknown; loaded gates need literal 0',()=>{
  const exactUnknown="[Server thread/INFO]: Unknown scoreboard objective 'osa_state'"
  verifySoloObjectiveAbsent(exactUnknown)
  for(const fake of ["Unknown scoreboard objective 'owpa_gate'","#armed has 0 [osa_state]",
    "Can't get value of osa_state for #armed; none is set"]) assert.throws(()=>verifySoloObjectiveAbsent(fake))
  verifyLoadedGateOff('#armed has 0 [owpa_gate]','#armed','owpa_gate')
  for(const wrong of ["Unknown scoreboard objective 'owpa_gate'",'#armed has 1 [owpa_gate]',
    "Can't get value of owpa_gate for #armed; none is set",exactUnknown])
    assert.throws(()=>verifyLoadedGateOff(wrong,'#armed','owpa_gate'))
  assert.throws(()=>loadedScoreResponse(exactUnknown,'#armed','osa_state'))
})

// Exact matching grammar and enabled members observed in the V2 native console.
test('matches the real native V2 enabled list before attempting the game phase',()=>{
  const observed="[03:15:03] [Server thread/INFO]: There are 19 data pack(s) enabled: [vanilla (built-in)], [file/ORIGINS-Canonical-Arrival-OFF.zip (world)], [file/ORIGINS-Canonical-Class-OFF.zip (world)], [file/ORIGINS-Canonical-Room-Authority-OFF.zip (world)], [file/ORIGINS-Iceglass-Observation-Private.zip (world)], [file/ORIGINS-Canonical-Solo-Admission-OFF.zip (world)], [file/ORIGINS-Canonical-Tools-OFF.zip (world)], [file/ORIGINS-Canonical-Workshops-OFF.zip (world)], [file/ORIGINS-Canonical-Frostpine-OFF.zip (world)], [file/ORIGINS-Canonical-Stormfern-OFF.zip (world)], [file/ORIGINS-Canonical-Blackglass-Copper-OFF.zip (world)], [file/ORIGINS-Canonical-Starter-Service-OFF.zip (world)], [file/ORIGINS-Canonical-Repair-Kit-OFF.zip (world)], [file/ORIGINS-Canonical-Drills-OFF.zip (world)], [file/ORIGINS-Canonical-Discovery-OFF.zip (world)], [file/ORIGINS-Canonical-Expedition-XP-OFF.zip (world)], [file/ORIGINS-Canonical-Talents-OFF.zip (world)], [file/ORIGINS-Canonical-Rift-Ring-OFF.zip (world)], [file/ORIGINS-Articuno-Waterworks-OFF.zip (world)]"
  const exactExpected=["ORIGINS-Canonical-Arrival-OFF.zip", "ORIGINS-Canonical-Class-OFF.zip", "ORIGINS-Canonical-Room-Authority-OFF.zip", "ORIGINS-Iceglass-Observation-Private.zip", "ORIGINS-Canonical-Solo-Admission-OFF.zip", "ORIGINS-Canonical-Tools-OFF.zip", "ORIGINS-Canonical-Workshops-OFF.zip", "ORIGINS-Canonical-Frostpine-OFF.zip", "ORIGINS-Canonical-Stormfern-OFF.zip", "ORIGINS-Canonical-Blackglass-Copper-OFF.zip", "ORIGINS-Canonical-Starter-Service-OFF.zip", "ORIGINS-Canonical-Repair-Kit-OFF.zip", "ORIGINS-Canonical-Drills-OFF.zip", "ORIGINS-Canonical-Discovery-OFF.zip", "ORIGINS-Canonical-Expedition-XP-OFF.zip", "ORIGINS-Canonical-Talents-OFF.zip", "ORIGINS-Canonical-Rift-Ring-OFF.zip", "ORIGINS-Articuno-Waterworks-OFF.zip"]
  assert.equal(PACK_LIST_ENABLED.test(observed),true)
  verifyEnabledNames(observed,exactExpected)
  assert.throws(()=>verifyEnabledNames(observed,exactExpected.slice(1)))
})

test('only literal Skinning holder absence is admitted, never other missing holders or gate zero',async()=>{
  const {ABSENT_SKINNING,verifySkinningHolderAbsent}=await import('./arrival_wayfinding_inert_solo.mjs')
  assert.equal(ABSENT_SKINNING,"Can't get value of owrp_gate for #skinning; none is set")
  verifySkinningHolderAbsent("[03:16:30] [Server thread/INFO]: Can't get value of owrp_gate for #skinning; none is set")
  for(const wrong of [
    "Can't get value of owrp_gate for #articuno; none is set",
    "Can't get value of other for #skinning; none is set",
    "Unknown scoreboard objective 'owrp_gate'",
    '#skinning has 0 [owrp_gate]','#skinning has 1 [owrp_gate]',
  ]) assert.throws(()=>verifySkinningHolderAbsent(wrong))
  assert.throws(()=>verifyLoadedGateOff("Can't get value of owrp_gate for #articuno; none is set",'#articuno','owrp_gate'))
  verifyLoadedGateOff('#articuno has 0 [owrp_gate]','#articuno','owrp_gate')
})
