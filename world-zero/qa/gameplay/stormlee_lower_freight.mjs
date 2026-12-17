// Exact centerline of the authored lower levee and dry Rushwater turnoff.
// Knots mark visible turns, not teleports; grade fractions are measured along the saved blocks.
const POINTS=[[730,74,452],[758,73,481],[763,72,532],[785,72,547],[796,72,554],
  [806,72,605],[847,72,626],[889,71,615],[893,71,617],[903,71,624],
  [913,70,622],[919,69,615],[919,69,614]].map(([x,y,z])=>[x+.5,y,z+.5]);
const DROPS={0:.482,1:.501,6:.512,9:.750,10:.076};
const STOPS=[
  [3,'Lower Freight Bend','Rushwater Junction'],
  [8,'Rushwater Junction','Rushwater Roadside'],
  [11,'Rushwater Roadside','Rushwater Entrance'],
  [12,'Rushwater Entrance',null],
];
const USER='QAZapdos', STAGE='owdsc_stormtrail';
const dist=(p,b)=>Math.hypot(p.x-b[0],p.y-b[1],p.z-b[2]);
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
export async function lowerFreightWalk({bot,check,score,waitUntil,messages}) {
  const p=()=>bot.entity.position;
  const settled=(point,tol=.44)=>bot.entity.onGround&&dist(p(),point)<=tol&&Math.abs(p().y-point[1])<.08;
  check(bot.username===USER&&bot.game.gameMode==='adventure'&&settled(POINTS[0],.7)
    &&await score(USER,STAGE)===5,'lower trail starts on the actual walked Upper Freight Bend');
  const xp=await score(USER,'owzp_xp');
  let forced=0;
  const corrected=()=>forced++;
  const segments=[], checkpoints=[];
  async function go(i,reverse) {
    const a=POINTS[i+(reverse?1:0)],b=POINTS[i+(reverse?0:1)];
    const {x:ax,z:az}=p(), dx=b[0]-ax,dz=b[2]-az;
    const len=Math.hypot(dx,dz),ux=dx/len,uz=dz/len;
    const climb=reverse&&Object.hasOwn(DROPS,i);
    const drop=DROPS[i]??0;
    const xR=POINTS[i][0]+drop*(POINTS[i+1][0]-POINTS[i][0]);
    const zR=POINTS[i][2]+drop*(POINTS[i+1][2]-POINTS[i][2]);
    const jumpAt=(xR-ax)*ux+(zR-az)*uz-.72;
    let projection=0,outside=false,ticks=0,jumped=false,done=false;
    const grounds=new Set();
    const physics=()=>{
      const v=p(),x=v.x-ax,z=v.z-az;
      projection=x*ux+z*uz;
      if(Math.abs(x*uz-z*ux)>.59||projection<-.42||projection>len+.58||
        v.y<Math.min(a[1],b[1])-.08||v.y>Math.max(a[1],b[1])+1.31||
        bot.entity.isInWater) outside=true;
      ticks++;
      // Local pointing input corrects tiny tangential drift through long turns.
      // It does not modify position or server state.
      if(ticks%6===0&&projection<len-.35)
        void bot.look(Math.atan2(v.x-b[0],v.z-b[2]),0,true);
      if(bot.entity.onGround) grounds.add(Math.round(v.y));
      if(climb&&!jumped&&bot.entity.onGround&&Math.abs(v.y-a[1])<.08&&projection>=jumpAt) {
        jumped=true;
        bot.setControlState('jump',true);
      } else bot.setControlState('jump',false);
      if((projection>=len-.20&&bot.entity.onGround&&Math.abs(v.y-b[1])<.08)||outside||forced) {
        done=true;
        bot.setControlState('forward',false);
      }
    };
    await bot.lookAt(p().offset(dx,1.62,dz),true);
    bot.on('physicsTick',physics);
    try {
      bot.setControlState('forward',true);
      await waitUntil(()=>done||forced,'physical Rushwater levee segment '+i+(reverse?' reverse':''),21000);
    } catch(error) {
      throw new Error(error.message+' '+JSON.stringify({position:p(),projection,len,jumpAt,jumped,grounds:[...grounds]}),{cause:error});
    } finally {
      bot.off('physicsTick',physics);
      bot.clearControlStates();
    }
    await sleep(170);
    check(!outside&&!forced&&settled(b)&&ticks>=3&&grounds.has(b[1])&&jumped===climb,
      'native levee segment '+JSON.stringify({i,reverse,outside,forced,position:p(),b,jumped,ticks,grounds:[...grounds]}));
    segments.push({i,reverse,ticks,jumped,groundHeights:[...grounds],from:a,to:b});
  }
  bot.on('forcedMove',corrected);
  try {
    let passed=0;
    for(const [end,label,next] of STOPS) {
      const stage=5+checkpoints.length;
      const startAt=messages.length;
      check(await score(USER,STAGE)===stage,'no skipped lower trail checkpoint before '+label);
      for(;passed<end;passed++) await go(passed,false);
      await waitUntil(()=>messages.slice(startAt).some(m=>m.includes('Reached '+label+'.')),'physical acknowledgement at '+label);
      const after=await score(USER,STAGE);
      const prompt=next?'First Hunt Trail '+after+'/8 · '+next:'First Hunt Trail complete: Rushwater Flats.';
      await waitUntil(()=>messages.slice(startAt).some(m=>m.includes(prompt)),'next published trail prompt after '+label);
      check(after===stage+1,'exactly one journal advance at '+label);
      checkpoints.push({label,stageBefore:stage,stageAfter:after,position:[p().x,p().y,p().z],prompt});
    }
    for(let i=POINTS.length-2;i>=0;i--) await go(i,true);
    check(settled(POINTS[0])&&await score(USER,STAGE)===9&&await score(USER,'owzp_xp')===xp&&!forced,
      'walked back to Upper Freight Bend without extra progress, XP or displacement');
    return {checkpoints,segments,finishedAtStage:9,returnedToUpperBend:true,
      grantXp:false,teleportsOrCorrections:forced};
  } finally {
    bot.off('forcedMove',corrected);
    bot.clearControlStates();
  }
}
