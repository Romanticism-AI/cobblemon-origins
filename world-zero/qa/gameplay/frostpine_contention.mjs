// Two simultaneous non-op Java client connections on the disposable loopback
// vanilla server. Console placement is setup, not evidence of walking. The
// runner may use offline-mode; this is not Microsoft authentication testing.
const A='QAArticuno';
const B='QAArticuno2';
const HOME=[-1175.5,116,-501.5];
const STANCE=[-1252.5,107,-433.5]; // shoulder feet centre
const MARK=[-1252.19,107,-433.5]; // exact canonical interaction offset
const NODE='#ft_shoulder';
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const distance=(p,[x,y,z])=>p?Math.hypot(p.x-x,p.y-y,p.z-z):Infinity;
const timber=b=>b.inventory.items().filter(i=>i.name==='stick').reduce((sum,i)=>sum+i.count,0);

export async function frostpineContention({bot,rival,command,score,check,waitUntil}) {
  check(bot.username===A && rival.username===B,'same-realm isolated test actors');
  check(bot.game.gameMode==='adventure' && rival.game.gameMode==='adventure','normal Adventure clients');
  const read=(b,objective)=>score(b.username,objective);
  const node=objective=>score(NODE,objective);
  const want=(b,objective,value)=>waitUntil(async()=>(await read(b,objective))===value,
                                            `${b.username} ${objective}=${value}`);
  const wantNode=(objective,value,ms=15000)=>waitUntil(async()=>(await node(objective))===value,
                                             `${NODE} ${objective}=${value}`,ms);
  const aCount=timber(bot), bCount=timber(rival);
  check(await read(bot,'owz_realm')===1 && await read(rival,'owz_realm')===1,'same canonical realm');
  check(await read(bot,'owze_dur')===12 && !rival.inventory.items().some(i=>i.name==='wooden_axe'),
        'first player verified repair, second has no issued tool yet');
  check(bCount===0,'second client starts with no timber');
  await sleep(400);
  rival.chat('/trigger owxt_tool set 1');
  await want(rival,'owze_dur',12);
  const ids=[await read(bot,'owze_id'),await read(rival,'owze_id')];
  check(ids.every(x=>Number.isInteger(x)&&x>0) && ids[0]!==ids[1],
        'both worker IDs issued natively and distinct');
  for (const b of [bot,rival]) {
    await waitUntil(()=>b.inventory.items().find(i=>i.name==='wooden_axe'),`${b.username} earned Stillwing axe`);
    await b.equip(b.inventory.items().find(i=>i.name==='wooden_axe'),'hand');
    await waitUntil(()=>b.heldItem?.name==='wooden_axe',`${b.username} equipped axe`);
  }
  async function at(b,xyz) {
    await command(`tp ${b.username} ${xyz.join(' ')}`);
    await waitUntil(()=>distance(b.entity.position,xyz)<.2,`${b.username} positioned at reviewed feet`);
  }
  const lookup=b=>Object.values(b.entities).find(e=>e.name==='interaction'&&distance(e.position,MARK)<.22);
  async function swing(b) {
    const e=await waitUntil(()=>lookup(b),`${b.username} sees canonical interaction entity`);
    check(distance(b.entity.position,STANCE)<.78,`${b.username} is still inside the real harvest stance`);
    await b.lookAt(e.position.offset(0,.58,0),true);
    b.attack(e);
  }
  async function reject(b,message) {
    const seen=[];
    // Protocol 1.21.1 delivers title actionbars as a dedicated packet.
    // Capture the real server response before swinging; absence of wear
    // alone wouldn't demonstrate that a competing attack reached the node.
    const packet=data=>seen.push(JSON.stringify(data));
    const action=msg=>seen.push(String(msg));
    b._client.on('action_bar',packet);
    b.on('actionBar',action);
    try {
      await swing(b);
      await waitUntil(()=>seen.some(line=>line.includes(message)),`${b.username} received ${message}`,3800);
    } finally {
      b._client.off('action_bar',packet);
      b.off('actionBar',action);
    }
  }

  try {
    const [x,y,z]=STANCE;
    await at(bot,[x,y,z-.32]);
    await at(rival,[x,y,z+.32]);
    await waitUntil(()=>lookup(bot)&&lookup(rival),'both clients observe same reviewed node');
    check(lookup(bot).id===lookup(rival).id,'same native server entity ID on both client connections');
    await wantNode('owxft_due',0,45000);
    await wantNode('owxft_owner',0);
    await swing(bot);
    await want(bot,'owze_dur',11);
    await wantNode('owxft_owner',ids[0]);
    await wantNode('owxft_hits',1);
    await reject(rival,'Claimed by another worker');
    check(await read(rival,'owze_dur')===12 && timber(rival)===bCount,'blocked worker spent no wear and received no timber');
    await wantNode('owxft_owner',ids[0]);
    await wantNode('owxft_hits',1);
    check(timber(bot)===aCount,'first hit alone paid no timber');
    for(const wear of [10,9]) {
      await sleep(420);
      await swing(bot);
      await want(bot,'owze_dur',wear);
    }
    await waitUntil(()=>timber(bot)===aCount+1,'one exclusive timber award to first claimant');
    check(timber(rival)===bCount,'no duplicate award to competitor');
    await wantNode('owxft_owner',0);
    await waitUntil(async()=>(await node('owxft_due'))>0,'native recovery started after accepted harvest');
    await reject(rival,'Frostpine source');
    check(await read(rival,'owze_dur')===12 && timber(rival)===bCount,'cooldown retry paid and debited nothing');

    // Allow the authored 600 ticks to elapse normally. Never set game time,
    // delete the marker, or write the owner/cooldown/award objectives.
    await wantNode('owxft_due',0,45000);
    await swing(rival);
    await want(rival,'owze_dur',11);
    await wantNode('owxft_owner',ids[1]);
    await wantNode('owxft_hits',1);
    await reject(bot,'Claimed by another worker');
    check(await read(bot,'owze_dur')===9 && timber(bot)===aCount+1,'reverse contest also protects the new owner');
    for(const wear of [10,9]) {
      await sleep(420);
      await swing(rival);
      await want(rival,'owze_dur',wear);
    }
    await waitUntil(()=>timber(rival)===1,'one legitimate rival timber after natural recovery');
    check(timber(bot)===aCount+1,'no original-owner award on rival harvest');
  } finally {
    await at(rival,HOME);
    await at(bot,HOME);
  }
  return {simultaneousClientConnections:2,sharedInteractionEntity:true,
          firstHitReserved:true,secondHitRejectedByServer:true,blockedWear:0,blockedTimber:0,
          firstHarvestExclusive:true,cooldownRejection:true,naturalRegrowth:true,
          reverseContestProtected:true,secondHarvestExclusive:true,
          operatorWaypointPlacement:true,realWalkingVerified:false,
          microsoftAuthenticationProved:false};
}
