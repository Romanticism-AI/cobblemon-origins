import { cinderlineHighReturn } from './cinderline_high_return.mjs'

const NS='origins_cinderline_survey', INPUT='owcr_read';
const ROOM=[-1754.5,96,1249.5], LOW=[-1783.5,96,1249.5];
const LAMP=[-1755,101,1252], CYAN=[-1757,101,1273];
const USER='QAMoltres';
const pause=ms=>new Promise(ok=>setTimeout(ok,ms));
const distance=(p,q)=>p?Math.hypot(p.x-q[0],p.y-q[1],p.z-q[2]):Infinity;
const xyz=p=>[p.x,p.y,p.z];
const FLOOR=['tuff','tuff_bricks','calcite'];
const objs=['owz_realm','owpa_home','owzp_class','owzp_lv','owzp_xp','owzp_pt',
  'owxw_r3','owxw_xp_step','owrh_uses3','ocs_stage','ocs_nonce'];
function inbox(bot) {
  const lines=[];
  const observe=m=>lines.push(String(m));
  bot.on('messagestr',observe);
  return {lines,close:()=>bot.off('messagestr',observe)};
}
function first(block,target,mat) {
  return block?.name===mat&&xyz(block.position).every((v,i)=>v===target[i]);
}
async function aim(ctx,bot,target,mat,positive) {
  const p=bot.entity.position;
  const camera=positive?p.offset(target[0]+.5-p.x,target[1]+.20-p.y,target[2]+.5-p.z):p.offset(0,1.62,-10);
  await bot.lookAt(camera,true);
  if(positive) await ctx.waitUntil(()=>first(bot.blockAtCursor(13),target,mat),bot.username+' real first-hit '+mat,5000);
  else ctx.check(!first(bot.blockAtCursor(13),target,mat),'legitimate look-away avoids authored cue');
  await pause(190);
}
async function input(ctx,bot,n,pattern,allow=true) {
  const chat=inbox(bot);
  try {
    bot.chat('/trigger '+INPUT+' set '+n);
    await ctx.waitUntil(()=>chat.lines.some(l=>allow?/Triggered.*owcr_read/.test(l):/cannot trigger this objective yet/i.test(l)),
      bot.username+' native journal input '+n,5000);
    if(pattern) await ctx.waitUntil(()=>chat.lines.some(l=>pattern.test(l)),bot.username+' native response '+pattern,6000);
  } finally {chat.close();}
}
async function measuredLow(ctx,bot) {
  const {check,waitUntil,confirmStance}=ctx;
  const legs=[];
  const capture=inbox(bot);
  const point=()=>bot.entity.position;
  let forced=0;
  const correction=()=>forced++;
  bot.on('forcedMove',correction);
  try {
    for (const [goal,direction] of [[LOW,-1],[ROOM,1]]) {
      const p=point(), from=xyz(p);
      let bad=null,ticks=0;
      const seen=new Set();
      function tick() {
        const q=point();
        const dry=q.y===96&&bot.entity.onGround&&FLOOR.includes(bot.blockAt(q.offset(0,-1,0))?.name)
          &&bot.blockAt(q)?.name==='air'&&bot.blockAt(q.offset(0,1,0))?.name==='air';
        if(!dry||Math.abs(q.z-1249.5)>.40||q.x<-1784.02||q.x>-1754.08)
          bad??={feet:xyz(q),dry};
        if((q.x-goal[0])*direction>=-.17)bot.setControlState('forward',false);
        seen.add(Math.floor(q.x));
        ticks++;
      }
      await bot.lookAt(p.offset(goal[0]-p.x,1.62,goal[2]-p.z),true);
      bot.on('physicsTick',tick);
      try {
        bot.setControlState('forward',true);
        await waitUntil(()=>bad||forced||(point().x-goal[0])*direction>=-.17,
          'physical incorrect route ' + direction,24000);
        bot.setControlState('forward',false);
        await pause(170);
      } finally {bot.setControlState('forward',false);bot.off('physicsTick',tick);}
      const result={from,goal,feet:xyz(point()),ticks,seen:seen.size};
      check(!bad&&!forced&&ticks>=87&&seen.size>=30&&distance(point(),goal)<.36,
        'actual lower-route witness '+JSON.stringify({...result,bad,forced}));
      await confirmStance(bot.username,goal);
      if(direction===-1) {
        await waitUntil(()=>capture.lines.some(l=>/low mouth is safe.*Neither reading is lost/.test(l)),
          'native wrong-route recovery reached at actual ground',6000);
        check(await ctx.score(bot.username,'owcr_gauge')===1&&await ctx.score(bot.username,'owcr_trace')===1,
          'wrong route did not lose either genuine reading');
        check((await ctx.score(bot.username,'owcr_done')??0)===0,'safe wrong exit did not finish the inspection');
      }
      legs.push(result);
    }
  } finally {capture.close();bot.off('forcedMove',correction);}
  return {walkedBlocks:58,legs,forcedMoves:forced,bothReadingsRetained:true,lowerMouthRemainedOpen:true};
}

