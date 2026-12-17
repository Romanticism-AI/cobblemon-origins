// Official Java server, real itemless player interactions, no progression writes.
const NS='origins_fulgar_grounding';
const users=['QAZapdos','QAFulgar2'];
const PORTS={
  intake:[[2381.5,113,227.5],[2381.5,113,226.5]],
  bypass:[[2401.5,115,219.5],[2402.5,115,219.5]],
  ground:[[2403.5,115,219.5],[2402.5,115,219.5]],
  release:[[2417.5,113,227.5],[2416.5,113,227.5]],
};
const DISPLAY={
  intake:['Inspect Intake','gold'], bypass:['Live Bypass','red'],
  ground:['Ground Bus','aqua'], release:['Release Residual Charge','gold'],
};
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const pos=p=>[p.x,p.y,p.z];
const distance=(p,[x,y,z])=>p?Math.hypot(p.x-x,p.y-y,p.z-z):Infinity;
const totals=['owzp_xp','owzp_lv','owzp_pt','owsuv_step','owxw_xp_step','owxw_r2',
  'ocs_stage','ocs_nonce','owrh_uses2'];
const floorTypes=['stone_bricks','tuff_bricks','polished_tuff'];
function context({command,enable,score,check,waitUntil,confirmStance,verifyPanelPress,verifyLabel}) {
  const step=async b=>(await score(b.username,'ofrw_step'))??0;
  const expect=async (b,n)=>check(await step(b)===n,`${b.username} remains at private stage ${n}`);
  const own=b=>check(users.includes(b.username)&&b.game.gameMode==='adventure','unprivileged fixture actor');
  const setGate=async fn=>{
    await enable(NS+':operator/'+fn);
    check(await score('#armed','ofrw_ctl')===Number(fn==='arm'),'private feature state verified');
  };
  const entity=(b,p)=>Object.values(b.entities).find(e=>e.name==='interaction'&&distance(e.position,p)<.08);
  async function place(b,q) {
    let last=Date.now();
    const corrected=()=>{last=Date.now()};
    b.on('forcedMove',corrected);
    try {
      command(`tp ${b.username} ${q.join(' ')}`);
      await waitUntil(()=>distance(b.entity.position,q)<.20&&b.entity.onGround&&Date.now()-last>400,
        b.username+' settled on actual inspection footing');
      await confirmStance(b.username,q);
    } finally {b.off('forcedMove',corrected)}
  }
  async function click(b,k,message,quiet=false) {
    own(b);
    const [target,stance]=PORTS[k];
    await place(b,stance);
    const e=await waitUntil(()=>entity(b,target),b.username+' loaded native '+k+' entity');
    await verifyLabel(k,target,DISPLAY[k]);
    const free=Array.from({length:9},(_,i)=>i).find(i=>!b.inventory.slots[36+i]);
    check(Number.isInteger(free)&&!b.inventory.slots[45],'empty hand slot and offhand');
    b.setQuickBarSlot(free);
    await waitUntil(()=>!b.heldItem,b.username+' bare main hand');
    const eye=b.entity.position.offset(0,1.62,0);
    check(eye.distanceTo(e.position.offset(0,1,0))<1.7,'near and unobstructed panel stance');
    await b.lookAt(e.position.offset(0,1,0),true);
    const occlusion=b.blockAtCursor(1.1);
    check(!occlusion,'no block occludes pressure plate');
    const seen=[];
    const look=m=>{if (/Next:|Fulgar inspection|Live Bypass|Bus grounded|Intake isolated/.test(m)) seen.push(m)};
    b.on('messagestr',look);
    try {
      await b.activateEntity(e);
      if (quiet) {
        await wait(400);
        await verifyPanelPress(k,target);
        check(!seen.length,'ineligible click had no private reply');
      } else await waitUntil(()=>seen.some(m=>m.includes(message)),b.username+' native right click '+k+' expects '+message,6000);
    } finally {b.off('messagestr',look)}
  }
  return { step, expect, own, setGate, entity, place, click };
}
export async function fulgarLevelDenial(input) {
  const {bot,score,check,waitUntil}=input;
  const { own,expect,setGate,click,place,entity }=context(input);
  own(bot);
  check(await score(bot.username,'owzp_lv')===1,'negative control truly level 1, never downgraded');
  check(await score('#armed','ofrw_ctl')===0,'pack loaded but feature OFF by default');
  const [target,stance]=PORTS.intake;
  await place(bot,stance);
  await wait(850);
  check(!entity(bot,target),'OFF fixture publishes no click target');
  await setGate('arm');
  try {
    await click(bot,'intake',null,true);
    await expect(bot,0);
    check(await score(bot.username,'owzp_lv')===1,'negative control gains no level');
  } finally {
    await setGate('disarm');
    await waitUntil(()=>!entity(bot,target),'disarm removed intake');
  }
  return { initiallyOff:true, noPortWhileOff:true, serverRecordedPress:true, receivedNoProgressAtLevel:1, itemlessNativeClick:true };
}

