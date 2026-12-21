'use strict';
const fs=require('fs'),{Dex}=require(process.argv[2]+'/sim');
const input=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
const dex=Dex.mod('cobblemon');
const moves={};
for(const id of input.uniqueMoves){
  const m=dex.moves.get(id);
  moves[id]={exists:m.exists,category:m.category||null,type:m.type||null,basePower:m.basePower||0,
    isNonstandard:m.isNonstandard||null,accuracy:m.accuracy??null,target:m.target||null,
    dynamic:typeof m.basePowerCallback==='function',damage:m.damage??null,
    damageCallback:typeof m.damageCallback==='function',ohko:m.ohko||false,
    selfdestruct:m.selfdestruct||null};
}
console.log(JSON.stringify({nodeVersion:process.version,moves}));