export async function cinderlineLostSurvey(ctx) {
  const {bot,score,check,command,enable,waitUntil,confirmStance}=ctx;
  const value=k=>score(bot.username,k).then(v=>v??0);
  const ledger=async()=>{
    const result={};
    for (const k of objs) result[k]=await value(k);
    return result;
  };
  const before=await ledger(), inv=JSON.stringify(bot.inventory.items().map(it=>[it.slot,it.name,it.count]));
  check(bot.username===USER&&bot.game.gameMode==='adventure'&&before.owz_realm===3&&before.owzp_lv===3&&
    before.owzp_xp===3&&before.owxw_r3===4&&before.owxw_xp_step===3,'real Moltres level 3 and legitimately paid first service');
  check(await score('#armed','ocs_ctl')===0&&await score('#armed','owcr_ctl')===0,'canonical room gate OFF and journal defaults OFF');
  let last=Date.now();
  const setup=()=>last=Date.now();
  bot.on('forcedMove',setup);
  try {
    command(`tp ${USER} ${ROOM.join(' ')}`);
    await waitUntil(()=>distance(bot.entity.position,ROOM)<.24&&bot.entity.onGround&&Date.now()-last>525,
      'one physical puzzle start stance',22000);
    await confirmStance(USER,ROOM);
  } finally {bot.off('forcedMove',setup);}
  let allCorrections=0;
  const count=()=>allCorrections++;
  bot.on('forcedMove',count);
  let short,lower,upper;
  try {
    await input(ctx,bot,1,null,false);
    await enable(NS+':operator/arm');
    await waitUntil(async()=>await value(INPUT)===0,'live room trigger appears only with armed journal');
    await aim(ctx,bot,LAMP,'sea_lantern',false);
    await input(ctx,bot,1,/does not meet the quarry inlay first/);
    check(await value('owcr_gauge')===0,'look-away from lower gauge did not advance journal');
    short=await cinderlineHighReturn({...ctx,shortGallery:true,onGallery:async()=>{
      await aim(ctx,bot,CYAN,'cyan_terracotta',false);
      await input(ctx,bot,1,/does not meet the quarry inlay first/);
      check(await value('owcr_trace')===0,'look-away from raised cyan did not advance journal');
      await aim(ctx,bot,CYAN,'cyan_terracotta',true);
      await input(ctx,bot,1,/Cyan Return Trace logged/);
      check(await value('owcr_trace')===1&&await value('owcr_gauge')===0,'real upper clue first; no imposed switch order');
    }});
    await aim(ctx,bot,LAMP,'sea_lantern',true);
    await input(ctx,bot,1,/Survey Gauge logged/);
    check(await value('owcr_trace')===1&&await value('owcr_gauge')===1&&await value('owcr_done')===0,
      'both reads alone do not finish');
    if(ctx.onDoubleReading) await ctx.onDoubleReading();
    lower=await measuredLow(ctx,bot);
    const chat=inbox(bot);
    try {
      upper=await cinderlineHighReturn({...ctx,onOldRoad:async()=>{
        await waitUntil(()=>chat.lines.some(l=>/Lost Return Survey recovered/.test(l)),
          'only the real high basalt join completed the local journal',5500);
        check(await value('owcr_trail')===3&&await value('owcr_done')===1,'all three actual checkpoints and old-road completion');
      }});
    } finally {chat.close();}
    await input(ctx,bot,1,/already logged for this visit/);
    check(await value('owcr_done')===1&&JSON.stringify(await ledger())===JSON.stringify(before),
      'native replay, normal exits and stable progression/authority');
    check(JSON.stringify(bot.inventory.items().map(it=>[it.slot,it.name,it.count]))===inv,'no reward inventory');
  } finally {
    bot.off('forcedMove',count);
    await enable(NS+':operator/disarm');
  }
  check(!allCorrections&&await score('#armed','owcr_ctl')===0&&await value('owcr_done')===0&&await score('#armed','ocs_ctl')===0,
    'ordinary full-route motion only, both optional and combat gates remain OFF');
  return {classLevel:3,levelEarnedNatively:true,trialWasOff:true,bothCameraMissesDenied:true,
    readTraceBeforeGauge:true,short,lower,upper,finishedAtRealBasaltRoad:true,noPayoutOrDungeonAuthority:true,
    replayNoOutcome:true,forcedMovesAfterSetup:allCorrections,setupConsolePlacement:ROOM,disarmed:true};
}
