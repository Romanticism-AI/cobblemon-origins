// Native private two-person physical witness. The actors are ordinary
// Adventure clients who paid first service; no console writes player state.
const NS='origins_reedglass_gangboard', INPUT='owrg_use', PLANK='dark_oak_planks';
const A='QAZapdos', B='QAFulgar2';
const WINCH=[1520.5,68,670.5], W0=[1517.5,68,670.5], WN=[1517.5,68,671.5],
  WM=[1517.5,68,673.5], WS=[1517.5,68,675.5], WEXIT=[1517.5,68,676.5], WCLEAR=[1520.5,68,676.5],
  WCLAY0=[1517.5,67,672.5], WCLAY1=[1517.5,67,674.5],
  EN=[1523.5,68,670.5], EM=[1523.5,68,671.5], ES=[1523.5,68,673.5], EEXIT=[1523.5,68,669.5];
const WEST=[[1517,67,672],[1517,67,673],[1517,67,674]],
  EAST=[[1523,67,671],[1523,67,672]];
const delay=ms=>new Promise(ok=>setTimeout(ok,ms));
const pos=p=>[p.x,p.y,p.z];
const near=(p,q,d)=>p&&Math.hypot(p.x-q[0],p.y-q[1],p.z-q[2])<=d;
const keys=['owz_realm','owpa_home','owpa_slot1','owzp_class','owzp_lv','owzp_xp','owzp_pt',
  'owxw_r2','owxw_xp_step','owrh_uses2','ocs_nonce','ocs_stage'];
const get=(bot,q)=>bot.blockAt(bot.entity.position.offset(q[0]-bot.entity.position.x,q[1]-bot.entity.position.y,q[2]-bot.entity.position.z));
const is=(b,q,m)=>b?.name===m&&pos(b.position).every((p,i)=>p===q[i]);

