// Coordinates match realm 2 of canonical_exploration_xp.binding (Firecrest).
// Console positions the bot only and operates the test gate, not its ledger.
const STOPS = [
  {name:'Reedglass Sluice', feet:[1534,69,672], floor:'stone_bricks'},
  {name:'Reedglass Sluice', feet:[1520,68,667], floor:'stone_bricks'},
  {name:'Reedglass Sluice', feet:[1509,69,672], floor:'stone_bricks'},
  {name:'Fulgar Runworks', feet:[2381,113,227], floor:'tuff_bricks'},
  {name:'Fulgar Runworks', feet:[2402,115,219], floor:'polished_tuff'},
  {name:'Fulgar Runworks', feet:[2417,113,227], floor:'stone_bricks'},
  {name:'Fulgar Runworks', feet:[2425,113,238], floor:'tuff_bricks'},
];
const XP = [3,6,10,15,21,28,36,45];
const sleep = ms => new Promise(resolve => setTimeout(resolve,ms));

export async function zapdosExpedition({bot, home, command, enable, score, check, waitUntil, verifyFloor}) {
  const username = 'QAZapdos';
  check(bot.username===username&&bot.game.gameMode==='adventure','only the unprivileged native Zapdos profile');
  const value=obj=>score(username,obj);
  async function expect(step) {
    check(((await value('owsuv_step'))??0)===step,'survey ledger matches the actual expected step');
    check(await value('owzp_lv')===3+step&&await value('owzp_xp')===XP[step]&&await value('owzp_pt')===2+step,
      'canonical level, curve and unspent talent point ledger agree');
  }
  async function at([x,y,z]) {
    command(`tp ${username} ${x} ${y} ${z}`);
    await waitUntil(()=>Math.hypot(bot.entity.position.x-x,bot.entity.position.y-y,bot.entity.position.z-z)<.35
       &&bot.entity.onGround,'grounded at approved survey footing');
  }
  async function place({feet:[x,y,z],floor}) {
    await at([x+.5,y,z+.5]);
    await verifyFloor(x,y,z,floor);
  }
  async function guide(mustInclude) {
    const messages=[];
    const collect=msg=>messages.push(msg);
    bot.on('messagestr',collect);
    try {
      bot.chat('/trigger owdsc_journal set 3');
      await waitUntil(()=>messages.some(msg=>mustInclude.every(text=>msg.includes(text))),
        'native survey guide: '+mustInclude.join(' | '));
    } finally { bot.off('messagestr',collect); }
  }
  check(await value('owxw_r2')===4&&await value('owxw_xp_step')===3,'survey follows distinct legitimately paid first service');
  check(await score('#survey','owsuv_gate')===0,'survey gate off by default');
  await expect(0);
  await guide(['The survey is inactive.']);
  await place(STOPS[0]);
  await sleep(850);
  await expect(0);

  // Arm away from valid checkpoint 1; stage 2 must not grant at level 3.
  await place(STOPS[1]);
  await enable('origins_canonical_survey:operator/arm');
  await guide(['Checkpoint 1/7','Reedglass Sluice',STOPS[0].feet.join(', '),'Reconnaissance only.']);
  await sleep(850);
  await expect(0);

  for (const [i,stop] of STOPS.entries()) {
    if(i) await guide([`Checkpoint ${i+1}/7`,stop.name,stop.feet.join(', '),'Reconnaissance only.']);
    await place(stop);
    await waitUntil(async()=>await value('owsuv_step')===i+1,'authenticated-to-fixture survey step '+(i+1));
    await expect(i+1);
  }
  await guide(['All seven survey checkpoints are recorded.']);
  await place(STOPS[0]);
  await sleep(850);
  await expect(7);
  check(await value('owrh_uses2')===11,'recognition did not change the repaired shears');
  await at(home);
  return {checkpoints:STOPS.length, firstSite:STOPS[0].name, secondSite:STOPS[6].name,
    initiallyDisabled:true, skippedStepDenied:true, replayDenied:true, level:10,xp:45,unspentTalentPoints:9,
    xpInjected:false, dungeonClear:false, guardianVictory:false, operatorWaypointPlacement:true, routeWalked:false};
}
