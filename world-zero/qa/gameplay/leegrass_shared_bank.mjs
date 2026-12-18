import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {setTimeout as sleep} from 'node:timers/promises';
export const LEEGRASS_BANK_SHA='1f58c7febba46247bf322123c71191e1413f09801a3da18062ce0d3fface109d';
export const LEEGRASS_BANK_PACK='ORIGINS-Canonical-Stormfern-OFF.zip';
const N='origins_canonical_stormfern:operator/';
export const LEEGRASS_BANK_PROOF='9a99e0dd7e301305fc60aca8939d4959063544933a5d0e5c72a5d39ea40e1b0a';
const HOME=[672.5,79,290.5], ROAD=[779.5,72,410.5], EARLY=[779.5,73,419.5], BANK=[944.5,71,570.5];
const BANK_RIVAL=[944.5,71,570.5-.32];
const M={leegrass:[779.17,73,419.5],bank:[944.17,71,570.5]};
const clockObject='owxsf_time';
const yard=['owzp_class','owzp_lv','owzp_xp','owzp_pt','owrp_rank2','owxw_r2'];
const unrelated=['ocs_ctl','owxb_gate','owxw_xp_gate'];
export async function prepareLeegrassBank({command,enable,score,waitUntil}) {
  assert.equal(await score('#armed','owxsf_gate'),0);
  assert.equal(await score('#early','owxsf_early'),0);
  await enable('origins_canonical_tool_issue:operator/arm');
  command('forceload add 923 567 944 580');
  command('forceload add 778 419');
  try {
    for(const action of ['plant','plant_leegrass']) {
      for(let i=0;i<12;i++){
        try {await enable(N+action); break;}
        catch (e) {if(i===11||!String(e).includes('returned 0')) throw e; await sleep(350);}
      }
      assert.equal(await score('#early','owxsf_early'),0,'normal/early planting must not arm early node');
    }
    await enable(N+'arm');
    assert.equal(await score('#early','owxsf_early'),0,'original arm leaves early gate OFF');
    await enable(N+'arm_leegrass');
    await waitUntil(async()=>await score('#early','owxsf_early')===1,'scoped early face armed');
  } finally {
    command('forceload remove 923 567 944 580');
    command('forceload remove 778 419');
  }
}
function centered(p){return [p[0]+.5,p[1],p[2]+.5];}
function dist(p,a){return p?Math.hypot(p.x-a[0],p.y-a[1],p.z-a[2]):Infinity;}
const data=i=>i?.componentMap?.get('custom_data')?.data?.value?.origins_realm_harvest?.value;
const model=i=>i?.componentMap?.get('custom_model_data')?.data;
const shears=i=>i?.name==='shears'&&model(i)===423230&&data(i)?.realm?.value===2&&data(i)?.tool?.value===1;
const fiber=i=>i?.name==='string'&&model(i)===423231&&data(i)?.realm?.value===2&&data(i)?.gather?.value===1;
function stock(bot){return bot.inventory.items().filter(fiber).flatMap(i=>Array(i.count).fill(data(i)?.quality?.value));}
export function readLeegrassSharedPlan(bytes) {
  assert.equal(createHash('sha256').update(bytes).digest('hex'),LEEGRASS_BANK_PROOF,'exact standalone Moss Fold witness');
  const proof=JSON.parse(bytes);
  assert.equal(proof.regionSha256,'6f06b0b85a416151e74441c602765621a6782168db459ad493959773c0efc9a9');
  assert.equal(proof.clientOrServerTested,false);
  assert.equal(proof.sharedCanonicalPool,'Rushwater Bank');
  assert.equal(proof.qualityCap,1);
  assert.equal(proof.independentRespawn,false);
  assert.deepEqual(centered(proof.feet),EARLY);
  assert.deepEqual(centered(proof.branchToOriginalTrail[0]),EARLY);
  assert.deepEqual(centered(proof.branchToOriginalTrail.at(-1)),ROAD);
  assert.equal(proof.branchToOriginalTrail.length,10);
  for(let i=1;i<proof.branchToOriginalTrail.length;i++) {
    const [x,y,z]=proof.branchToOriginalTrail[i], [a,b,c]=proof.branchToOriginalTrail[i-1];
    assert.ok(Math.abs(x-a)+Math.abs(z-c)===1&&Math.abs(y-b)<=1);
  }
  return proof;
}
export async function leegrassSharedBank({first,second,proof,command,score,waitUntil,enable,confirmStance}) {
  assert.deepEqual(centered(proof.feet),EARLY);
  const [a,b]=[first.bot,second.bot], id=bot=>score(bot.username,'owrh_id');
  assert.notEqual(a.username,b.username);
  const current=bot=>Promise.all(yard.map(o=>score(bot.username,o)));
  const sideState=()=>Promise.all(['shelf','clay'].flatMap(s=>['hits','owner','ready'].map(o=>score('#sf_'+s,'owxsf_'+o))));
  const gates=()=>Promise.all(unrelated.map(o=>score(o==='owxw_xp_gate'?'#onboard':'#armed',o)));
  const before=await Promise.all([current(a),current(b)]), untouched=await sideState(), ambient=await gates();
  assert.deepEqual(ambient,[0,0,0]);
  const read=o=>score('#sf_bank','owxsf_'+o), clock=()=>score('#now',clockObject);
  const state=async()=>Object.fromEntries(await Promise.all(['owner','hits','origin','until','ready','last']
    .map(async o=>[o,await read(o)])));
  const wear=bot=>score(bot.username,'owrh_uses2');
  async function at(bot,pos) {
    command('tp '+bot.username+' '+pos.join(' '));
    await waitUntil(()=>dist(bot.entity?.position,pos)<.18&&bot.entity.onGround,'real reviewed stance '+pos);
    await confirmStance(bot.username,pos);
  }
  async function marker(bot,face) {
    return waitUntil(()=>Object.values(bot.entities).find(e=>e.name==='interaction'&&dist(e.position,M[face])<.15),
      bot.username+' exact native '+face+' marker');
  }
  async function hit(bot,face) {
    const node=await marker(bot,face);
    await bot.lookAt(node.position.offset(0,.58,0),true); bot.attack(node);
  }
  async function denial(bot,face,text,after) {
    const observed=[];
    const handler=p=>observed.push(JSON.stringify(p));
    bot._client.on('action_bar',handler);
    try {
      await hit(bot,face);
      await waitUntil(()=>observed.some(msg=>msg.includes(text)),bot.username+' native '+face+' denial: '+text,2500);
      assert.deepEqual(await state(),after,'denial must not mutate shared owner/hits/origin/lease/deadline');
    } finally { bot._client.off('action_bar',handler); }
  }
  for(const bot of [a,b]){
    assert.equal(await score(bot.username,'owz_realm'),2);
    assert.equal(await score(bot.username,'owpa_home'),2);
    assert.equal(bot.game.gameMode,'adventure');
    assert.equal(bot.inventory.items().length,0);
    await at(bot,HOME);
    await waitUntil(async()=>await score(bot.username,'owxt_tool')===0,'ordinary issue trigger');
    bot.chat('/trigger owxt_tool set 1');
    await waitUntil(async()=>await wear(bot)===12,'native starter Shears wear');
    const tool=await waitUntil(()=>bot.inventory.items().find(shears),'exact genuine Stormkeeper Shears');
    await bot.equip(tool,'hand');
    await waitUntil(()=>shears(bot.heldItem),'issued Shears in actual main hand');
    assert.deepEqual(stock(bot),[]);
  }
  const aid=await id(a), bid=await id(b);
  assert.ok(aid>0&&bid>0&&aid!==bid);
  await at(a,ROAD); // disclosed teleport to signed road, then separate signed work feet.
  await at(a,EARLY); await at(b,BANK_RIVAL);
  assert.notEqual((await marker(a,'leegrass')).id,(await marker(b,'bank')).id);
  assert.equal(await read('ready'),0); assert.equal(await read('owner'),0);
  await hit(a,'leegrass');
  await waitUntil(async()=>await read('hits')===1,'first authentic Leegrass cut');
  assert.equal(await wear(a),11);
  const firstCut=await state();
  assert.deepEqual([firstCut.owner,firstCut.origin,firstCut.hits,firstCut.ready],[aid,2,1,0]);
  await denial(b,'bank','Claimed by another worker',firstCut);
  assert.equal(await wear(b),12); assert.deepEqual(stock(b),[]);
  // No cross-face payout or inherited partial: move exact same owner while the live lease remains.
  await at(a,[BANK[0],BANK[1],BANK[2]+.32]);
  assert.ok(await clock()<firstCut.until,'same-owner cross-face attempt before natural expiry');
  await hit(a,'bank'); await sleep(300);
  assert.ok(await clock()<firstCut.until,'same-owner rejection observed before expiry');
  assert.deepEqual(await state(),firstCut);
  assert.equal(await wear(a),11); assert.deepEqual(stock(a),[]);
  await waitUntil(async()=>await clock()>=firstCut.until&&await read('owner')===0,'natural original lease expiry',8500);
  assert.deepEqual([await read('hits'),await read('origin'),await read('ready')],[0,0,0]);
  await at(a,EARLY);
  let beforeThird;
  for(let n=1;n<=3;n++){
    if(n===3) beforeThird=await clock();
    await hit(a,'leegrass');
    await waitUntil(async()=>await wear(a)===11-n,'actual Leegrass wear '+n);
    if(n<3){
      assert.equal(await read('hits'),n);
      const last=await read('last');
      await waitUntil(async()=>await clock()>=last+8,'real quality-window timing');
    }
  }
  await waitUntil(()=>stock(a).length===1,'native Leegrass fiber payout');
  assert.deepEqual(stock(a),[1]); assert.deepEqual(stock(b),[]);
  const exhausted=await state();
  assert.deepEqual([exhausted.owner,exhausted.hits,exhausted.origin],[0,0,0]);
  const observed=await clock();
  assert.ok(exhausted.ready-observed>470&&exhausted.ready-observed<=500&&
    exhausted.ready-beforeThird>=500,'native +500 deadline on exact completion tick bracket');
  await denial(b,'bank','Stormfern patch',exhausted);
  assert.equal(await wear(b),12); assert.deepEqual(stock(b),[]);
  await waitUntil(async()=>await clock()>=exhausted.ready&&await read('ready')===0,'natural shared Bank growth',55000);
  assert.ok(await clock()>=exhausted.ready);
  for(let n=1;n<=3;n++){
    await hit(b,'bank');
    await waitUntil(async()=>await wear(b)===12-n,'actual original Bank wear '+n);
    if(n<3) {
      assert.deepEqual([await read('owner'),await read('origin'),await read('hits')],[bid,1,n]);
      const last=await read('last'); await waitUntil(async()=>await clock()>=last+8,'real original quality timing');
    }
  }
  await waitUntil(()=>stock(b).length===1,'normal original Bank actually pays again');
  assert.ok([1,2,3].includes(stock(b)[0])); assert.deepEqual(stock(a),[1]);
  const back=await state();
  await denial(a,'leegrass','Stormfern patch',back);
  assert.deepEqual(await Promise.all([current(a),current(b)]),before);
  assert.deepEqual(await sideState(),untouched);
  assert.deepEqual(await gates(),ambient);
  await enable(N+'disarm_leegrass');
  assert.equal(await score('#early','owxsf_early'),0);
  assert.equal(await score('#armed','owxsf_gate'),1);
  assert.equal(await read('ready'),back.ready,'disarming early leaves original cooldown intact');
  await enable(N+'disarm');
  await enable('origins_canonical_tool_issue:operator/disarm');
  return {privateExactSharedBank:true,legitimateIssuedShears:true,firstWorkerReservation:true,
    competitorBlockedAtOriginal:true,sameOwnerCannotTransferPartial:true,nativeQ1:stock(a),bankNativeGrades:stock(b),
    nativeSharedDeadline:exhausted.ready,naturalDefinitionTicks:500,completionClockBracket:[beforeThird,observed],
    oldBankClipsAfterNaturalRegrowth:true,earlyInheritsOriginalBankDepletion:true,otherFacesAndRanksUnchanged:true,
    canonicalRoomAndOtherRealmsUnchanged:true,explicitDisarmPreservedDeadline:true,
    setupTeleportsToSignedRoadAndStances:true,wholeRouteWalked:false,authenticationTested:false};
}
