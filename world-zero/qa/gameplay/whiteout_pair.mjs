// Verified optional survey only. All movement placement is fixture setup,
// except the explicitly measured escape along the unchanged dry arrival hall.
const PLAYER_A='QAArticuno', PLAYER_B='QAWhiteout2', VISITOR='QAWhiteoutGuest';
const NS='origins_whiteout_pair', INPUT='owfw_in';
const SURVEY=[
  [[-1794,84,-1091],'andesite',6],
  [[-1783,82,-1076],'polished_tuff',10],
  [[-1770,81,-1057],'andesite',15],
  [[-1450,123,-1902],'andesite',21],
  [[-1450,123,-1885],'polished_tuff',28],
  [[-1431,125,-1872],'andesite',36],
  [[-1445,122,-1919],'cyan_terracotta',45],
];
const VIEWS={
  wall:{seat:[-640,159,-2332],target:[-631,162,-2334],material:'copper_block',label:'Wall Reader'},
  vault:{seat:[-638,159,-2327],target:[-639,169,-2329],material:'packed_ice',label:'Vault Reader'},
};
const PADS={wall:[-632,159,-2330],vault:[-632,159,-2327]};
const HALL=[-641,159,-2329], WAY=[-632,159,-2329], REAR=[-626,159,-2329];
const center=([x,y,z])=>[x+.5,y,z+.5];
const position=p=>[p.x,p.y,p.z];
const distance=(p,[x,y,z])=>p?Math.hypot(p.x-x,p.y-y,p.z-z):Infinity;
const sleep=ms=>new Promise(ok=>setTimeout(ok,ms));
const beforeKeys=['owz_realm','owpa_home','owpa_slot1','owzp_class','owzp_lv','owzp_xp','owzp_pt',
  'owsuv_step','owxw_xp_step','owze_dur','ocs_stage','ocs_nonce'];
const NOT_READY=/cannot trigger this objective yet/i;

async function stopAt({command,waitUntil,confirmStance},bot,p) {
  let idle=Date.now();
  const move=()=>idle=Date.now();
  bot.on('forcedMove',move);
  try {
    command(`tp ${bot.username} ${p.join(' ')}`);
    await waitUntil(()=>distance(bot.entity?.position,p)<.21&&bot.entity.onGround&&Date.now()-idle>375,
      bot.username+' grounded at exact fixture footing',25000);
    await confirmStance(bot.username,p);
  } finally { bot.off('forcedMove',move); }
}
function observe(bot) {
  const lines=[];
  const collect=m=>lines.push(String(m));
  bot.on('messagestr',collect);
  return { lines, stop:()=>bot.off('messagestr',collect) };
}
function textShows(lines,pattern,from=0) { return lines.slice(from).some(l=>pattern.test(l)); }
async function trigger({waitUntil},bot,value,pattern,allowed=true) {
  const inbox=observe(bot);
  try {
    bot.chat('/trigger '+INPUT+' set '+value);
    await waitUntil(()=>textShows(inbox.lines,allowed?/Triggered.*owfw_in/:NOT_READY),
      bot.username+' real native trigger '+value+' allowed='+allowed,4500);
    if (pattern) await waitUntil(()=>textShows(inbox.lines,pattern),bot.username+' feedback '+pattern,4500);
  } finally { inbox.stop(); }
}
function same(block,t,mat) {
  return block?.name===mat&&position(block.position).every((v,i)=>v===t[i]);
}
async function aim({check,waitUntil},bot,view,correct) {
  const p=bot.entity.position,t=view.target;
  const target=correct?p.offset(t[0]+.5-p.x,t[1]+.5-p.y,t[2]+.5-p.z):p.offset(0,1.62,8);
  await bot.lookAt(target,true);
  if(correct) await waitUntil(()=>same(bot.blockAtCursor(14),t,view.material),bot.username+' real first-hit '+view.material,3800);
  else check(!same(bot.blockAtCursor(14),t,view.material),bot.username+' negative client eye ray');
  await sleep(220);
}
function readScore(score,bot,key){return score(bot.username,key).then(v=>v??0);}
async function stillZero(score,check,bot,key){check(await readScore(score,bot,key)===0,bot.username+' has no '+key);}

export async function whiteoutEarnLevel(ctx, limit=SURVEY.length) {
  const {bot,home,score,enable,check,waitUntil,verifyFloor}=ctx;
  const value=k=>readScore(score,bot,k);
  check([PLAYER_A,PLAYER_B].includes(bot.username)&&await value('owxw_r1')===4&&
    await value('owxw_xp_step')===3&&await value('owzp_lv')===3&&await value('owzp_xp')===3&&
    await value('owzp_pt')===2&&await value('owsuv_step')===0,'first service paid with genuine Frostpine repair kit');
  const advanced=[];
  await enable('origins_canonical_survey:operator/arm');
  try {
    for (const [i,[pt,floor,xp]] of SURVEY.slice(0,limit).entries()) {
      await stopAt(ctx,bot,center(pt));
      await verifyFloor(...pt,floor);
      await waitUntil(async()=>await value('owsuv_step')===i+1,bot.username+' native milestone '+(i+1));
      check(await value('owzp_xp')===xp&&await value('owzp_pt')===3+i&&await value('owzp_lv')===4+i,
        bot.username+' genuine cumulative curve checkpoint '+(i+1));
      advanced.push({site:i+1,level:4+i,xp});
    }
    await stopAt(ctx,bot,home);
  } finally {
    await enable('origins_canonical_survey:operator/disarm');
  }
  return { checkPoints:advanced,placementOnly:true,pointsInjected:false,inventoryInjected:false,
    level:3+limit,cumulativeXP:SURVEY[limit-1][2],unspentTalentPoints:2+limit };
}

