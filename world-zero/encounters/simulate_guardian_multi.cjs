// Pinned bundled Cobblemon Showdown JavaScript only. No native Minecraft,
// Fabric, authenticated clients, actual NPC spawn, or progression.
'use strict';
const fs=require('fs');
const {Battle}=require(process.argv[2]+'/sim');
const input=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
const format={mod:'cobblemon',gameType:'multi',gen:9,ruleset:['Obtainable','+Past','+Unobtainable'],effectType:'Format'};
const ids=[1,2,3,4].map(n=>'00000000-0000-0000-0000-00000000000'+n);
const uid=n=>'10000000-0000-0000-0000-00000000000'+n;
function need(ok,msg){if(!ok)throw Error(msg)}
function mon(b,s,n){
  need(s.moves.every(id=>b.dex.moves.get(id).exists),'unknown native move');
  return {name:s.species,species:s.species,level:s.level,ability:s.ability,uuid:uid(n),moves:s.moves,
    movesInfo:s.moves.map(id=>({pp:b.dex.moves.get(id).pp,maxPp:b.dex.moves.get(id).pp})),
    nature:'Serious',evs:s.evs||{hp:0,atk:0,def:0,spa:0,spd:0,spe:0},ivs:s.ivs||{hp:15,atk:15,def:15,spa:15,spd:15,spe:15}};
}
function start(specimens,seed){
  let b=new Battle({format,seed:[seed,2,3,4],send:()=>{}});
  need(b.format.gameType==='multi'&&b.sides.length===4&&b.gen===9,'wrong actual engine format');
  for(let i=0;i<3;i++){b.setPlayer('p'+(i+1),{name:ids[i],team:[mon(b,specimens[i],i+1)]});need(!b.started,'incomplete symmetric battle started');}
  b.setPlayer('p4',{name:ids[3],team:[mon(b,specimens[3],4)]});
  need(b.started&&b.turn===1,'complete four-slot actual engine did not start');
  return b;
}
function battle(p,pair,seed){
  const b=start([pair[0],p.guardian,pair[1],p.support],seed);
  let turns=0;
  for(;!b.ended&&turns<60;turns++){
    let turn=b.turn;
    for(const side of b.sides){
      if(b.ended)break;
      let idx=+side.id[1],active=side.active[0];
      if(!side.activeRequest||side.activeRequest.wait||!active||active.fainted)continue;
      let available=active.getMoveRequestData().moves.map((m,i)=>({...m,index:i+1})).filter(m=>!m.disabled&&m.pp>0);
      let foes=(idx===1||idx===3?[b.sides[1],b.sides[3]]:[b.sides[0],b.sides[2]])
        .map((s,i)=>({target:s.active[0],location:i+1})).filter(t=>t.target&&!t.target.fainted);
      if(!available.length||!foes.length){need(b.choose(side.id,"default"),"native default choice refused");continue;}
      let m,target;
      if(idx===2){
        let order=[];const pressured=100*active.hp<=35*active.maxhp;
        if(!pressured&&p.opening&&turn===p.openingTurn)order.push(p.opening);
        order.push(...(turn%(pressured?2:p.rhythm)===0?[p.signature,p.basic]:[p.basic,p.signature]));
        m=order.map(id=>available.find(x=>x.id===id)).find(Boolean)||available[0];target=foes[(turn-1)%foes.length];
      }else if(idx===4){
        const supportMove=p.supportSignature&&turn%2===0?p.supportSignature:p.supportBasic;
        m=available.find(x=>x.id===supportMove)||available[0];target=foes[turn%foes.length];
      }else{
        // Synthetic example only: choose highest observed base power × type
        // matchup × STAB; no claimed optimal skills, build, healing or AI.
        let best=-1;
        for(const option of available){
          const md=b.dex.moves.get(option.id);
          for(const foo of foes){
            const effective=b.dex.getImmunity(md.type,foo.target)?Math.pow(2,b.dex.getEffectiveness(md.type,foo.target)):0;
            const score=md.basePower*effective*(active.types.includes(md.type)?1.5:1);
            if(score>best){best=score;m=option;target=foo}
          }
        }
      }
      const targeting=['normal','any','adjacentFoe'].includes(m.target);
      const cmd='move '+m.index+(targeting?' '+target.location:'');
      need(b.choose(side.id,cmd),'illegal actual engine command '+p.site+' '+side.id+' '+cmd);
    }
  }
  if(!b.ended&&input.balanceStudy)return {outcome:'censored',turns:b.turn,hp:b.sides.map(s=>s.active[0]?.hp||0)};
  need(b.ended,'bounded engine battle did not end '+p.site);
  const win=b.log.filter(x=>x.startsWith('|win|'));
  let outcome;
  if(win.length===1){
    const winners=win[0].slice(5).split(' & ').sort();
    if(JSON.stringify(winners)===JSON.stringify([ids[0],ids[2]].sort()))outcome='humanPair';
    else if(JSON.stringify(winners)===JSON.stringify([ids[1],ids[3]].sort()))outcome='wildPair';
    else throw Error('actual engine missing complete winner-side pair '+win[0]);
  }else{
    need(win.length===0&&b.log.some(s=>s==='|tie|'||s==='|tie'),'missing exact native protocol winner');
    outcome='tie';
  }
  const hp=b.sides.map(s=>s.active[0]?.hp||0);
  need(outcome==='tie'||(outcome==='humanPair'?hp[1]===0&&hp[3]===0:hp[0]===0&&hp[2]===0),
    'winner before both opposite native specimens fainted');
  return {outcome,turns:b.turn,hp};
}
function summarize(p,pair,seeds,seedStart=1){
  let wins={humanPair:0,wildPair:0,tie:0},turns=[];
  if(input.balanceStudy)wins.censored=0;
  for(let seed=seedStart;seed<seedStart+seeds;seed++){let r=battle(p,pair,seed);wins[r.outcome]++;turns.push(r.turns)}
  turns.sort((a,b)=>a-b);
  return {pair:pair.map(x=>({species:x.species,level:x.level,moves:x.moves,ability:x.ability})),...wins,
    minTurns:turns[0],medianTurns:turns[Math.floor(turns.length/2)],maxTurns:turns[turns.length-1]};
}
function lifeDew(h){
  const b=start([h.first,h.guardian,h.second,h.support],3);
  const max=b.sides[0].active[0].maxhp;
  for(const [p,c] of [['p1','move 1 1'],['p2','move 1'],['p3','move 1'],['p4','move 2 1']])need(b.choose(p,c),'Life Dew engine action invalid');
  const proto=b.log;
  const i=proto.findIndex(s=>s.startsWith('|move|p3b:')&&s.includes('|Life Dew|'));
  need(i>=0&&proto[i].includes('|[spread] p1a,p3b'),'native Life Dew spread did not include exact allies');
  const privateHp=new RegExp('^\\|-(damage|heal)\\|p1a: [^|]*\\|([0-9]+)/'+max+'(?: |$)');
  let before=null,after=null;
  for(let k=0;k<proto.length;k++){
    const m=proto[k].match(privateHp);if(!m)continue;
    if(k<i&&m[1]==='damage')before=Number(m[2]);
    if(k>i&&m[1]==='heal'){after=Number(m[2]);break;}
  }
  need(before!==null&&after!==null&&after>before&&after<=max,'actual positive teammate HP restoration absent');
  need(proto.slice(i).some(s=>s.startsWith('|-heal|p3b:')),'expected own heal also observed');
  return {species:'Togepi',nativeLevel:8,move:'Life Dew',primary:'p3b',spread:['p1a','p3b'],
    partnerHpBefore:before,partnerHpAfter:after,partnerMaxHp:max,ownHealObserved:true,ownHealContribution:false};
}
if(input.balanceStudy){
  const sites=input.cases.map(p=>({site:p.site,realm:p.realm,variant:p.variant,guardian:p.guardian,support:p.support,
    choices:p.pairs.map(pair=>summarize(p,pair,input.seeds,input.seedStart||1))}));
  console.log(JSON.stringify({seedsPerPair:input.seeds,seedStart:input.seedStart||1,format:format,sites}));
  process.exit(0);
}
const sites=input.cases.map(p=>({site:p.site,realm:p.realm,guardian:p.guardian,support:p.support,
  baseline:summarize(p,p.pairs[0],input.seeds),alternative:summarize(p,p.pairs[1],input.seeds)}));
console.log(JSON.stringify({seedsPerPair:input.seeds,format:format,missingFourthNeverStarts:true,
  terminalLogCompleteOpposingPairs:true,lifeDew:lifeDew(input.heal),sites}));
