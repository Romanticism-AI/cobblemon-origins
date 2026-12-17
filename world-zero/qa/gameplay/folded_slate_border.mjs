// Focused native physical projection of the real central–Zapdos border.
const Y=75, Z=-99, WEST=208, EAST=238, BOUNDARY=[223,224]
const xyz=(x)=>[x+.5,Y,Z+.5]
const range=(a,b)=>Array.from({length:b-a+1},(_,i)=>a+i)

export async function foldedSlateBorder({bot,command,score,check,waitUntil,confirmStance}) {
  const name=bot.username
  check(name==='QAZapdos'&&bot.game.gameMode==='adventure','ordinary Zapdos Adventure client')
  const state=()=>Promise.all(['owz_realm','owpa_home','owzp_class','owzp_lv','owzp_xp'].map(o=>score(name,o)))
  const before=await state()
  check(before.join(',')==='2,2,2,1,0','normally earned Zapdos home and Rogue class before border route')
  const position=()=>bot.entity.position
  const floor=(x,y)=>{
    const p=position()
    return bot.blockAt(p.offset(x-p.x,y-p.y,Z-p.z))?.name
  }
  const strip=()=>range(WEST,EAST).every(x=>floor(x,Y-1)==='polished_tuff'&&floor(x,Y)==='air'&&floor(x,Y+1)==='air')
  const at=(x,tolerance=.48)=>bot.entity.onGround&&
    Math.abs(position().x-x-.5)<=tolerance&&Math.abs(position().z-Z-.5)<.34&&Math.abs(position().y-Y)<.08

  // Starting placement is not evidence of travel from Threshold Archive or a sanctuary.
  await command('tp '+name+' '+xyz(WEST).join(' '))
  await waitUntil(()=>at(WEST,.25)&&strip(),'loaded the exact dry 31-column Folded Slate crossing',18000)
  await confirmStance(name,xyz(WEST))
  let corrections=0
  const forced=()=>corrections++
  bot.on('forcedMove',forced)
  async function leg(from,to,requiredOrder) {
    check(at(from),'started at the last native landing')
    const samples=[]
    let outside=false
    const watch=()=>{
      const p=position()
      if(!bot.entity.onGround||p.x<WEST+.1||p.x>EAST+.9||Math.abs(p.z-Z-.5)>.34||Math.abs(p.y-Y)>.08) outside=true
      const x=Math.floor(p.x)
      if(samples.at(-1)!==x)samples.push(x)
    }
    const pieces=to>from?[223,224,to]:[224,223,to]
    const sign=Math.sign(to-from)
    bot.on('physicsTick',watch)
    try {
      for(const target of pieces) {
        const p=position()
        await bot.lookAt(p.offset(target+.5-p.x,1.62,Z+.5-p.z),true)
        try {
          bot.setControlState('forward',true)
          await waitUntil(()=>outside||corrections||(position().x-target-.5)*sign>=-.17,
            'normal stride toward marked border X='+target,19000)
        } finally { bot.setControlState('forward',false) }
        check(!outside&&!corrections&&at(target),'ordinary grounded stride reached X='+target)
        await confirmStance(name,xyz(target))
        check(at(target),'authoritative read-only check did not move the client')
      }
    } finally { bot.off('physicsTick',watch) }
    check(samples.length===requiredOrder.length&&samples.every((x,i)=>x===requiredOrder[i]),
      'all expected columns were crossed on foot, exactly in order')
    return {from:xyz(from),to:xyz(to),distance:Math.abs(to-from),groundedColumns:samples,
      boundaryWitness:sign>0?BOUNDARY:[...BOUNDARY].reverse(),serverConfirmedBoundaryBothSides:true}
  }
  try {
    const outward=await leg(WEST,EAST,range(WEST,EAST))
    const returned=await leg(EAST,WEST,range(WEST,EAST).reverse())
    const after=await state()
    check(strip()&&!corrections&&before.join(',')===after.join(','),'untouched physical crossing and original profile')
    return {region:'Folded Slate Road',localSeamOnly:true,fullArchiveSanctuaryJourneyVerified:false,twoWayDryCrossing:true,
      ordinaryForwardControl:true,noJump:true,setupTeleport:xyz(WEST),forcedCorrections:corrections,outward,returned,
      profileBefore:before,profileAfter:after,inventoryOrEconomyTested:false}
  } finally {
    bot.off('forcedMove',forced)
    bot.clearControlStates()
  }
}