async function walkRetreat(bot,waitUntil,check,confirmStance,place) {
  const coordinates=[[2417.5,113,227.5],[2425.5,113,227.5],[2425.5,113,238.5]];
  await place(bot,coordinates[0]); // explicit setup ends before counting movement
  let forced=0;
  const corrected=()=>forced++;
  bot.on('forcedMove',corrected);
  const legs=[];
  try {
    for (const [i,destination] of coordinates.slice(1).entries()) {
      const p=bot.entity.position.clone(), [x,y,z]=destination,
        dx=x-p.x,dz=z-p.z,len=Math.hypot(dx,dz),u=dx/len,v=dz/len;
      const planned=[8,11][i], visited=new Set();
      const axis=i===0?'x':'z';
      let bad=null,ticks=0,advance=0;
      await bot.lookAt(p.offset(dx,1.62,dz),true);
      function tick() {
        const q=bot.entity.position, sx=q.x-p.x,sz=q.z-p.z;
        advance=sx*u+sz*v;
        const f=bot.blockAt(q.offset(0,-1,0))?.name;
        const dry=Math.abs(q.y-y)<.06&&bot.entity.onGround&&floorTypes.includes(f)&&bot.blockAt(q)?.name==='air'&&
          bot.blockAt(q.offset(0,1,0))?.name==='air';
        if (!dry||Math.abs(sx*v-sz*u)>.56||advance<-.20||advance>len+.55) bad??={feet:pos(q),advance,dry,f};
        if (advance>=len-.19) bot.setControlState('forward',false);
        visited.add(Math.floor(q[axis]));
        ticks++;
      }
      bot.on('physicsTick',tick);
      try {
        bot.setControlState('forward',true);
        await waitUntil(()=>bad||forced||advance>len-.19,'rear service retreat leg '+i,11000);
        bot.setControlState('forward',false);
        await wait(200);
      } finally {
        bot.setControlState('forward',false);
        bot.off('physicsTick',tick);
      }
      const receipt={feet:pos(bot.entity.position),target:destination,planned,ticks,visited:[...visited]};
      check(!bad&&!forced&&distance(bot.entity.position,destination)<.35&&visited.size>=planned+1&&ticks>=planned*3,
        'Failed native retreat: '+JSON.stringify({...receipt,bad,forced}));
      await confirmStance(bot.username,destination);
      legs.push(receipt);
    }
  } finally {bot.off('forcedMove',corrected)}
  check(forced===0,'no corrective teleport during physical retreat');
  return {legs,groundedBlocks:19,forcedMoves:forced,consolePlacementBeforeWalk:true};
}

export async function fulgarGrounding(input) {
  const { bot,rival,score,waitUntil,check,confirmStance }=input;
  const { own,expect,setGate,click,place,entity }=context(input);
  for (const b of [bot,rival]) own(b);
  check(bot.username!==rival.username,'two separately joined native players');
  async function read(b) {
    const out={};
    for (const key of totals) out[key]=(await score(b.username,key))??0;
    return out;
  }
  const before=[];
  for (const b of [bot,rival]) {
    const values=await read(b);
    check(values.owzp_lv===6&&values.owzp_xp===15&&values.owsuv_step===3&&values.owxw_r2===4,
      'real first service and the first three survey checkpoints earned independently');
    before.push(values);
  }
  const beforeInventory=[bot,rival].map(b=>JSON.stringify(b.inventory.items().map(it=>[it.slot,it.name,it.count])));
  check(await score('#armed','ocs_ctl')===0,'no dungeon combat authority during private inspection');
  await setGate('arm');
  let retreat;
  try {
    await click(bot,'release','Next: Inspect Intake');
    await expect(bot,0); await expect(rival,0);
    await click(bot,'intake','Intake isolated');
    await expect(bot,1); await expect(rival,0);
    await click(rival,'ground','Next: Inspect Intake');
    await expect(bot,1); await expect(rival,0);
    await click(bot,'bypass','Live Bypass left untouched');
    await expect(bot,1); await expect(rival,0);
    await click(bot,'ground','Bus grounded');
    await expect(bot,2); await expect(rival,0);
    await click(rival,'intake','Intake isolated');
    await expect(bot,2); await expect(rival,1);
    await click(bot,'release','Fulgar inspection complete for you');
    await expect(bot,3); await expect(rival,1);
    await click(bot,'release','already complete for this session');
    await click(bot,'intake','already complete for this session');
    await expect(bot,3); await expect(rival,1);
    retreat=await walkRetreat(bot,waitUntil,check,confirmStance,place);
    for(const [i,b] of [bot,rival].entries()) {
      check(JSON.stringify(await read(b))===JSON.stringify(before[i]),'no change to XP, rank, dungeon authority or tool wear');
      check(JSON.stringify(b.inventory.items().map(it=>[it.slot,it.name,it.count]))===beforeInventory[i],
        'no reward or item consumption by the inspection');
    }
  } finally {
    await setGate('disarm');
    for(const b of [bot,rival]) await expect(b,0);
    await waitUntil(()=>[bot,rival].every(b=>Object.values(PORTS).every(([point])=>!entity(b,point))),
      'disarm removed all private action panels from both players');
  }
  check(await score('#armed','ocs_ctl')===0,'existing authority still OFF after inspection');
  return { players:[bot.username,rival.username], nativeItemlessClicks:true, wrongOrderRecovered:true,
    redPanelRejected:true, bluePanelAccepted:true, progressIsolated:true, completionReplayNoOutcome:true,
    nativeLabelsAndColors:true, experienceUnchanged:true, rewardsUnchanged:true, gatedOffAfterRun:true, consoleWaypointSetupOnly:true, retreat };
}
