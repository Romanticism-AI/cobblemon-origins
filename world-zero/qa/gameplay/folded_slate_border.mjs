// Exact short slices of the three authored neutral–realm seams.
const ROUTES=Object.freeze({
  zapdos:{region:'Folded Slate Road',profile:[2,2,2,1,0],user:'QAZapdos',y:75,z:-99,start:208,end:238,boundary:[223,224]},
  articuno:{region:'Threshold–Stillwing',profile:[1,1,3,1,0],user:'QAArticuno',y:80,z:-227,start:-221,end:-225,boundary:[-222,-223],neutralTuff:[-221,-222]},
  moltres:{region:'Redwater Join',profile:[3,3,4,1,0],user:'QAMoltres',y:79,z:301,start:-144,end:-153,boundary:[-147,-148]},
})
const range=(a,b)=>Array.from({length:b-a+1},(_,i)=>a+i)

const entityData=' has the following entity data: '
const coordinate='[+-]?(?:\\d+(?:\\.\\d*)?|\\.\\d+)(?:[Ee][+-]?\\d+)?'
const xyzList=new RegExp('^\\[('+coordinate+')d,\\s*('+coordinate+')d,\\s*('+coordinate+')d\\]$','i')
export function isGroundedBorderTile(posLine,groundLine,name,center) {
  if(!/^[A-Za-z0-9_]{1,16}$/.test(name)||center.length!==3||!center.every(Number.isFinite))return false
  const marker=name+entityData
  const end=line=>line.split(marker).length===2?line.split(marker)[1]:''
  const p=end(posLine).match(xyzList)?.slice(1).map(Number)
  return !!p&&p.every(Number.isFinite)&&end(groundLine)==='1b'&&
    Math.floor(p[0])===Math.floor(center[0])&&Math.floor(p[2])===Math.floor(center[2])&&
    Math.abs(p[1]-center[1])<.08&&Math.abs(p[2]-center[2])<.34
}

// Mineflayer can run multiple physics frames in the same timer callback.
// Release forward on the first crossing frame, not a later host poll.
export async function groundedStride({bot,targetCenter,sign,interrupted,waitUntil,label}) {
  let stopped=false
  const brake=()=>{
    if(stopped) return
    if(interrupted()||(bot.entity.position.x-targetCenter)*sign>=-.20) {
      stopped=true
      bot.setControlState('forward',false)
    }
  }
  bot.on('physicsTick',brake)
  try {
    brake()
    if(!stopped)bot.setControlState('forward',true)
    await waitUntil(()=>stopped,label,19000)
  } finally {
    bot.setControlState('forward',false)
    bot.off('physicsTick',brake)
  }
}

