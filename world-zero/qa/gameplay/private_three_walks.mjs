import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {requireSplitreedResult} from './splitreed_native.mjs'

export const tripleMarker='Three-Expansion-Offline-Proof.json'
const proof='a974c1b82bab140f48a5fbe9f881d6ce7e5eac8575083e11320d74a3f6e7096d'
const geometry='a9b9f8f0c280701109ef1e0399f4660897556c5a722e1c3ffbb8466e3915877e'
const archive='88cf4330d5d3b1af75774bd7a209162b8644c12eb2146314fb2dbf5766b01a42'
const source='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
const level='e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0'
const regions=Object.freeze({
  'region/r.-3.4.mca':'31350ce557a3dceb2d5808920adb28bd4a490076e289431602bb8b7074cda8b2',
  'region/r.-4.-2.mca':'52f56e73a590b748e47e6d2ffea0ecf75d06aa603566d828cce7184efda616be',
  'region/r.1.1.mca':'88926378a3c7efa7448bd5259a9c7be16bdf2f35ffe3535388d0c71f3673cab6',
})
const sha=bytes=>createHash('sha256').update(bytes).digest('hex')

export function verifyPrivateThree({selected,exists,read}) {
  assert.equal(exists(tripleMarker),selected,'three-region terrain requires its own explicit geometry scope')
  if(!selected)return
  const bytes=read(tripleMarker)
  assert.equal(sha(bytes),proof,'exact three-region offline proof')
  const p=JSON.parse(bytes)
  assert.equal(p.sourceRehearsal,source)
  assert.equal(p.geometrySha256,geometry)
  assert.equal(p.officialMojangOfflineDecode,true)
  assert.equal(p.combinedNativePlayVerified,false)
  assert.equal(p.originalRimefoldNoTalus,true)
  assert.deepEqual(Object.fromEntries(Object.entries(p.changedRegions).map(([n,d])=>[n,d.candidateRegion])),regions)
  assert.equal(p.disposableCompare.literalUnchangedRegions,39)
  assert.equal(p.disposableCompare.retainedRuntimePackCount,17)
  assert.equal(p.disposableCompare.originalLevelDatSha256,level)
  assert.equal(p.disposableCompare.newLaunchAuthority,false)
  assert.equal(p.disposableCompare.serverStarted,false)
  assert.equal(p.disposableCompare.noStagedServerJar,true)
  return {overlaySha256:archive,geometrySha256:geometry,offlineProofSha256:proof,sourceZipSha256:source,
    unchangedRegions:39,exactCanonicalVanillaPacks:17,changedRegions:regions,originalRimefoldNoTalus:true,
    receipts:{previousDual:p.dualOnlyNativeReceipt,previousIsolated:Object.fromEntries(
      Object.entries(p.changedRegions).map(([n,d])=>[n,d.isolatedNativeReceipt]))}}
}

export function requireThreeWalks(r) {
  assert.deepEqual(r.realmProfiles,['Articuno Hunter','Zapdos Rogue','Moltres Mage'])
  assert.equal(r.samePlayerCrossedKingdoms,false)
  assert.equal(r.independentlyPlacedRealmProfiles,true)
  assert.equal(r.roomAndSurveyGatesOff,true)
  assert.equal(r.optionalPacksLoaded,false)
  assert.deepEqual(r.provenance.changedRegions,regions)
  assert.deepEqual([r.rimefold.outward.walkedEdges,r.rimefold.returned.walkedEdges,r.rimefold.forcedCorrections],[305,215,0])
  assert.deepEqual(r.rimefold.gatesBefore,r.rimefold.gatesAfter)
  for(const key of ['outbound:-1585,83,-622','return:-1690,95,-634','outbound:-1652,105,-717','return:-1640,86,-683'])
    assert.ok(r.rimefold.visited[key],key)
  requireSplitreedResult(r.splitreed)
  assert.deepEqual([r.kilnward.outward.walkedEdges,r.kilnward.returned.walkedEdges,r.kilnward.forcedCorrections],[197,279,0])
  assert.deepEqual(r.kilnward.gatesBefore,r.kilnward.gatesAfter)
  assert.ok(r.kilnward.visited['outbound:-1129,135,2330']&&r.kilnward.visited['return:-1132,131,2230'])
  assert.deepEqual(Object.keys(r.kilnward.rays).sort(),['cooled basalt levee','fractured basalt plug','ochre dry vent lip'])
  assert.ok(Object.values(r.kilnward.rays).every(x=>x.firstHit&&x.lookAwayRejected))
  assert.deepEqual([r.rimefold.setupTeleport,r.splitreed.setupTeleport,r.kilnward.setupTeleport],
    [[-1689.5,95,-633.5],[919.5,69,615.5],[-1131.5,131,2230.5]])
}
