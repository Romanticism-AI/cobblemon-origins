// Native scoreboard reads only. Fit in the narrow 8..14 game-tick window.
export async function pulse(score,waitUntil,holder,last,clock,time) {
  const accepted=await score(holder,last)
  await waitUntil(async()=>(await score(clock,time))-accepted>=8,'native quality window',2400)
}

export async function mixedOrder({current,grade,crafted,trigger,check,artisan,other,rank,code,name,material,gather,home,wear}) {
  const ledger=async()=>Promise.all([artisan,other,rank,'owzp_lv','owzp_xp','owzp_pt',wear].map(current))
  const grades=()=>[1,2,3].map(grade)
  const equals=(a,b,msg)=>check(JSON.stringify(a)===JSON.stringify(b),msg)
  await gather(1,0)
  await home()
  equals(grades(),[1,1,0],'authentic Q1 and Q2; no Q3 available')
  const before=await ledger()
  check(before[0]===1 && crafted(2)===0,'Q2 mastery earned only through the earlier Q1 order')
  await trigger(code,`Need 2 authentic ${material} Q2 or better.`)
  equals(grades(),[1,1,0],'denied Q2 order consumes neither Q1 nor Q2')
  equals(await ledger(),before,'denied Q2 order leaves practice, wear, and class unchanged')
  check(crafted(2)===0,'Q1 cannot satisfy Q2 eligibility')
  await gather(3,1)
  await gather(3,2)
  await home()
  equals(grades(),[1,1,2],'authentic Q1, Q2 and two Q3 before craft')
  const ready=await ledger()
  await trigger(code,`${name} Q2 crafted.`)
  equals(grades(),[1,0,1],'craft used Q2 plus one Q3, retaining the Q1 and one Q3')
  check(crafted(2)===1,'one genuine selected Q2 output')
  equals(await ledger(),[ready[0]+1,ready[1],ready[2]+1,...ready.slice(3)],
    'only the selected profession and aggregate workshop rank advanced')
  return {qualifiedQ2:true,lowGradeRejected:true,gradedInputsBefore:[1,1,2],
    gradedInputsAfter:[1,0,1],q2Outputs:1,localPracticeDelta:1,unrelatedPracticeDelta:0,
    classXpDelta:0,craftWearDelta:0,materialInjected:false}
}
