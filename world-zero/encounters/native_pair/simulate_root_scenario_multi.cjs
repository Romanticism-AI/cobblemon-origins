'use strict';
// Exact pinned stock engine and direct positive native protocol damage only.
const fs=require('fs'),{Battle}=require(process.argv[2]+'/sim');
const input=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
const format={mod:'cobblemon',gameType:'multi',gen:9,ruleset:['Obtainable','+Past','+Unobtainable'],effectType:'Format'};
const ids=[1,2,3,4].map(n=>'00000000-0000-0000-0000-00000000000'+n);
function need(q,msg){if(!q)throw Error(msg)}
function mon(b,s,i){return {species:s.species,name:s.species,level:s.level,ability:s.ability,uuid:'10000000-0000-0000-0000-00000000000'+(i+1),
 moves:s.moves,movesInfo:s.moves.map(x=>({pp:x===s.scenarioAffordance&&s.scenarioPp!==null&&s.scenarioPp!==undefined?s.scenarioPp:b.dex.moves.get(x).pp,maxPp:b.dex.moves.get(x).pp})),nature:'Serious',
 evs:{hp:0,atk:0,def:0,spa:0,spd:0,spe:0},ivs:{hp:15,atk:15,def:15,spa:15,spd:15,spe:15}};}
function run(row,seed){
 const b=new Battle({format,seed:[seed,2,3,4],send:()=>{}});
 const sides=[row.root,row.guardian,row.partner,row.support];
 for(let i=0;i<4;i++){
   b.setPlayer('p'+(i+1),{name:ids[i],team:[mon(b,sides[i],i)]});
   need(i===3?b.started:!b.started,'wrong four-side startup');
 }
 const wildSlots=['p2a','p4b'];const max={p2a:b.sides[1].active[0].maxhp,p4b:b.sides[3].active[0].maxhp};
 for(let iter=0;!b.ended&&iter<60;iter++){
   for(const side of b.sides){
     if(b.ended)break;
     let idx=+side.id[1],a=side.active[0];
     if(!side.activeRequest||side.activeRequest.wait||!a||a.fainted)continue;
     const opts=a.getMoveRequestData().moves.map((x,i)=>({...x,index:i+1})).filter(m=>!m.disabled&&m.pp>0);
     const foes=(idx===1||idx===3?[b.sides[1],b.sides[3]]:[b.sides[0],b.sides[2]])
       .map((v,i)=>({target:v.active[0],location:i+1})).filter(v=>v.target&&!v.target.fainted);
     if(!opts.length||!foes.length){need(b.choose(side.id,'default'),'native auto fallback refused');continue;}
     let choice,target;
     if(idx===2||idx===4){
       let preferred=idx===2?(b.turn%2===0?row.signature:row.basic):row.supportBasic;
       choice=opts.find(x=>x.id===preferred)||opts[0];target=foes[(b.turn+idx)%foes.length];
     }else{
       let best=-1;
       for(const x of opts){
         let m=b.dex.moves.get(x.id);
         for(const f of foes){
           let eff=b.dex.getImmunity(m.type,f.target)?Math.pow(2,b.dex.getEffectiveness(m.type,f.target)):0;
           if(m.type==='Water'&&f.target.ability==='waterabsorb')eff=0;
           // Use an immediately damaging stock move, never a hidden stat buff.
           let power=m.basePower;
           if(['lowkick','flail'].includes(x.id)&&typeof m.basePowerCallback==='function')power=m.basePowerCallback.call(b,a,f.target,m);
           let score=power*eff*(a.types.includes(m.type)?1.5:1);
           if(score>best){best=score;choice=x;target=f;}
         }
       }
     }
     let targeting=['normal','any','adjacentFoe'].includes(choice.target);
     need(b.choose(side.id,'move '+choice.index+(targeting?' '+target.location:'')),'invalid actual native choice '+row.label+' '+side.id);
   }
 }
 if(!b.ended)return {outcome:'censored',first:false,second:false,turns:b.turn};
 const win=b.log.filter(x=>x.startsWith('|win|'));
 let outcome='tie';
 if(win.length===1){
   let actual=win[0].slice(5).split(' & ').sort().join(',');
   if(actual===[ids[0],ids[2]].sort().join(','))outcome='human';
   else if(actual===[ids[1],ids[3]].sort().join(','))outcome='wild';
   else throw Error('wrong native original pair terminal actors');
 }else need(win.length===0&&b.log.some(x=>x==='|tie|'||x==='|tie'),'missing exact terminal');
 if(outcome==='human')need(b.sides[1].active[0].hp===0&&b.sides[3].active[0].hp===0,'opponents not both fainted');
 if(outcome==='wild')need(b.sides[0].active[0].hp===0&&b.sides[2].active[0].hp===0,'players not both fainted');
 let hp={...max},last=null,contributed=new Set();
 for(const line of b.log){
   if(line.startsWith('|turn|')||line.startsWith('|switch|')||line.startsWith('|faint|')){last=null;continue;}
   let move=line.match(/^\|move\|(p[1-4][ab]): /);
   if(move){last=move[1];continue;}
   const hit=line.match(/^\|-(damage|heal)\|(p[24][ab]): [^|]*\|([0-9]+)(?:\/([0-9]+))?(?:\s|\||$)/);
   if(!hit||!wildSlots.includes(hit[2]))continue;
   const target=hit[2],amount=Number(hit[3]),den=hit[4]===undefined?null:Number(hit[4]);
   if(!(den===max[target]||(amount===0&&den===null)))continue; // only actual private HP, not public percentage
   if(hit[1]==='damage'&&amount<hp[target]&&last&&['p1a','p3b'].includes(last)&&!line.includes('|[from]')){
     contributed.add(last);
   }
   hp[target]=amount;
 }
 return {outcome,first:contributed.has('p1a'),second:contributed.has('p3b'),turns:b.turn};
}
const results=input.cases.map(row=>{
 let human=0,wild=0,tie=0,censored=0,bothClear=0,firstDamage=0,secondDamage=0,turns=[];
 for(let seed=1;seed<=input.seeds;seed++){
   let r=run(row,seed);turns.push(r.turns);
   if(r.outcome==='human'){human++;if(r.first&&r.second)bothClear++;}
   else if(r.outcome==='wild')wild++;else if(r.outcome==='tie')tie++;else censored++;
   if(r.first)firstDamage++;if(r.second)secondDamage++;
 }
 turns.sort((a,b)=>a-b);
 return {...row,human,wild,tie,censored,bothDirectDamageAndWin:bothClear,firstPositiveDirectDamage:firstDamage,secondPositiveDirectDamage:secondDamage,medianTurns:turns[Math.floor(turns.length/2)]};
});
console.log(JSON.stringify({format,results,seeds:input.seeds,nodeVersion:process.version,actualNativeGame:false}));
