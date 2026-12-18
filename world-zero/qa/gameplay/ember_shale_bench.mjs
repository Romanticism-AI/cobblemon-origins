// Native optical/footing proof, not a hunt or graphical client review.
const USER='QAMoltres'
const vec=p=>[p.x,p.y,p.z]
const center=([x,y,z])=>[x+.5,y,z+.5]
const box=(p,[x,y,z],h=.34)=>p&&Math.abs(p.x-x)<h&&Math.abs(p.z-z)<h&&Math.abs(p.y-y)<.08
const pause=ms=>new Promise(ok=>setTimeout(ok,ms))
const STATS=['owz_realm','owpa_home','owpa_slot1','owzp_class','owzp_lv','owzp_xp','owzp_pt','ocs_nonce','ocs_stage']

export async function emberShaleBench({plan,bot,command,score,check,waitUntil,confirmStance}) {
  const state=async()=>Object.fromEntries(await Promise.all(STATS.map(async k=>[k,await score(USER,k)])))
  const inventory=()=>JSON.stringify(bot.inventory.items().map(it=>[it.slot,it.name,it.count]))
  const initial=await state(), bag=inventory(), origin=center(plan.foot_center)
  check(bot.username===USER&&bot.game.gameMode==='adventure'&&initial.owz_realm===3&&
    initial.owpa_home===3&&initial.owzp_class===4&&initial.owzp_lv===1&&initial.owzp_xp===0,
    'ordinary Moltres starter Adventure profile, no progression injection')
  check(await score('#armed','ocs_ctl')===0,'room authority stays dormant')
  const at=()=>bot.entity.position
  const block=([x,y,z])=>bot.blockAt(at().offset(x-at().x,y-at().y,z-at().z))
  const legal=([x,y,z],clearance=2)=>block([x,y-1,z])?.boundingBox==='block'&&
    Array.from({length:clearance},(_,i)=>block([x,y+i,z])?.name==='air').every(Boolean)
  const bench=()=>plan.footprint_cells.every(p=>legal(p,3))&&plan.added.every(([x,y,z,m])=>block([x,y,z])?.name===m)
  let last=Date.now()
  const settling=()=>last=Date.now()
  bot.on('forcedMove',settling)
  try {
    command(`tp ${USER} ${origin.join(' ')}`)
    await waitUntil(()=>box(at(),origin,.23)&&bot.entity.onGround&&Date.now()-last>625&&bench(),
      'settled initial bench position and exact native 3x3x3 envelope',25000)
    await confirmStance(USER,origin)
  } finally {bot.off('forcedMove',settling)}
  let forced=0
  const correction=()=>forced++
  bot.on('forcedMove',correction)
  async function walk(A,B,label) {
    const from=center(A), goal=center(B), rise=B[1]-A[1], dx=B[0]-A[0], dz=B[2]-A[2]
    check(Math.abs(dx)+Math.abs(dz)===1&&Math.abs(rise)<=1,'invalid step in pinned terrain plan')
    check(box(at(),from,.40)&&bot.entity.onGround,'not on the original planned start of '+label)
    await waitUntil(()=>legal(A)&&legal(B),'native footing and headroom '+label,12000)
    const progress=p=>(p.x-from[0])*dx+(p.z-from[2])*dz
    const cross=p=>Math.abs((p.x-from[0])*dz-(p.z-from[2])*dx)
    let ticks=0,bad=null,jumped=false
    await bot.lookAt(at().offset(goal[0]-at().x,1.62,goal[2]-at().z),true)
    function observe() {
      const p=at()
      const along=progress(p)
      if(cross(p)>.48||along<-.48||along>1.49||p.y<Math.min(A[1],B[1])-.09||
         p.y>Math.max(A[1],B[1])+(rise===1?1.3:.09)) bad??=vec(p)
      ticks++
      // Ledge drops retain horizontal inertia until landing. Release the
      // key at the edge, and use ordinary back input only to brake excess
      // travel while airborne. Never write position or velocity.
      const stop=along>=(rise<0?.61:.77)
      const velocity=bot.entity.velocity.x*dx+bot.entity.velocity.z*dz
      const brake=rise<0&&!bot.entity.onGround&&along>=.92&&velocity>.045
      bot.setControlState('forward',!stop)
      bot.setControlState('back',brake)
      const jump=rise===1&&!jumped&&along>=-.30&&bot.entity.onGround&&Math.abs(p.y-A[1])<.08
      if(jump) jumped=true
      bot.setControlState('jump',jump)
    }
    bot.on('physicsTick',observe)
    try {
      bot.setControlState('forward',true)
      await waitUntil(()=>forced||bad||(bot.entity.onGround&&progress(at())>=.65&&box(at(),goal,.40)),
        'ordinary physical footstep '+label,3500)
      bot.setControlState('forward',false)
      bot.setControlState('back',false)
      await pause(190)
      check(!forced&&!bad&&ticks>=2&&box(at(),goal,.40)&&bot.entity.onGround&&jumped===(rise===1),
        'native step failed '+JSON.stringify({label,from,goal,actual:vec(at()),ticks,bad,forced,jumped}))
      return {feet:vec(at()),ticks,ordinaryJump:jumped}
    } finally {
      bot.off('physicsTick',observe)
      bot.clearControlStates()
    }
  }
  const walked={}
  try {
    for(const lane of ['east_outbound','west_outbound']) {
      walked[lane]={}
      for(const direction of ['outbound','return']) {
        const route=plan.independent_dry_retreats[lane][direction], evidence=[]
        for(let i=1;i<route.length;i++) evidence.push(await walk(route[i-1],route[i],`${lane}/${direction}/${i}`))
        await confirmStance(USER,center(route.at(-1)))
        walked[lane][direction]={blocks:evidence.length,serverConfirmedEnd:route.at(-1),observedFeet:evidence}
      }
    }
    check(!forced&&bench()&&JSON.stringify(await state())===JSON.stringify(initial)&&inventory()===bag&&
      await score('#armed','ocs_ctl')===0,'retained dry bench, player state and authority unchanged')
  } finally {
    bot.off('forcedMove',correction)
    bot.clearControlStates()
  }
  return {officialNativeFooting:true,verifiedFootprintCells:9,verifiedClearBlocks:3,
    oneSetupPlacement:origin,forcedMovesAfterSetup:forced,routes:walked,
    originalSignEyesTested:false,spawnOrEncounterUsed:false,clientVisualQualityJudged:false}
}
