// Coordinates match realms 2 and 3 of canonical_exploration_xp.binding.
// Console positions the bot only and operates the test gate, not its ledger.
const ZAPDOS = [
  {name:'Reedglass Sluice', feet:[1534,69,672], floor:'stone_bricks'},
  {name:'Reedglass Sluice', feet:[1520,68,667], floor:'stone_bricks'},
  {name:'Reedglass Sluice', feet:[1509,69,672], floor:'stone_bricks'},
  {name:'Fulgar Runworks', feet:[2381,113,227], floor:'tuff_bricks'},
  {name:'Fulgar Runworks', feet:[2402,115,219], floor:'polished_tuff'},
  {name:'Fulgar Runworks', feet:[2417,113,227], floor:'stone_bricks'},
  {name:'Fulgar Runworks', feet:[2425,113,238], floor:'tuff_bricks'},
];
const MOLTRES = [
  {name:'Cinderline Quarry', feet:[-1755,96,1249], floor:'tuff_bricks'},
  {name:'Cinderline Quarry', feet:[-1727,94,1247], floor:'polished_tuff'},
  {name:'Cinderline Quarry', feet:[-1698,95,1249], floor:'blackstone'},
  {name:'Blackglass Hoist', feet:[-1208,101,2053], floor:'andesite'},
  {name:'Blackglass Hoist', feet:[-1223,96,2024], floor:'polished_tuff'},
  {name:'Blackglass Hoist', feet:[-1198,92,1991], floor:'blackstone'},
  {name:'Blackglass Hoist', feet:[-1175,101,2071], floor:'tuff'},
];
const XP = [3,6,10,15,21,28,36,45];
const sleep = ms => new Promise(resolve => setTimeout(resolve,ms));

export const zapdosExpedition = context => expedition(context, {username:'QAZapdos',realm:2,uses:11,stops:ZAPDOS});
// In the private Fulgar suite, stop at level 6 without visiting Fulgar or earning level 7.
export const zapdosEarnFulgarLevel = (context,username) => {
  if (!['QAZapdos','QAFulgar2'].includes(username)) throw Error('unexpected Fulgar actor');
  return expedition(context, {username,realm:2,uses:11,stops:ZAPDOS,limit:3});
};
// Private Backwater: exactly one ordinary Reedglass survey checkpoint after actual paid Lv3.
export const zapdosEarnBackwaterLevel = (context,username='QAZapdos') => {
  if(username!=='QAZapdos')throw Error('unexpected Backwater actor');
  return expedition(context,{username,realm:2,uses:11,stops:ZAPDOS,limit:1});
};
export const moltresExpedition = (context,username='QAMoltres') => {
  if(!['QAMoltres','QACrownRunner'].includes(username)) throw Error('unexpected Moltres expedition actor')
  return expedition(context, {username,realm:3,uses:10,stops:MOLTRES,dungeonRooms:['cinderline','blackglass']})
};

export const moltresEarnHoistLevel = (context,username='QAMoltres') => {
  if(username!=='QAMoltres') throw Error('unexpected Blackglass L6 actor')
  return expedition(context, {username,realm:3,uses:10,stops:MOLTRES,
    dungeonRooms:['cinderline','blackglass'],limit:3})
};
export function nextSurveyGuide(stops,limit) {
  if(!Number.isInteger(limit)||limit<1||limit>stops.length)throw Error('invalid native survey prefix length');
  return limit===stops.length?['All seven survey checkpoints are recorded.']:[`Checkpoint ${limit+1}/${stops.length}`,stops[limit].name];
}
async function expedition({bot, home, command, enable, score, check, waitUntil, verifyFloor, checkpoint},
                          {username, realm, uses, stops, dungeonRooms=[],limit=stops.length}) {
  check(bot.username===username&&bot.game.gameMode==='adventure','only the unprivileged native realm profile');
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
  check(await value('owxw_r'+realm)===4&&await value('owxw_xp_step')===3,'survey follows distinct legitimately paid first service');
  async function noDungeonAuthority() {
    if(!dungeonRooms.length) return;
    check(await score('#armed','ocs_ctl')===0,'room authority remained disabled');
    for (const room of dungeonRooms) check(await score('#room_'+room,'ocs_ctl')===0,'room was not armed by surveying '+room);
    for (const objective of ['ocs_nonce','ocs_stage','ocs_seen'])
      check(((await value(objective))??0)===0,'no admission ticket or room stage earned while surveying');
  }
  await noDungeonAuthority();
  check(await score('#survey','owsuv_gate')===0,'survey gate off by default');
  await expect(0);
  await guide(['The survey is inactive.']);
  await place(stops[0]);
  await sleep(850);
  await expect(0);

  // Arm away from valid checkpoint 1; stage 2 must not grant at level 3.
  await place(stops[1]);
  await enable('origins_canonical_survey:operator/arm');
  await guide(['Checkpoint 1/7',stops[0].name,stops[0].feet.join(', '),'Reconnaissance only.']);
  await sleep(850);
  await expect(0);

  for (const [i,stop] of stops.slice(0,limit).entries()) {
    if(i) await guide([`Checkpoint ${i+1}/7`,stop.name,stop.feet.join(', '),'Reconnaissance only.']);
    await place(stop);
    await waitUntil(async()=>await value('owsuv_step')===i+1,'native survey step '+(i+1));
    await expect(i+1);
    checkpoint?.({checkpoint:i+1,site:stop.name,feet:stop.feet,level:4+i,xp:XP[i+1],
      unspentTalentPoints:3+i,earnedNatively:true});
  }
  await guide(nextSurveyGuide(stops,limit));
  await place(stops[0]);
  await sleep(850);
  await expect(limit);
  check(await value('owrh_uses'+realm)===uses,'recognition did not change the repaired tool');
  await noDungeonAuthority();
  await at(home);
  return {checkpoints:limit, firstSite:stops[0].name, secondSite:limit===stops.length?stops[6].name:null,
    initiallyDisabled:true, skippedStepDenied:true, replayDenied:true, level:3+limit,xp:XP[limit],unspentTalentPoints:2+limit,
    ...(dungeonRooms.length?{dungeonAuthorityUnchanged:true}:{}),xpInjected:false, dungeonClear:false, guardianVictory:false, operatorWaypointPlacement:true, routeWalked:false};
}
