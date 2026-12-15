// Orthographic renderer for the inventory. One shared source of cuboids for icons, editor and game.
import fs from 'node:fs'
const input=fs.readFileSync(0),line=input.indexOf(10),{keys,gear,items,mesh,book}=JSON.parse(input.subarray(0,line))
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
 for(let i=W+1;i<L-W-1;i++){
  let x=(i%W)/2,y=(i>>7)/2,j=pigment[i],z=dep[i]
  let up=dep[i-W],left=dep[i-1],down=dep[i+W],right=dep[i+1]
  if(j<0){
   if(Math.max(up,left,right,down,dep[i-W-1],dep[i+W-1],dep[i-W+1],dep[i+W+1],dep[i+2],dep[i-2],dep[i+2*W]??-1e4,dep[i-2*W]??-1e4)<-1e3)continue
   tex.set([28,19,39,255],i*4);continue
  }
  let light=normal[i]+(61-y-x)*.0034
  if(z<Math.max(up,left)-1.15)light*=.73
  if(z>Math.min(up,left)+1.4)light+=.26
  if(z>Math.min(right,down)+1.1)light*=.72
  if(z<Math.min(down,right)-1.8)light*=.8
  if(Math.min(right,down)<-1e3)light*=.67
  let shine=z-up>1.1&&z-left>1.2||((x+y*2)%23<2&&light>1.01)
  let bright=shine?43:0
  if(shine&&light>=1.1)bright=78
  for(let b=0;b<3;b++)tex[i*4+b]=pin(Math.round(pal[j][b]*light+bright+(b===2?9:0)),11,255)
  tex[i*4+3]=255
 }
 const result=Buffer.alloc(tile)
 for(let i=0;i<4096;i++){
  let ix=(i>>6)*2*W+2*(i%64),offsets=[ix,ix+1,ix+W,ix+W+1].filter(t=>tex[4*t+3])
  if(offsets.length<2)continue
  for(let c=0;c<3;c++)result[4*i+c]=Math.round(offsets.reduce((a,t)=>a+tex[4*t+c],0)/offsets.length)
  result[4*i+3]=255
 }
 return result
}
const projected=Object.fromEntries(mesh.map(d=>[d.id,project(d)]))
for(let k of keys)if(projected[430000+k])source[k]=projected[430000+k]
process.stdout.write(Buffer.concat([...keys.map(k=>source[k]),...gear.map(g=>projected[g.model])]))
