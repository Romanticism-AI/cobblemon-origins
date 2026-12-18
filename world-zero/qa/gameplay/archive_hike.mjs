// Long-travel rehearsal for the exact native route plan, without teleports
// after a single declared setup placement.
const pause=ms=>new Promise(ok=>setTimeout(ok,ms))
const center=([x,y,z])=>[x+.5,y,z+.5]
const dx=(a,b)=>b[0]-a[0], dy=(a,b)=>b[1]-a[1], dz=(a,b)=>b[2]-a[2]
const sameC=(a,b)=>a&&b&&a[0]===b[0]&&a[1]===b[1]&&a[2]===b[2]
const allEq=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i])
const realms=Object.freeze({
  zapdos:{cells:1338,edge:394,border:[[223,75,-99],[224,75,-99]],home:[672,79,290],
    sanctuary:'Stormlee Sanctuary',user:'QAZapdos',profile:[2,2,2,1,0]},
  articuno:{cells:1540,edge:259,border:[[-222,80,-227],[-223,80,-227]],home:[-1176,116,-502],
    sanctuary:'Stillwing Sanctuary',user:'QAArticuno',profile:[1,1,3,1,0]},
  moltres:{cells:1617,edge:484,border:[[-147,79,301],[-148,79,301]],home:[-896,104,673],
    sanctuary:'Emberwell Sanctuary',user:'QAMoltres',profile:[3,3,4,1,0]},
})

export function readBorderHike(plan,source,geometry,{full=false,realm='zapdos'}={}) {
  if(!Object.hasOwn(realms,realm)||(realm!=='zapdos'&&!full)) throw TypeError('unknown exact Archive travel mode')
  const meta=realms[realm], p=plan?.routes?.[realm], rows=p?.cells
  if (plan?.schema!=='origins/archive-safe-hike-plan/1'||plan.source_archive_sha256!==source
      ||plan.geometry_sha256!==geometry||plan.player_walk_verified!==false||plan.route_geometry_only!==true
      ||!Array.isArray(rows)||rows.length!==meta.cells||p.border_step!==meta.edge
      ||!sameC(rows[0],[-90,76,-101])||!sameC(rows[meta.edge-1],meta.border[0])
      ||!sameC(rows[meta.edge],meta.border[1])||!sameC(rows.at(-1),meta.home)) throw TypeError('unexpected exact Archive hike plan')
  const seen=new Set()
  for(let i=0;i<rows.length;i++) {
    const p=rows[i],a=rows[i-1],k=p?.slice(0,3).join(',')
    if(!Array.isArray(p)||p.length!==4||!p.slice(0,3).every(x=>Number.isInteger(x)&&Math.abs(x)<4000)
      ||typeof p[3]!=='string'||!/^[a-z_]{2,40}$/.test(p[3])||seen.has(k)
      ||(a&&(Math.abs(dx(a,p))+Math.abs(dz(a,p))!==1||Math.abs(dy(a,p))>1))) throw TypeError('invalid native hike cell')
    seen.add(k)
  }
  return full ? rows : rows.slice(0,meta.edge+1)
}

export function groupHike(rows,maxSpan=18,breakpoints=new Set()) {
  const groups=[]
  for(let i=0;i<rows.length-1;) {
    const a=rows[i],b=rows[i+1],dir=[dx(a,b),dy(a,b),dz(a,b)]
    let j=i+1
    if(dir[1]===0) while(!breakpoints.has(j)&&j-i<maxSpan&&j+1<rows.length&&allEq(
       [dx(rows[j],rows[j+1]),dy(rows[j],rows[j+1]),dz(rows[j],rows[j+1])],dir)) j++
    groups.push({start:i,end:j,dir})
    i=j
  }
  return groups
}

export async function archiveBorderHike({bot,rows,realm='zapdos',command,score,check,waitUntil,confirmStance}) {
  check(Object.hasOwn(realms,realm),'named reviewed Archive travel realm')
  // Settle toward the native tile center before long-run checkpoints. A bot
  // that stops near the edge can drift during the confirming server round trip.
  return walkDryTrail({bot,rows,realm,command,score,check,waitUntil,confirmStance,settleTolerance:.22})
}