export async function whiteoutClosedControl(ctx) {
  const {bot,score,check,enable}=ctx;
  check(await score('#armed','owfw_ctl')===0,'private pair layer defaults OFF');
  await stopAt(ctx,bot,center(VIEWS.vault.seat));
  await trigger(ctx,bot,1,null,false);
  await enable(NS+':operator/arm');
  try {
    check(await readScore(score,bot,'owzp_lv')===1,'native foreign-level check uses actual level 1');
    await aim(ctx,bot,VIEWS.vault,true);
    await trigger(ctx,bot,1,null,false);
    await stillZero(score,check,bot,'owfw_run');
    await stillZero(score,check,bot,'owfw_offer');
  } finally {
    await enable(NS+':operator/disarm');
  }
  return { defaultOff:true,offDeniedNativeTrigger:true,level:1,readyDeniedAtLevel1:true };
}

async function moveRetreat(ctx,bot) {
  const {check,waitUntil,confirmStance}=ctx;
  // Start on the real north compare pad; then turn west toward the arrival
  // foyer (not a claim about the Crown Perch, raid entry, or world-scale walk-in).
  const route=[PADS.wall,WAY,HALL,REAR].map(center);
  const report=[];
  let forced=0;
  const correction=()=>forced++;
  bot.on('forcedMove',correction);
  try {
    check(distance(bot.entity.position,route[0])<.22&&bot.entity.onGround,'walk starts from actual comparison stance');
    for (const [i,goal] of route.slice(1).entries()) {
      const p=bot.entity.position.clone(), [x,y,z]=goal;
      const dx=x-p.x,dz=z-p.z,len=Math.hypot(dx,dz),u=dx/len,v=dz/len;
      const expected=[1,9,15][i];
      let advance=0,bad=null,ticks=0;
      const seen=new Set();
      await bot.lookAt(p.offset(dx,1.62,dz),true);
      function cover() {
        const q=bot.entity.position,
          floor=bot.blockAt(q.offset(0,-1,0))?.name,
          dry=q.y===y&&bot.entity.onGround&&floor==='andesite'&&
            bot.blockAt(q)?.name==='air'&&bot.blockAt(q.offset(0,1,0))?.name==='air';
        const sx=q.x-p.x,sz=q.z-p.z;
        advance=sx*u+sz*v;
        if (!dry||Math.abs(sx*v-sz*u)>.42||advance<-.24||advance>len+.48) bad??={feet:position(q),advance,floor,dry};
        if(advance>=len-.19) bot.setControlState('forward',false);
        seen.add(Math.floor(i===0?q.z:q.x));
        ticks++;
      }
      bot.on('physicsTick',cover);
      try {
        bot.setControlState('forward',true);
        await waitUntil(()=>bad||forced||advance>=len-.19,'native Whiteout inner dry walking leg '+i,12500);
        bot.setControlState('forward',false);
        await sleep(175);
      } finally {
        bot.setControlState('forward',false);
        bot.off('physicsTick',cover);
      }
      const result={goal,feet:position(bot.entity.position),expected,ticks,visited:[...seen]};
      check(!bad&&!forced&&distance(bot.entity.position,goal)<.36&&seen.size>=expected+1&&ticks>=expected*3,
        'Whiteout inner dry retreat witness '+JSON.stringify({...result,bad,forced}));
      await confirmStance(bot.username,goal);
      report.push(result);
    }
  } finally {bot.off('forcedMove',correction);}
  check(forced===0,'no player position correction during the measured hall walk');
  return { legs:report, walkedBlocksIncludingBacktrack:25, forcedMoves:forced, scope:'north compare pad → arrival foyer → unchanged rear threshold' };
}

