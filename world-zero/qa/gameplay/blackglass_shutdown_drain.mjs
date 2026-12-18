import assert from 'node:assert/strict'

const EAST = [-1175,101,2072]
const dimensions=['overworld','the_nether','the_end']
const minTicks=120

// Normal server ticks only. The console calls below read state, never request a chunk
// ticket, run a save/flush, change time, or mutate progress. Use only on this private route.
export async function observeBlackglassShutdownDrain({command,consoleLine,logIndex,waitUntil,score,plan,username,campaign}) {
  assert.deepEqual(plan.checkpointFeet.old_east_contact,EAST)
  assert.equal(username,'QAMoltres')
  assert.equal(campaign.rejoinPersistedAtOriginalEastRoad,true)
  assert.equal(campaign.physicalInventoryUnchanged,true)
  const expect=async(cmd,regex,label)=>{
    const from=logIndex()
    command(cmd)
    const line=await consoleLine(from,l=>regex.test(l),label,3000)
    return line.match(regex)
  }
  const players=async()=>Number((await expect('list',/There are (\d+) of a max of \d+ players online:.*$/,'native empty server'))[1])
  const time=async()=>Number((await expect('time query gametime',/The time is (\d+)$/,'native world game ticks'))[1])
  const loaded=async()=> (await expect('execute in minecraft:overworld if loaded '+EAST.join(' '),/Test (passed|failed)$/,'read-only signed east chunk load state'))[1]==='passed'
  const forceLoads=async()=>{
    for(const d of dimensions) {
      const reply=await expect('execute in minecraft:'+d+' run forceload query',
        /(?:No force loaded chunks were found in minecraft:[a-z_]+|(?:A force loaded chunk|\d+ force loaded chunks) (?:was|were) found in minecraft:[a-z_]+ at: .+)$/,
        'read-only forced chunks in '+d)
      assert.equal(reply[0],'No force loaded chunks were found in minecraft:'+d)
    }
    return dimensions.map(d=>'minecraft:'+d)
  }
  const checkState=async()=>{
    for(const [actor,obj] of [['#armed','owca_gate'],['#armed','owpa_gate'],['#survey','owsuv_gate'],
      ['#armed','owhl_gate'],['#armed','ocs_ctl'],['#room_blackglass','ocs_ctl']]) assert.equal(await score(actor,obj),0,obj)
    const saved={}
    for(const [obj,val] of [['owz_realm',3],['owpa_home',3],['owzp_class',4],['owzp_lv',6],['owzp_xp',15],
      ['owzp_pt',5],['owsuv_step',3],['owhl_stage',3],['owhl_slots',0],['owhl_mass',0]]) {
      saved[obj]=await score(username,obj)
      assert.equal(saved[obj],val,'unchanged signed profile '+obj)
    }
    return saved
  }
  const start=await time()
  assert.equal(await players(),0)
  const initiallyLoaded=await loaded()
  const emptyForcedDimensions=await forceLoads()
  const saved=await checkState()
  let last=start
  let observedEmptySamples=1
  let lastSample=0
  let finalLoaded=initiallyLoaded
  await waitUntil(async()=>{
    if(Date.now()-lastSample<250)return false
    lastSample=Date.now()
    assert.equal(await players(),0)
    observedEmptySamples++
    const now=await time()
    assert.ok(now>=last,'native clock must not rewind')
    last=now
    if(now-start<minTicks)return false
    finalLoaded=await loaded()
    return !finalLoaded
  },'normal zero-player chunk drain before private Blackglass shutdown',28000)
  assert.deepEqual(await forceLoads(),emptyForcedDimensions)
  assert.deepEqual(await checkState(),saved)
  assert.equal(await players(),0)
  assert.equal(await loaded(),false)
  return {startGameTick:start,finishGameTick:last,elapsedGameTicks:last-start,observedEmptySamples,
    initialEastChunkLoaded:initiallyLoaded,finalEastChunkLoaded:false,
    witnessedEastChunkBecameUnloaded:initiallyLoaded,emptyForcedDimensions,observedOfflineScoresUnchanged:true,
    saveFlushIssued:false,serverTickModeChanged:false}
}
