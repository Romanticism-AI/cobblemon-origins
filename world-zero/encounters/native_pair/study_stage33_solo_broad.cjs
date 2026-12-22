'use strict';
// Exact bundled engine only; no native server/client/activation.
const fs=require('fs'),{Battle}=require(process.argv[2]+'/sim');
const input=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
const format={mod:'cobblemon',gameType:'singles',gen:9,ruleset:['Obtainable','+Past','+Unobtainable'],effectType:'Format'};
const ids=['00000000-0000-0000-0000-000000000001','00000000-0000-0000-0000-000000000002'];
function need(q,msg){if(!q)throw Error(msg)}
function set(b,s,i){
  return {name:s.species,species:s.species,level:s.level,ability:s.ability,uuid:'10000000-0000-0000-0000-00000000000'+(i+1),
    moves:s.moves,movesInfo:s.moves.map(id=>({pp:s.scenarioCharges&&Object.hasOwn(s.scenarioCharges,id)?s.scenarioCharges[id]:(id===s.scenarioAffordance&&s.scenarioPp!==null&&s.scenarioPp!==undefined?s.scenarioPp:b.dex.moves.get(id).pp),maxPp:b.dex.moves.get(id).pp})),
    nature:'Serious',evs:{hp:0,atk:0,def:0,spa:0,spd:0,spe:0},ivs:{hp:15,atk:15,def:15,spa:15,spd:15,spe:15}};
}
function run(player,seed,guardian){
  const b=new Battle({format,seed:[seed,2,3,4],send:()=>{}});
  need(b.sides.length===2&&b.format.gameType==='singles','wrong pinned singles format');
  b.setPlayer('p1',{name:ids[0],team:[set(b,player,0)]});need(!b.started,'one side started');
  b.setPlayer('p2',{name:ids[1],team:[set(b,guardian,1)]});need(b.started,'two native slots did not start');
  let positive=false;
  for(let iter=0;!b.ended&&iter<60;iter++){
    const logStart=b.log.length;
    for(const side of b.sides){
      if(b.ended)break;
      const own=side.active[0],foe=b.sides[side.id==='p1'?1:0].active[0];
      if(!side.activeRequest||side.activeRequest.wait||!own||own.fainted)continue;
      const choices=own.getMoveRequestData().moves.map((m,i)=>({...m,index:i+1})).filter(m=>!m.disabled&&m.pp>0);
      let best=-1,bestEffect=-1,choice;
      for(const m of choices){
        const md=b.dex.moves.get(m.id);
        const eff=md.type==='Water'&&foe.ability==='waterabsorb'?0:(b.dex.getImmunity(md.type,foe)?Math.pow(2,b.dex.getEffectiveness(md.type,foe)):0);
        let power=md.basePower;
        if(typeof md.damage==="number"&&md.damage>0)power=Math.max(power,md.damage*2);
        if(md.damage==="level")power=Math.max(power,own.level*2);
        if(['lowkick','flail'].includes(m.id)&&typeof md.basePowerCallback==='function')power=md.basePowerCallback.call(b,own,foe,md);
        if(m.id==='magnitude')power=71; // selection heuristic only; native engine rolls actual magnitude
        const score=power*eff*(own.types.includes(md.type)?1.5:1);
        if(score>best||(input.preferNeutralTies===true&&score===best&&eff>bestEffect)){best=score;bestEffect=eff;choice=m;}
      }
      // Explicitly proposed stock AI cadence only; no damage/HP mutation.
      // A weak normal/ghost/poison primer is preferred when it can hit;
      // fallback handles type immunity rather than hard-locking the root.
      if(side.id==='p2'&&guardian.primary){
        const primaryType=b.dex.moves.get(guardian.primary).type;
        const avoid=guardian.avoidSuperEffective&&b.dex.getEffectiveness(primaryType,foe)>0;
        const preferred=(guardian.primaryAgainstGhost&&foe.types.includes('Ghost'))||avoid?guardian.primaryAgainstGhost:guardian.primary;
        const primary=choices.find(m=>m.id===preferred);
        if(primary){
          const md=b.dex.moves.get(primary.id);
          const immune=!b.dex.getImmunity(md.type,foe)||(md.type==='Water'&&foe.ability==='waterabsorb');
          if(!immune)choice=primary;
        }
      }
      if(side.id==='p2'&&guardian.typedCadence){
        const pressured=100*own.hp<=35*own.maxhp;
        const cadence=pressured?(guardian.pressureRhythm||2):guardian.rhythm;
        let order=[];
        if(!pressured&&guardian.opening&&b.turn===guardian.openingTurn)order.push(guardian.opening);
        order.push(...(b.turn%cadence===0?[guardian.signature,guardian.basic]:[guardian.basic,guardian.signature]));
        choice=order.map(id=>choices.find(m=>m.id===id)).find(Boolean)||choice;
      }else if(side.id==='p2'&&guardian.opening&&b.turn===guardian.openingTurn){const opening=choices.find(m=>m.id===guardian.opening);if(opening)choice=opening;}
      need(b.choose(side.id,choice?'move '+choice.index:'default'),'invalid native choice');
    }
    for(const line of b.log.slice(logStart))if(line.startsWith('|-damage|p2a:')&&!line.includes('[from]'))positive=true;
  }
  if(!b.ended)return {outcome:'censored',turns:b.turn,positive};
  const wins=b.log.filter(x=>x.startsWith('|win|'));
  if(wins.length===0){
    need(b.log.some(x=>x==='|tie|'||x==='|tie'),'missing exact singleton win');
    return {outcome:'tie',turns:b.turn,positive};
  }
  need(wins.length===1&&(wins[0]==='|win|'+ids[0]||wins[0]==='|win|'+ids[1]),'invalid native singleton winner protocol');
  const win=wins[0]==='|win|'+ids[0];
  need(b.sides[win?1:0].active[0].hp===0,'winner before opposing specimen fainted');
  return {outcome:win?'human':'wild',turns:b.turn,positive};
}
function summarize(guardian){return input.players.map(player=>{
  let outcomes={human:0,wild:0,tie:0,censored:0,positive:0,qualified:0},turns=[];
  for(let seed=input.seedStart||1;seed<(input.seedStart||1)+input.seeds;seed++){let r=run(player,seed,guardian);outcomes[r.outcome]++;if(r.positive){outcomes.positive++;if(r.outcome==='human')outcomes.qualified++}turns.push(r.turns)}
  turns.sort((a,b)=>a-b);
  return {player,...outcomes,minTurns:turns[0],medianTurns:turns[Math.floor(turns.length/2)],maxTurns:turns[turns.length-1]};
});}
if(input.guardians){
  const meta=new Battle({format,seed:[1,2,3,4],send:()=>{}});
  const variants=input.guardians.map(guardian=>({guardian,
    moveMetadata:guardian.moves.map(id=>{const move=meta.dex.moves.get(id);need(move.exists,'missing native move');
      return {id,type:move.type,basePower:move.basePower,isNonstandard:move.isNonstandard||null};}),
    results:summarize(guardian)}));
  console.log(JSON.stringify({format,variants,seeds:input.seeds,seedStart:input.seedStart||1,nodeVersion:process.version,actualNativeBattle:false}));
}else{
  console.log(JSON.stringify({format,results:summarize(input.guardian),seeds:input.seeds,nodeVersion:process.version,actualNativeBattle:false}));
}