export async function whiteoutPair(ctx) {
  const {wall,vault,outsider,score,enable,check,waitUntil}=ctx;
  const v=(b,key)=>readScore(score,b,key);
  const at=(b,pt)=>stopAt(ctx,b,center(pt));
  const use=(b,n,msg=null,allowed=true)=>trigger(ctx,b,n,msg,allowed);
  async function snapshot(b) {
    const ledger={};
    for(const key of beforeKeys) ledger[key]=await v(b,key);
    const inventory=b.inventory.items().map(it=>[it.slot,it.name,it.count]);
    return {ledger,inventory};
  }
  check(wall.username===PLAYER_A&&vault.username===PLAYER_B&&outsider.username===VISITOR,'two independent Articuno participants and separate foreign native session');
  const a=await snapshot(wall),b=await snapshot(vault),c=await snapshot(outsider);
  for(const state of [a,b]) check(state.ledger.owzp_lv===10&&state.ledger.owzp_xp===45&&state.ledger.owsuv_step===7&&
    state.ledger.owxw_xp_step===3&&state.ledger.owz_realm===1,'both participants progressed normally to Articuno level 10');
  check(c.ledger.owz_realm===2&&await score('#armed','ocs_ctl')===0,'foreign negative control, room authority remains OFF');
  await enable(NS+':operator/arm');
  let retreat;
  try {
    await at(outsider,[-641,159,-2330]);
    await use(outsider,1,null,false);
    await stillZero(score,check,outsider,'owfw_run');
    await at(wall,VIEWS.wall.seat);
    await at(vault,VIEWS.vault.seat);
    for (const [bot,view] of [[wall,VIEWS.wall],[vault,VIEWS.vault]]) {
      await aim(ctx,bot,view,false);
      await use(bot,1,/does not touch the inlay first/);
      await stillZero(score,check,bot,'owfw_offer');
      await stillZero(score,check,bot,'owfw_run');
    }
    async function offer(bot,view) {
      await aim(ctx,bot,view,true);
      await use(bot,1,new RegExp(view.label+': sightline recorded'));
      await waitUntil(async()=>(await v(bot,'owfw_offer')>0)||(await v(bot,'owfw_run')>0),view.label+' native live observation');
    }
    await offer(wall,VIEWS.wall);
    const expires=await v(wall,'owfw_offer');
    await at(wall,PADS.wall);
    await use(wall,3); // command accepted, but no paired local lease
    await stillZero(score,check,wall,'owfw_run');
    await stillZero(score,check,wall,'owfw_answer');
    await at(wall,VIEWS.wall.seat);
    await waitUntil(async()=>await score('#now','owfw_ctl')>=expires,'natural single observation expiry',14000);
    await offer(vault,VIEWS.vault);
    await stillZero(score,check,wall,'owfw_run');
    await stillZero(score,check,vault,'owfw_run');
    await offer(wall,VIEWS.wall);
    const serial=await waitUntil(async()=>{
      const value=await v(wall,'owfw_run');
      return value>0&&await v(vault,'owfw_run')===value?value:null;
    },'exact two native observers formed fresh local survey lease',6000);
    check(await v(wall,'owfw_role')===1&&await v(vault,'owfw_role')===2,'each native look bound its own distinct shelf');
    await at(wall,PADS.wall);
    await at(vault,PADS.vault);
    await at(outsider,[-640,159,-2330]);
    await use(outsider,3,null,false);
    await stillZero(score,check,outsider,'owfw_answer');
    await use(wall,3,/Your reading is ready/);
    await stillZero(score,check,wall,'owfw_done');
    const deadline=await v(wall,'owfw_answer');
    await waitUntil(async()=>await score('#now','owfw_ctl')>=deadline,'native compare window expired',10000);
    await use(vault,3,/Your reading is ready/);
    await stillZero(score,check,wall,'owfw_done');
    await stillZero(score,check,vault,'owfw_done');
    await use(wall,4,/materials are reversed/);
    await stillZero(score,check,wall,'owfw_answer');
    await stillZero(score,check,vault,'owfw_answer');
    const other=observe(vault);
    try {
      await use(vault,3,/Your reading is ready/);
      await use(wall,3,/both readers confirmed Copper Wall/);
      await waitUntil(()=>textShows(other.lines,/both readers confirmed Copper Wall/),'both native clients received matching comparison');
    } finally { other.stop(); }
    check(await v(wall,'owfw_done')===1&&await v(vault,'owfw_done')===1,'exact local pair complete');
    check(await v(wall,'owfw_run')===serial&&await v(vault,'owfw_run')===serial,'same lease, not a new trial');
    await use(wall,3,/already compared its readings/);
    await stillZero(score,check,wall,'owfw_answer');
    await stillZero(score,check,vault,'owfw_answer');
    retreat=await moveRetreat(ctx,wall);
    for(const [player,state] of [[wall,a],[vault,b],[outsider,c]]) {
      check(JSON.stringify(await snapshot(player))===JSON.stringify(state),player.username+' unchanged advancement and inventory');
    }
  } finally {
    await enable(NS+':operator/disarm');
  }
  for(const actor of [wall,vault,outsider]) {
    await stillZero(score,check,actor,'owfw_run');
    await stillZero(score,check,actor,'owfw_done');
  }
  check(await score('#armed','owfw_ctl')===0&&await score('#armed','ocs_ctl')===0,'private and room authorities OFF after run');
  return { participants:[wall.username,vault.username], foreignDenied:true, wrongFacingDeniedBoth:true,
    positiveExactFirstHits:['copper_block','packed_ice'], noSoloLeaseOrCompletion:true,
    singleOfferExpired:true, compareWindowExpired:true, wrongChoiceResetBoth:true, bothNativeConfirmations:true,
    distinctComparePads:true, replayNoOutcome:true, progressionAndInventoryUnchanged:true, retreat,
    placementSetupDisclosed:true, realPokémonCombat:false, dungeonClear:false, restoredDefaultOff:true };
}