export async function reedglassGangboard({winch,walker,command,enable,score,check,waitUntil,confirmStance,onOccupiedWest}) {
  const read=async bot=>{
    const out={};
    for(const k of keys)out[k]=(await score(bot.username,k))??0;
    return out;
  };
  const stock=bot=>JSON.stringify(bot.inventory.items().map(v=>[v.slot,v.name,v.count]));
  const initial=[await read(winch),await read(walker)], bags=[stock(winch),stock(walker)];
  check(winch.username===A&&walker.username===B&&[winch,walker].every(b=>b.game.gameMode==='adventure'),
    'two genuine independently paid Zapdos Adventure actors');
  for(const r of initial)check(r.owz_realm===2&&r.owpa_home===2&&r.owzp_lv===3&&r.owzp_xp===3&&
    r.owxw_r2===4&&r.owxw_xp_step===3,'both workers have native paid first-service credentials');
  const laid=()=>score('#laid','owrg_ctl');
  const armed=()=>score('#armed','owrg_ctl');
  check(await laid()===0&&await armed()===0&&await score('#armed','ocs_ctl')===0,'all independent authorities begin OFF');
  function exact(board,watch=winch) {
    return WEST.every(q=>is(get(watch,q),q,board===1?PLANK:'air'))&&
      EAST.every(q=>is(get(watch,q),q,board===2?PLANK:'air'));
  }
  function fixed(b) {
    return [[1520,67,670,'stone_bricks'],[1517,66,672,'clay'],
      [1517,66,674,'cyan_terracotta'],[1523,66,671,'clay'],
      [1520,69,673,'sea_lantern']].every(([x,y,z,m])=>is(get(b,[x,y,z]),[x,y,z],m));
  }
  async function setup(b,q) {
    let corrected=Date.now();
    const mark=()=>corrected=Date.now();
    b.on('forcedMove',mark);
    try {
      command(`tp ${b.username} ${q.join(' ')}`);
      await waitUntil(()=>near(b.entity.position,q,.22)&&b.entity.onGround&&Date.now()-corrected>420&&fixed(b),
        b.username+' settled at reviewed dry start',22000);
      await confirmStance(b.username,q);
    } finally {b.off('forcedMove',mark);}
  }
  async function use(bot,k,pattern,allowed=true) {
    const messages=[];
    const on=l=>messages.push(String(l));
    bot.on('messagestr',on);
    try {
      bot.chat('/trigger '+INPUT+' set '+k);
      await waitUntil(()=>messages.some(l=>allowed?/Triggered.*owrg_use/.test(l):/cannot trigger this objective yet/i.test(l)),
        bot.username+' real selection '+k,5000);
      if(pattern) await waitUntil(()=>messages.some(l=>pattern.test(l)),bot.username+' real response '+pattern,5000);
    } finally {bot.off('messagestr',on);}
  }
  await setup(winch,WINCH);await setup(walker,W0);
  check(exact(0),'actual baseline five original air cells');
  await use(winch,1,null,false);

  let corrections=0;
  const correction=()=>corrections++;
  for(const b of [winch,walker]) b.on('forcedMove',correction);
  const moves=[];
  async function move(b,from,target,tag,{step=0,material=null}={}) {
    const p0=b.entity.position;
    check(near(p0,from,.40)&&b.entity.onGround,'grounded exact handoff '+tag+' '+pos(p0));
    const vert=from[0]===target[0], axis=vert?'z':'x', cross=vert?'x':'z', constant=vert?from[0]:from[2];
    const k=vert?2:0, sign=Math.sign(target[k]-from[k]), length=Math.abs(target[k]-from[k]);
    check(length>=1&&sign,'a real axis-aligned move is required '+tag);
    const lo=Math.floor(Math.min(from[k],target[k])),hi=Math.floor(Math.max(from[k],target[k]));
    let motionTicks=0, stopped=false, fault=null;
    const samples=[];
    const projected=()=>sign*(target[k]-b.entity.position[axis]);
    const grounded=()=>b.entity.onGround&&Math.floor(b.entity.position.x)===Math.floor(target[0])&&
      Math.floor(b.entity.position.z)===Math.floor(target[2])&&Math.abs(b.entity.position.y-target[1])<.055;
    await b.lookAt(p0.offset(target[0]-p0.x,1.62,target[2]-p0.z),true);
    function track() {
      const p=b.entity.position,i=Math.floor(p[axis]);
      const ground=b.entity.onGround;
      const layer=b.blockAt(p.offset(0,-1,0))?.name;
      const tall=p.y>=Math.min(from[1],target[1])-.06&&p.y<=Math.max(from[1],target[1])+(step===1?1.35:.07);
      if(i<lo||i>hi||!tall||Math.abs(p[cross]-constant)>.43||(step===0&&(!ground||Math.abs(p.y-target[1])>.06)))
        fault??={feet:pos(p),axis:i,layer,ground};
      // On a flat board require support at every central board column;
      // approach and landing may remain their original tuff/stone footing.
      if(material&&i>lo&&i<hi&&layer!==material) fault??={feet:pos(p),axis:i,layer,required:material};
      if(!stopped&&((step===-1&&!ground)||projected()<=.15)) {
        stopped=true;b.setControlState('forward',false);
      }
      if(samples.at(-1)!==i)samples.push(i);
      motionTicks++;
    }
    const release=()=>b.setControlState('jump',false);
    b.on('physicsTick',track);
    if(step===1)b.once('physicsTick',release);
    try {
      b.setControlState('forward',true);
      if(step===1)b.setControlState('jump',true);
      if(step===-1) {
        b.setControlState('sneak',true);
        await waitUntil(()=>fault||corrections||stopped||projected()<=.28,tag+' crouch to original lip',6500);
        b.setControlState('sneak',false);
      }
      await waitUntil(()=>fault||corrections||stopped,tag+' natural move '+length,9000);
      b.setControlState('forward',false);
      await waitUntil(()=>fault||corrections||grounded(),tag+' landed on the exact target',4800);
      if(!fault&&!corrections&&grounded()&&!near(b.entity.position,target,.32)) {
        const foot=b.entity.position;
        await b.lookAt(foot.offset(target[0]-foot.x,1.62,target[2]-foot.z),true);
        b.setControlState('sneak',true);b.setControlState('forward',true);
        await waitUntil(()=>fault||corrections||!grounded()||near(b.entity.position,target,.21),tag+' ordinary crouched center correction',3500);
        b.setControlState('sneak',false);b.setControlState('forward',false);
      }
      await delay(160);
    } finally {
      b.off('physicsTick',track);b.off('physicsTick',release);
      b.setControlState('forward',false);b.setControlState('jump',false);b.setControlState('sneak',false);
    }
    const tickProof={name:b.username,tag,from,target,end:pos(b.entity.position),step,motionTicks,samples};
    check(!fault&&!corrections&&motionTicks>=3&&grounded()&&near(b.entity.position,target,.36),
      'physical dry movement '+JSON.stringify({...tickProof,fault,corrections}));
    moves.push(tickProof);
  }
  async function eyeAt(q) {
    const p=winch.entity.position;
    await winch.lookAt(p.offset(q[0]+.5-p.x,q[1]+.78-p.y,q[2]+.5-p.z),true);
    const hit=await waitUntil(()=>{
      const b=winch.blockAtCursor(12);return is(b,q,PLANK)?pos(b.position):null;
    },'native first-hit board from winch '+q.join(','),4500);
    await winch.lookAt(p.offset(p.x-q[0]-.5,1.62,p.z-q[2]-.5),true);
    check(!is(winch.blockAtCursor(12),q,PLANK),'look-away cannot see selected board cell');
    return {firstHit:hit,lookAwayRejected:true};
  }
  let westRay,eastRay,steadyReload=false;
  try {
    await enable(NS+':operator/arm');
    await waitUntil(async()=>await score(A,INPUT)===0,'live north winch trigger available');
    await use(winch,1,/West bridge lowered/);
    await waitUntil(()=>exact(1),'real West planks only');
    westRay=await eyeAt(WEST[0]);

    await move(walker,W0,WN,'approach West crossing');
    await move(walker,WN,WM,'walk onto West planks',{material:PLANK});
    await confirmStance(B,WM);
    if(onOccupiedWest) await onOccupiedWest(async()=>{
      await confirmStance(B,WM);
      const eastFloor=EAST.map(([x,,z])=>get(winch,[x,66,z])?.name);
      check(walker.entity.onGround&&near(walker.entity.position,WM,.35),'West walker remains grounded');
      check(exact(1)&&await laid()===1&&await armed()===1,'West deck planks and East mutation cells still air');
      check(eastFloor[0]==='clay'&&Boolean(eastFloor[1])&&!['water','lava','air','cave_air'].includes(eastFloor[1]),
        'idle East remains dry with untouched floor: '+eastFloor.join(','));
      return {walker:B,feet:pos(walker.entity.position),west:'dark_oak_planks',east:'air',eastFloor,gate:1};
    });
    await use(winch,2,/gallery is occupied/);
    check(exact(1)&&await laid()===1,'native occupancy denied toggle without either deck changing');
    await move(walker,WM,WS,'real leveled West crossing and far landing',{material:PLANK});
    await confirmStance(B,WS);
    await move(walker,WS,WN,'West return leg',{material:PLANK});
    await move(walker,WN,W0,'leave West movement envelope');
    // z670.5 is clear of the west AABB (its front starts z671.1).
    await confirmStance(B,W0);
    await waitUntil(async()=>await score('#detent','owrg_ctl')===0,'mechanical settle after original cast');
    await use(winch,2,/East bridge lowered/);
    await waitUntil(()=>exact(2),'West air and native East planks only');
    eastRay=await eyeAt(EAST[0]);

    await move(walker,W0,WN,'idle West approach');
    await move(walker,WN,WCLAY0,'one-block idle West step down',{step:-1});
    check(get(walker,[1517,66,672])?.name==='clay','actual dry clay, not a synthetic wet failure');
    await move(walker,WCLAY0,WCLAY1,'dry unbridged clay runout');
    await move(walker,WCLAY1,WS,'ordinary jump out from idle West',{step:1});
    await move(walker,WS,WEXIT,'leave unselected West catch');
    await move(walker,WEXIT,WCLEAR,'walk out of both extended occupancy boxes');
    await confirmStance(B,WCLEAR);
    await move(winch,WINCH,EN,'walk to East landing');
    await move(winch,EN,ES,'actual flat East outward',{material:PLANK});
    await confirmStance(A,ES);
    await move(winch,ES,EM,'step back to actual East deck',{material:PLANK});
    await confirmStance(A,EM);
    check(await armed()===1&&await laid()===2,'East board physically occupied before real reload');
    command('reload');
    await waitUntil(async()=>await armed()===0,'actual pack reload restored default OFF',22000);
    await delay(450);
    check(await laid()===2&&exact(2)&&near(winch.entity.position,EM,.35)&&winch.entity.onGround,
      'reload retained the occupied deck; no block removed underneath the traveler');
    steadyReload=true;

    await move(winch,EM,ES,'cross the retained dock after reload',{material:PLANK});
    // The south/east skirt drops at 1524; backtrack using the same actual
    // material until the original flat north landing has cleared the box.
    await move(winch,ES,EN,'retained East return after real reload',{material:PLANK});
    await move(winch,EN,EEXIT,'original flat north landing beyond the retraction envelope');
    await waitUntil(async()=>await laid()===0&&exact(0),'vacant automatic stow restored exactly five air cells',7000);
    for(const [i,b] of [winch,walker].entries())
      check(JSON.stringify(await read(b))===JSON.stringify(initial[i])&&stock(b)===bags[i]&&fixed(b),
        b.username+' unchanged XP, inventory, room access and original copper/clay');
    check(await armed()===0&&await score('#armed','ocs_ctl')===0&&!corrections,
      'reload leaves both optional layers OFF; all mechanic motion native');
  } finally {
    for(const b of [winch,walker]){b.off('forcedMove',correction);b.clearControlStates();}
    await enable(NS+':operator/disarm');
  }
  return { setupPositions:[WINCH,W0], bothEarnedLevel3:true, originallyOffAndAir:true,
    west:{flatWalked:true,eye:westRay},east:{flatWalked:true,eye:eastRay},occupancyBlocked:true,
    vacancySwitched:true,idleDryDropAndOrdinaryRecovery:true,reloadRestoredOffAndDeferredOccupied:steadyReload,
    automaticVacantRetraction:true,fiveOriginalAirCellsRestored:true,forcedMoves:corrections,
    guardianOrRewardUsed:false, moves };
}
