'use strict';
// Exact bundled engine only; no native server/client/activation.
const fs=require('fs'),{Battle}=require(process.argv[2]+'/sim');
const input=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
const format={mod:'cobblemon',gameType:'singles',gen:9,ruleset:['Obtainable','+Past','+Unobtainable'],effectType:'Format'};
const ids=['00000000-0000-0000-0000-000000000001','00000000-0000-0000-0000-000000000002'];
function need(q,msg){if(!q)throw Error(msg)}
function set(b,s,i){
  return {name:s.species,species:s.species,level:s.level,ability:s.ability,uuid:'10000000-0000-0000-0000-00000000000'+(i+1),
    moves:s.moves,movesInfo:s.moves.map(id=>({pp:b.dex.moves.get(id).pp,maxPp:b.dex.moves.get(id).pp})),
    nature:'Serious',evs:{hp:0,atk:0,def:0,spa:0,spd:0,spe:0},ivs:{hp:15,atk:15,def:15,spa:15,spd:15,spe:15}};
}
function run(player,seed){
  const b=new Battle({format,seed:[seed,2,3,4],send:()=>{}});
  need(b.sides.length===2&&b.format.gameType==='singles','wrong pinned singles format');
  b.setPlayer('p1',{name:ids[0],team:[set(b,player,0)]});need(!b.started,'one side started');
  b.setPlayer('p2',{name:ids[1],team:[set(b,input.guardian,1)]});need(b.started,'two native slots did not start');
  for(let iter=0;!b.ended&&iter<60;iter++){
    for(const side of b.sides){
      if(b.ended)break;
      const own=side.active[0],foe=b.sides[side.id==='p1'?1:0].active[0];
      if(!side.activeRequest||side.activeRequest.wait||!own||own.fainted)continue;
      const choices=own.getMoveRequestData().moves.map((m,i)=>({...m,index:i+1})).filter(m=>!m.disabled&&m.pp>0);
      let best=-1,choice;
      for(const m of choices){
        const md=b.dex.moves.get(m.id);
        const eff=md.type==='Water'&&foe.ability==='waterabsorb'?0:(b.dex.getImmunity(md.type,foe)?Math.pow(2,b.dex.getEffectiveness(md.type,foe)):0);
        const score=md.basePower*eff*(own.types.includes(md.type)?1.5:1);
        if(score>best){best=score;choice=m;}
      }
      need(b.choose(side.id,choice?'move '+choice.index:'default'),'invalid native choice');
    }
  }
  if(!b.ended)return {outcome:'censored',turns:b.turn};
  const wins=b.log.filter(x=>x.startsWith('|win|'));
  if(wins.length===0){
    need(b.log.some(x=>x==='|tie|'||x==='|tie'),'missing exact singleton win');
    return {outcome:'tie',turns:b.turn};
  }
  need(wins.length===1&&(wins[0]==='|win|'+ids[0]||wins[0]==='|win|'+ids[1]),'invalid native singleton winner protocol');
  const win=wins[0]==='|win|'+ids[0];
  need(b.sides[win?1:0].active[0].hp===0,'winner before opposing specimen fainted');
  return {outcome:win?'human':'wild',turns:b.turn};
}
const results=input.players.map(player=>{
  let outcomes={human:0,wild:0,tie:0,censored:0},turns=[];
  for(let seed=1;seed<=input.seeds;seed++){let r=run(player,seed);outcomes[r.outcome]++;turns.push(r.turns)}
  turns.sort((a,b)=>a-b);
  return {player,...outcomes,minTurns:turns[0],medianTurns:turns[Math.floor(turns.length/2)],maxTurns:turns[turns.length-1]};
});
console.log(JSON.stringify({format,results,seeds:input.seeds,nodeVersion:process.version,actualNativeBattle:false}));
