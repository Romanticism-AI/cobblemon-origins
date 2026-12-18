import assert from 'node:assert/strict';
const N='origins_private_shore_pith:operator/';
const BANK=[-1286.5,105,-439.5], HOME=[-1175.5,116,-501.5];
export async function shoreCookFieldProvision({bot,score,command,enable,waitUntil,consoleLine,logIndex,at,ledger,amount}) {
  const who=bot.username, baseline=await ledger();
  const due=()=>score(who,'owcp_due');
  const clock=()=>score('#clock','owxsh_now');
  const practices=()=>score(who,'owxsh_pract');
  assert.equal(await practices(),3);
  assert.equal(await score('#armed','owcp_gate'),0);
  assert.equal(amount(),4);
  let index=0;
  async function observeEffect(present) {
    const msg='QA_COOK_BREATH_'+(++index), from=logIndex();
    command(`execute ${present?'if':'unless'} data entity ${who} active_effects[{id:"minecraft:water_breathing"}] run say ${msg}`);
    await consoleLine(from,line=>line.includes(msg),'native effect '+present);
  }
  async function input(expected,accepted=true) {
    const messages=[];
    const capture=m=>messages.push(String(m));
    bot.on('messagestr',capture);
    try {
      if(accepted) await waitUntil(async()=>await score(who,'owcp_meal')===0,'native meal trigger armed');
      bot.chat('/trigger owcp_meal set 1');
      await waitUntil(()=>messages.some(line=>line.includes(expected))&&
        (!accepted||messages.some(line=>line.includes('Triggered [owcp_meal] (set value to 1)'))),expected);
    } finally {bot.off('messagestr',capture);}
  }
  await at(BANK);
  await input('You cannot trigger this objective yet',false);
  await observeEffect(false);
  await enable(N+'arm_field_provision');
  await waitUntil(async()=>await score('#armed','owcp_gate')===1,'exact bank arm');
  await at(HOME);
  await waitUntil(async()=>await score(who,'owcp_meal')===null,'out of service scope disabled');
  await input('You cannot trigger this objective yet',false);
  assert.equal(amount(),4);
  await at(BANK);
  try{
    await observeEffect(false);
    const before=await clock();
    await input('one Cake spent for 10 seconds');
    await observeEffect(true);
    await waitUntil(()=>amount()===3,'one model-423245 native debit');
    const first=await due(), after=await clock();
    assert.ok(first-before>=900&&first-after<=900);
    await input('Field provision is still recovering. No Cake spent.');
    assert.equal(await due(),first); assert.equal(amount(),3);
    await waitUntil(async()=>await clock()>=first,'natural 900 tick field cooldown',65000);
    await observeEffect(false);
    await input('one Cake spent for 10 seconds');
    await observeEffect(true);
    await waitUntil(()=>amount()===2,'second real Cake debit after natural cooldown');
    assert.ok(await due()>first);
    assert.deepEqual(await ledger(),baseline); assert.equal(await practices(),3);
    return {twoAuthenticCakesSpent:true,oneCakePerServedEffect:true,scopeAndOffDenied:true,
      cooldownRefusedWithoutDebit:true,cooldownTicks:900,recastAfterRealTicks:true,
      cookTallyAndProgressionUnchanged:true,nativeWaterBreathingOnly:true,swimOrCombatNotClaimed:true};
  } finally {
    await enable(N+'disarm_field_provision');
    assert.equal(await score('#armed','owcp_gate'),0);
  }
}
