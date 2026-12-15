// Compile material sprites separately from equipment.
import {part} from './parts.mjs'
import fs from 'node:fs'
const input=fs.readFileSync(0),line=input.indexOf(10),{keys,items,parts}=JSON.parse(input.subarray(0,line))
const tile=64*64*4,tiles=Array.from({length:keys.length},(_,i)=>input.subarray(line+1+i*tile,line+1+(i+1)*tile))
const source=Object.fromEntries(keys.map((k,i)=>[k,tiles[i]]))
function loot(k){
 const record=parts[items[k].species]
 if(record)return part(record)
 // Use the parent's ore, timber or botanical colour. Stitches distinguish hide grades.
 const pattern=['ingot','board','wrap','leather','setting','vial',null,'slab'][Math.floor((k-4100)/10)]
 if(pattern){
  const ties=['e9964a','b6d9ee','c88ef6'][k%10]
  const band=pattern==='setting'?['54a795','76d8cc','fa826a'][k%10]:pattern==='vial'?'78bcd4':'744231'
  const base=pattern==='leather'?['c17b41','a85435','784038'][k%10]:items[k].base
  return part({pattern,colors:base+' '+band+' '+ties})
 }
 if(k===4024)return part({pattern:'resin',colors:'e98524 ffc632 ffe89d'})
 if(k===4020)return part({pattern:'leather',colors:'d4a15d 815329 eeba75'})
 // Existing hand-painted source sheets are read at twice the game grid.
 let out=Buffer.alloc(4096)
 for(let y=0;y<32;y++)for(let x=0;x<32;x++){
  let p=4*(128*y+2*x),c=[p,p+4,p+256,p+260].filter(q=>source[k][q+3]>=128)
  if(c.length<2)continue
  let q=c[Math.floor(c.length/2)]
  out.set(source[k].subarray(q,q+3),(32*y+x)*4);out[(32*y+x)*4+3]=255
 }
 return out
}
process.stdout.write(Buffer.concat(keys.map(loot)))