export async function walkDryTrail({bot,rows,realm,command,score,check,waitUntil,confirmStance,
  returnRows=[...rows].reverse(),setupLabel='original Archive anchor',setupPlacement=true,atOutlook,checkpoints=new Set(),atCheckpoint,settleTolerance=.34,expectedIdentity,outboundOnly=false}) {
  const meta=realms[realm]
  const name=bot.username, before=await Promise.all(['owz_realm','owpa_home','owzp_class','owzp_lv','owzp_xp'].map(o=>score(name,o)))
  const expected=expectedIdentity??{username:meta.user,profile:meta.profile}
  check(name===expected.username&&bot.game.gameMode==='adventure'&&allEq(before,expected.profile),
    'real canonical ordinary profile at exact expected rank')
  const at=([x,y,z],d=.34)=>{
    const p=bot.entity.position
    return Math.hypot(p.x-x-.5,p.z-z-.5)<=d&&Math.abs(p.y-y)<.08&&bot.entity.onGround
  }
  const block=(x,y,z)=>{
    const p=bot.entity.position
    return bot.blockAt(p.offset(x-p.x,y-p.y,z-p.z))?.name
  }
  const correct=([x,y,z,f])=>block(x,y-1,z)===f&&block(x,y,z)==='air'&&block(x,y+1,z)==='air'
  const setup=center(rows[0])
  if(setupPlacement) command('tp '+name+' '+setup.join(' '))
  await waitUntil(()=>at(rows[0],.25)&&correct(rows[0]),'setup at the '+setupLabel,20000)
  await confirmStance(name,setup)
  // Let the one declared initial teleport's movement acknowledgement drain.
  // Navigation begins only after the bot again stands still on that block.
  await pause(450)
  await waitUntil(()=>at(rows[0],.28)&&correct(rows[0]),'stable native Archive stance after setup acknowledgement',6000)
  let corrections=0,currentStep=0
  const forced=()=>{corrections++}
  bot.on('forcedMove',forced)
  async function leg(path,label) {
    const borderIndices=new Set(path.flatMap((p,i)=>
       (meta.border.some(b=>sameC(p,b))||checkpoints.has(p.slice(0,3).join(',')))?[i]:[]))
    const segments=groupHike(path,18,borderIndices)
    const walked=new Set()
    const serverMarkers=[]
    let jumps=0, lastMarker=0
    if(checkpoints.has(path[0].slice(0,3).join(','))) await atCheckpoint?.(path[0],label)
    for(const segment of segments) {
      const {start,end,dir}=segment, a=path[start],b=path[end]
      currentStep=start
      await waitUntil(()=>corrections||at(a),label+' grounded route handoff at '+a,4200).catch(e=>{throw Error(e.message+' actual='+JSON.stringify(bot.entity.position),{cause:e})})
      check(!corrections&&at(a),label+' lost route handoff at '+a)
      await waitUntil(()=>path.slice(start,end+1).every(correct),'preloaded exact native '+label+' segment '+start,12000)
      const [gx,gy,gz]=center(b), p=bot.entity.position
      const along=()=>((gx-bot.entity.position.x)*dir[0]+(gz-bot.entity.position.z)*dir[2])
      await bot.lookAt(p.offset(gx-p.x,1.62,gz-p.z),true)
      let failed=null
      const samples=[]
      let brake=false
      const watch=()=>{
        const p=bot.entity.position, x=Math.floor(p.x),z=Math.floor(p.z)
        const off=dir[0]?Math.abs(p.z-b[2]-.5):Math.abs(p.x-b[0]-.5)
        const index=path.slice(start,end+1).findIndex(r=>r[0]===x&&r[2]===z)
        if(off>.44||index<0||p.y<Math.min(a[1],b[1])-.08||p.y>Math.max(a[1],b[1])+1.35) failed??={feet:[p.x,p.y,p.z],off,index,grounded:bot.entity.onGround}
        if(dir[1]===-1 && !brake && (!bot.entity.onGround||along()<=.18)) {
          brake=true
          bot.setControlState('forward',false)
        } else if (!brake && dir[1]>=0 && along()<=.12) {
          brake=true
          bot.setControlState('forward',false)
        }
        if(index>=0) {
          const i=index+start
          if(samples.at(-1)!==i)samples.push(i)
          if(bot.entity.onGround&&Math.abs(p.y-path[i][1])<.08) walked.add(i)
        }
      }
      const release=()=>bot.setControlState('jump',false)
      bot.on('physicsTick',watch)
      if(dir[1]===1)bot.once('physicsTick',release)
      try {
        if(dir[1]===-1) {
          // Approach the lip crouched, then release at controlled speed.
          // The edge is 0.5 before the next center, and a 0.3-wide
          // player may still partly stand on the upper block past it.
          bot.setControlState('sneak',true)
          bot.setControlState('forward',true)
          await waitUntil(()=>failed||corrections||brake||along()<=.28,
            'crouch safely to '+label+' downstep '+start+'→'+end,9000)
          bot.setControlState('sneak',false)
        }
        if(!brake) bot.setControlState('forward',true)
        if(dir[1]===1) { jumps++;bot.setControlState('jump',true) }
        await waitUntil(()=>failed||corrections||brake,'ordinary '+label+' stride '+start+'→'+end,14000)
      } finally {
        bot.off('physicsTick',release)
        bot.setControlState('forward',false)
        bot.setControlState('jump',false)
        bot.setControlState('sneak',false)
      }
      try {
        await pause(200)
        const supported=()=>{
          const p=bot.entity.position
          return Math.floor(p.x)===b[0]&&Math.floor(p.z)===b[2]&&Math.abs(p.y-b[1])<.08&&bot.entity.onGround
        }
        await waitUntil(()=>failed||corrections||supported(),
          'land on '+label+' '+b+' from current '+JSON.stringify(bot.entity.position),3500)
        if(!failed&&!corrections&&supported()&&!at(b,settleTolerance)) {
          // Normal motion can land off-center but on the exact tile.
          // Crouch and walk toward its center without leaving the tile.
          const pos=bot.entity.position
          await bot.lookAt(pos.offset(gx-pos.x,1.62,gz-pos.z),true)
          try {
            bot.setControlState('sneak',true)
            bot.setControlState('forward',true)
            await waitUntil(()=>failed||corrections||!supported()||at(b,.23),'center on proven tile '+b,4500)
          } finally {
            bot.setControlState('forward',false)
            bot.setControlState('sneak',false)
          }
          await pause(150)
        }
        check(!failed&&!corrections&&at(b),label+' excursion/correction on '+a+'→'+b+' samples='+samples.join(',')+' first='+JSON.stringify(failed)+' corrections='+corrections+' final='+JSON.stringify(bot.entity.position))
        check(samples.every((n,i)=>i===0||n>=samples[i-1])&&samples.includes(end),
          label+' out-of-order movement on '+a+'→'+b)
      } finally { bot.off('physicsTick',watch) }
      walked.add(start);walked.add(end)
      if(end-lastMarker>=60||borderIndices.has(end)||end===path.length-1||end===path.length-2) {
        await confirmStance(name,[bot.entity.position.x,gy,bot.entity.position.z])
        if(checkpoints.has(b.slice(0,3).join(','))) await atCheckpoint?.(b,label)
        serverMarkers.push(end);lastMarker=end
        console.info('ORIGINS_NATIVE_HIKE_WITNESS',realm,label,end,path.length-1)
      }
    }
    check(walked.size===path.length,label+' did not register all actual foot columns')
    return {walkedCells:walked.size,walkedEdges:path.length-1,jumps,serverMarkers}
  }
  try {
    const outward=await leg(rows,'outbound')
    const outlook=await atOutlook?.()
    const returned=outboundOnly?null:await leg(returnRows,'return')
    const after=await Promise.all(['owz_realm','owpa_home','owzp_class','owzp_lv','owzp_xp'].map(o=>score(name,o)))
    check(allEq(before,after)&&!corrections,'same profile and no corrections throughout')
    const full=rows.length===meta.cells && sameC(rows.at(-1),meta.home)
    return {scope:outboundOnly?'one-way exact dry stride only':full?'Threshold Archive to '+meta.sanctuary+' and back':'Threshold Archive to Folded Slate border and back only',realm,
      setupTeleport:setupPlacement?setup:null,outward,returned,...(outlook?{outlook}:{}),forcedCorrections:corrections,profileBefore:before,profileAfter:after,
      fullArchiveToSanctuaryVerified:!outboundOnly&&full}
  } catch(error) {
    throw Error('Archive hike failed at local segment '+currentStep+': '+error.message,{cause:error})
  } finally { bot.off('forcedMove',forced);bot.clearControlStates() }
}
