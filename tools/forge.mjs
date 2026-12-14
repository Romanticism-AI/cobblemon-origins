// Offline material compiler. The inputs are packed RGBA texture pages. Numeric IDs
// control model dispatch only. All shape decisions use the trade, family and stage.
import fs from 'node:fs';
let buffer=fs.readFileSync(0),end=buffer.indexOf(10);
const {keys,gear,items}=JSON.parse(buffer.subarray(0,end));
const tile=64*64*4, tiles=Array.from({length:341},(_,i)=>buffer.subarray(end+1+i*tile,end+1+(i+1)*tile));
if (tiles.at(-1).length!==tile) throw Error('Incomplete artwork');
const source=Object.fromEntries(keys.map((k,i)=>[k,tiles[i]]))
const order=['dagger','short_spear','focus_sword','wand','staff','whip','bow','crossbow','shield','chestplate','cloak','robe','gauntlets','boots','charm']
const fittings={
 ring:[[283,20,32,24],[284,24,35,23],[285,23,30,23],[336,32,19,20],[337,34,19,27]],
 pendant:[[286,31,40,25],[287,31,42,20],[338,32,41,25]],
 relic:[[288,32,30,25],[289,32,34,24],[290,32,32,27],[339,32,34,28],[340,32,32,28]]
}
const socket={
 dagger:[[22,39,17],[23,40,16],[26,36,16]],short_spear:[[27,38,16],[32,33,16],[30,36,17]],
 focus_sword:[[21,43,17],[27,38,16],[26,38,18]],wand:[[46,17,24],[46,20,24],[45,19,22]],
 staff:[[34,20,25],[37,18,21],[41,16,21]],whip:[[23,29,23],[27,26,18],[27,25,17]],
 bow:[[21,28,21],[32,29,17],[29,26,18]],crossbow:[[30,30,19],[28,32,20],[28,35,19]],
 shield:[[32,32,39],[32,30,32],[32,31,30]],chestplate:[[31,33,26],[32,34,27],[32,33,25]],
 cloak:[[32,24,21],[32,24,20],[32,18,21]],robe:[[32,30,19],[32,21,19],[32,18,18]],
 gauntlets:[[19,21,16],[17,22,16],[18,21,17]],boots:[[23,26,15],[20,17,16],[19,18,15]],
 charm:[[32,37,29],[32,32,27],[32,33,27]]
}
function metal(body,base,glint,power) {
 const tex=Buffer.alloc(tile)
 const pigments=[base,glint].map(k=>Array.from(Buffer.from(k,'hex')))
 for(let j=0;j<tile;j+=4){
  if(!body[j+3])continue
  let r=body[j],g=body[j+1],b=body[j+2],lum=(r*3+g*5+b*2)/10
  let hue=pigments[(r>b*1.4&&g>b*1.14)?1:0]
  let amount=power*(1-Math.min(1,Math.abs(lum-131)/144)**2)
  let value=.29*hue[0]+.58*hue[1]+.13*hue[2];
  for(let t=0;t<3;t++){
   let tint=lum<140?hue[t]*lum/(value*.37+92):hue[t]+(255-hue[t])*(lum-140)/115
   tex[j+t]=Math.max(0,Math.min(255,Math.round(body[j+t]*(1-amount)+tint*amount)))
  }
  tex[j+3]=255
 }
 return tex
}
function inlay(surface,gem,cx,cy,width){
 // Nearest coverage-weighted sampling of the species material at a fitting.
 let half=width>>1
 for(let y=0;y<width;y++)for(let x=0;x<width;x++){
  let dst=((cy+y-half)*64+cx+x-half)*4
  let r=0,g=0,b=0,a=0
  for(let u=0;u<4;u++)for(let v=0;v<4;v++){
   let src=(Math.floor((y+(v+.5)/4)*64/width)*64+Math.floor((x+(u+.5)/4)*64/width))*4
   if(!gem[src+3])continue
   r+=gem[src];g+=gem[src+1];b+=gem[src+2];a++
  }
  if(a<6)continue
  surface[dst]=Math.round(r/a);surface[dst+1]=Math.round(g/a);surface[dst+2]=Math.round(b/a);surface[dst+3]=255
 }
}
let rendered=[]
for(let g of gear) {
 let d=items[g.n],t=d.stage-1,f=fittings[g.kind],stem=d.code/10|0
 let [idx,x,y,w]=f?f[(stem+t)%f.length]:[291+3*order.indexOf(g.kind)+t,...socket[g.kind][t]]
 let tex=metal(tiles[idx],d.base,d.accent,f?.54:.67)
 inlay(tex,source[g.n],x,y,w)
 rendered.push(tex)
}
process.stdout.write(Buffer.concat([...keys.map(k=>source[k]),...rendered]))