export async function realmBorder({bot,command,score,check,waitUntil,confirmStance,confirmBorderTile,realm}) {
  check(typeof confirmBorderTile==='function','read-only native border landing proof available')
  check(Object.hasOwn(ROUTES,realm),'explicit reviewed authored border')
  const {region,profile,user,y:Y,z:Z,start,end,boundary,neutralTuff=[]}=ROUTES[realm]
  const min=Math.min(start,end), max=Math.max(start,end)
  const ascending=end>start
  const xyz=x=>[x+.5,Y,Z+.5]
  const name=bot.username
  check(name===user&&bot.game.gameMode==='adventure','ordinary matching Adventure client')
  const state=()=>Promise.all(['owz_realm','owpa_home','owzp_class','owzp_lv','owzp_xp'].map(o=>score(name,o)))
  const before=await state()
  check(before.join(',')===profile.join(','),'normally selected home and class before border route')
  const position=()=>bot.entity.position
  const floor=(x,y)=>{
    const p=position()
    return bot.blockAt(p.offset(x-p.x,y-p.y,Z-p.z))?.name
  }
  const strip=()=>range(min,max).every(x=>floor(x,Y-1)===(neutralTuff.includes(x)?'tuff':'polished_tuff')&&floor(x,Y)==='air'&&floor(x,Y+1)==='air')
  const at=(x,tolerance=.48)=>bot.entity.onGround&&
    Math.abs(position().x-x-.5)<=tolerance&&Math.abs(position().z-Z-.5)<.34&&Math.abs(position().y-Y)<.08

  async function settle(x,tolerance,label,corrected=()=>false) {
    let prev,quiet=0
    const tick=()=>{
      const p=position()
      const pos=[p.x,p.y,p.z]
      const still=prev&&Math.hypot(...pos.map((v,i)=>v-prev[i]))<.003
      quiet=at(x,tolerance)&&still?quiet+1:0
      prev=pos
    }
    bot.on('physicsTick',tick)
    try {
      await waitUntil(()=>corrected()||quiet>=4,label,3500)
      check(!corrected()&&at(x,tolerance),label)
    } finally {bot.off('physicsTick',tick)}
  }

  // Starting placement is not evidence of travel from Threshold Archive or a sanctuary.
  bot.clearControlStates()
  await command('tp '+name+' '+xyz(start).join(' '))
  await waitUntil(()=>at(start,.25)&&strip(),'loaded the exact dry crossing at '+region,18000)
  await settle(start,.25,'stable grounded setup at '+region)
  let corrections=0
  const forced=()=>corrections++
  bot.on('forcedMove',forced)
  async function leg(from,to,requiredOrder) {
    await settle(from,.48,'stable grounded leg start X='+from,()=>corrections!==0)
    check(at(from),'started at the last native landing')
    const samples=[]
    let outside=false
    const watch=()=>{
      const p=position()
      if(!bot.entity.onGround||p.x<min+.1||p.x>max+.9||Math.abs(p.z-Z-.5)>.34||Math.abs(p.y-Y)>.08) outside=true
      const x=Math.floor(p.x)
      if(samples.at(-1)!==x)samples.push(x)
    }
    const witnessed=from===start?boundary:[...boundary].reverse()
    const pieces=[...witnessed,to]
    const sign=Math.sign(to-from)
    bot.on('physicsTick',watch)
    try {
      for(const target of pieces) {
        const p=position()
        await bot.lookAt(p.offset(target+.5-p.x,1.62,Z+.5-p.z),true)
        await groundedStride({bot,targetCenter:target+.5,sign,
          interrupted:()=>outside||corrections!==0,waitUntil,label:'normal stride toward marked border X='+target})
        check(!outside&&!corrections&&at(target),'ordinary grounded stride reached X='+target)
        await settle(target,.48,'stable grounded landing X='+target,()=>corrections!==0)
        await confirmBorderTile(name,xyz(target))
        check(at(target),'authoritative read-only check did not move the client')
      }
    } finally { bot.off('physicsTick',watch) }
    check(samples.length===requiredOrder.length&&samples.every((x,i)=>x===requiredOrder[i]),
      'all expected columns were crossed on foot, exactly in order')
    return {from:xyz(from),to:xyz(to),distance:Math.abs(to-from),groundedColumns:samples,
      boundaryWitness:witnessed,serverConfirmedBoundaryBothSides:true,
      serverGrounding:'native-foot-tile-and-OnGround'}
  }
  try {
    await confirmStance(name,xyz(start))
    check(!corrections&&at(start,.25),'read-only setup confirmation stayed on the original grounded center')
    const order=ascending?range(min,max):range(min,max).reverse()
    const outward=await leg(start,end,order)
    const returned=await leg(end,start,[...order].reverse())
    const after=await state()
    check(strip()&&!corrections&&before.join(',')===after.join(','),'untouched physical crossing and original profile')
    return {region,localSeamOnly:true,fullArchiveSanctuaryJourneyVerified:false,twoWayDryCrossing:true,
      ordinaryForwardControl:true,noJump:true,setupTeleport:xyz(start),forcedCorrections:corrections,outward,returned,
      profileBefore:before,profileAfter:after,inventoryOrEconomyTested:false}
  } finally {
    bot.off('forcedMove',forced)
    bot.clearControlStates()
  }
}

export const foldedSlateBorder=ctx=>realmBorder({...ctx,realm:'zapdos'})
