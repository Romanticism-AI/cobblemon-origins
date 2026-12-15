// Orthographic renderer for the inventory. One shared source of cuboids for icons, editor and game.
import {part} from './parts.mjs'
import fs from 'node:fs'
const input=fs.readFileSync(0),line=input.indexOf(10),{keys,gear,items,mesh,book,parts}=JSON.parse(input.subarray(0,line))
const tile=64*64*4,tiles=Array.from({length:keys.length},(_,i)=>input.subarray(line+1+i*tile,line+1+(i+1)*tile))
const source=Object.fromEntries(keys.map((k,i)=>[k,tiles[i]]))
const rgb=c=>[0,2,4].map(i=>parseInt(c.slice(i,i+2),16)),pin=(x,l,h)=>Math.min(h,Math.max(x,l))
function project(m){
 const W=128,L=W*W,tex=Buffer.alloc(L*4),dep=new Float32Array(L).fill(-1e4),normal=new Float32Array(L),pigment=new Int16Array(L).fill(-1)
 let {kind,colors,cubes}=m,tool=['bow','dagger','short_spear','focus_sword','wand','staff','crossbow'].includes(kind)
 const yaw=kind==='ring'?-.39:tool?-.32:-.39,pitch=kind==='ring'?.53:kind==='pendant'?.09:.25,roll=tool?.68:kind==='drop'?-.16:0,
 C=Math.cos,S=Math.sin,c=C(yaw),s=S(yaw),p=C(pitch),q=S(pitch)
 const axes=[[c,-s*q,-s*p],[0,-p,q],[s,c*q,c*p]].map(([a,b,z])=>[C(roll)*a-S(roll)*b,S(roll)*a+C(roll)*b,z])
 const pal=colors.map(rgb)
 let minX=100,minY=100,maxX=-100,maxY=-100
 let points=cubes.map(cube=>{
  let o=[0,0,0],ext=[0,0,0]
  for(let i=0;i<3;i++)for(let j=0;j<3;j++){o[j]+=cube[i]*axes[i][j];ext[j]+=cube[3+i]*Math.abs(axes[i][j])/2}
  minX=Math.min(minX,o[0]-ext[0]);maxX=Math.max(maxX,o[0]+ext[0]);minY=Math.min(minY,o[1]-ext[1]);maxY=Math.max(maxY,o[1]+ext[1])
  return o
 })
 let k=114/Math.max(maxX-minX,maxY-minY)
 cubes.forEach((cube,j)=>{
  let center=points[j].map((n,i)=>i===2?k*n:64+(n-(i?(minY+maxY):(minX+maxX))*.5)*k)
  for(let f=0;f<3;f++){
   let face=axes[f],sign=face[2]>0?1:-1;if(Math.abs(face[2])<.001)continue
   let t=(f+1)%3,r=(f+2)%3,u=axes[t],v=axes[r],du=cube[3+t]*k*.5,dv=cube[3+r]*k*.5
   let [X,Y,Z]=center.map((a,i)=>a+sign*face[i]*cube[3+f]*k*.5)
   let dx=Math.abs(u[0])*du+Math.abs(v[0])*dv,dy=Math.abs(u[1])*du+Math.abs(v[1])*dv
   let det=u[0]*v[1]-v[0]*u[1],light=.71+sign*(-face[0]*.29-face[1]*.47+face[2]*.24)
   for(let y=Math.floor(Y-dy);y<Y+dy;y++)for(let x=Math.floor(X-dx);x<X+dx;x++){
    let a=((x+.5-X)*v[1]-(y+.5-Y)*v[0])/det,b=((y+.5-Y)*u[0]-(x+.5-X)*u[1])/det
    if(Math.abs(a)>du||Math.abs(b)>dv)continue
    let z=Z+a*u[2]+b*v[2],i=y*W+x;if(z<=dep[i])continue
    dep[i]=z;normal[i]=light;pigment[i]=cube[6]
   }
  }
 })
 // One winning surface per native pixel. Give edges their own ink cell.
 const result=Buffer.alloc(4096),bands=new Int16Array(1024).fill(-1)
 const shade=(base,target,rate)=>base.map((v,i)=>Math.round(v*(1-rate)+rate*target[i]))
 const ink=[27,21,42],milk=[255,246,212],ramp=[...pal,shade(pal[2],ink,.42),shade(pal[7],milk,.44),shade(pal[7],ink,.39),shade(pal[4],ink,.47),ink,shade(pal[3],pal[4],.4),shade(pal[5],milk,.53)]
 const lo=[0,4,8,13,11,1,2,10],hi=[4,5,6,3,1,14,3,9]
 for(let j=1;j<31;j++)for(let i=1;i<31;i++){
  let C=(4*j+2)*W+4*i+2,n=pigment[C]; if(n<0) continue
  let z=dep[C],t=dep[C-4*W],l=dep[C-4],b=dep[C+4*W],r=dep[C+4]
  let bright=z>t+3||z>l+3,dim=z>b+4||z>r+4
  if(dim&&Math.min(b,r)<-1000)n=lo[n]
  else if(z<Math.max(t,l)-3.6)n=lo[n]
  else if(bright&&normal[C]>.7)n=hi[n]
  else if(dim||normal[C]<.74)n=lo[n]
  else if(normal[C]>1.12)n=hi[n]
  bands[j*32+i]=n
 }
 for(let j=0;j<1024;j++){
  let n=bands[j];if(n<0){
   if(![1,-1,32,-32].some(k=>bands[j+k]>=0))continue
   n=12
  }
  result.set([...ramp[n],255],4*j)
 }
 return result
}
const projected=Object.fromEntries(mesh.map(d=>[d.id,project(d)]))
function loot(k){
 const record=parts[items[k].species]
 if(record)return part(record)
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
process.stdout.write(Buffer.concat([...keys.map(k=>projected[430000+k]??loot(k)),...gear.map(g=>projected[g.model])]))
