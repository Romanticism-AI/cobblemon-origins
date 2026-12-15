// Pixel coordinates share a registration grid with solid cells. Each piece has its own
// cross sections and material ramps. Z increases towards the viewer. No mesh projection.
const items={}
const PI=Math.PI,{round:R,abs:A,sqrt:Q,sin:S,cos:C}=Math
let vox,pal,id
function start(name,colors){
 id=name;vox=new Map()
 pal=('191729 372b3b 64403d 995542 c68250 f4bc6d fff1b4 fffbea '+colors).split(' ')
 if(pal.length!==15)throw Error(name)
}
function key(x,y,z){return (x+32)*4096+(y+32)*64+z+32}
function dot(x,y,z,c){
 x=R(x);y=R(y);z=R(z)
 if(z<-29||z>29||x<1||x>30||y<1||y>30)throw Error([id,x,y,z])
 let k=key(x,y,z)
 if(c<0)vox.delete(k);else vox.set(k,[x,y,z,c])
}
function col(x,y,a,b,c){for(let z=R(a);z<=R(b);z++)dot(x,y,z,c)}
function box(x,y,x2,y2,z,v,c){for(let i=x;i<=x2;i++)for(let j=y;j<=y2;j++)col(i,j,z,v,c)}
function line(c,w,z,b,...a){
 for(let j=2;j<a.length;j+=2){
  let x=a[j-2],y=a[j-1],dx=a[j]-x,dy=a[j+1]-y,n=Math.max(1,A(dx),A(dy))
  for(let i=0;i<=n;i++){
   let u=R(x+dx*i/n-w/2+.5),v=R(y+dy*i/n-w/2+.5)
   box(u,v,u+w-1,v+w-1,z,b,c)
  }
 }
}
function gem(x,y,z,rx,ry,r,colors){
 for(let u=-rx;u<=rx;u++)for(let v=-ry;v<=ry;v++){
  let d=(u/(rx+.25))**2+(v/(ry+.25))**2;if(d>1.02)continue
  let h=R(Q(Math.max(0,1-d))*r)
  let k=d>.69&&v>=0?0:v+.6*u>ry*.44?1:v+.7*u<-ry*.45?3:2
  col(x+u,y+v,z-h,z+h,colors[k])
 }
 dot(x-Math.floor(rx*.35),y-Math.floor(ry*.4),z+r,7)
}
// Build fittings outwards from the existing rear surface, keeping the inventory silhouette.
function reverse(paint){
 const back=new Map()
 for(let [x,y,z,c] of vox.values()){
  let key=x*32+y
  if(!back.has(key)||back.get(key)[2]>z)back.set(key,[x,y,z,c])
 }
 for(let [x,y,z,c] of back.values()){
  let trim=paint(x,y,z,c)
  if(trim)trim.forEach((material,i)=>dot(x,y,z-1-i,material))
 }
}
function stitch(){
 let todo=new Set(vox.keys()),groups=[]
 while(todo.size){
  let block=[],q=[todo.values().next().value];todo.delete(q[0])
  while(q.length){
   let k=q.pop();block.push(vox.get(k))
   for(let step of [1,-1,64,-64,4096,-4096])if(todo.delete(k+step))q.push(k+step)
  }
  groups.push(block)
 }
 return groups.sort((a,b)=>b.length-a.length)
}
// A full face joint, rather than a corner, is required in each object.
// Very thin diagonal lines sometimes need one or two shaded seam cells.
function finish(want=1){
 let count=0
 while(true){
  let groups=stitch()
  if(groups.length<=want)break
  let near=1000,a,b
  for(let u of groups.at(-1))for(let v of groups.slice(0,-1).flat()){
   let d=A(u[0]-v[0])+A(u[1]-v[1])+A(u[2]-v[2])
   if(d<near){a=u;b=v;near=d}
  }
  if(near>5||count++>50)throw Error('loose joint '+id+' '+a+' '+b)
  let [x,y,z,c]=a
  while(z!=b[2]){z+=Math.sign(b[2]-z);if(!vox.has(key(x,y,z)))dot(x,y,z,c)}
  while(y!=b[1]){y+=Math.sign(b[1]-y);if(!vox.has(key(x,y,z)))dot(x,y,z,c)}
  while(x!=b[0]){x+=Math.sign(b[0]-x);if(!vox.has(key(x,y,z)))dot(x,y,z,c)}
 }
 let pic=Array(1024).fill(15),zbuf=Array(1024).fill(-100)
 for(let [x,y,z,c] of vox.values()){
  let i=x+32*y;if(z>zbuf[i]){pic[i]=c;zbuf[i]=z}
 }
 for(let i=0;i<1024;i++)if(zbuf[i]<-90&&[1,-1,32,-32].some(d=>zbuf[i+d]>-90))pic[i]=0
 // Greedy solid packing on the integer lattice. Boxes meet but never intersect.
 let cubes=[],todo=new Set(vox.keys())
 for(let [k,[x,y,z,c]] of [...vox].sort(([a],[b])=>a-b)){
  if(!todo.delete(k))continue
  let f=[x,y,z],t=[x,y,z]
  for(let axis of [2,0,1])while(true){
   let a=f.slice(),b=t.slice();b[axis]++;a[axis]=b[axis];let keys=[]
   for(let i=a[0];i<=b[0];i++)for(let j=a[1];j<=b[1];j++)for(let h=a[2];h<=b[2];h++)keys.push(key(i,j,h))
   if(!keys.every(i=>todo.has(i)&&vox.get(i)[3]===c))break
   keys.forEach(i=>todo.delete(i));t=b
  }
  cubes.push([(x+t[0]-31)/4,(31-y-t[1])/4,(z+t[2])/4,(t[0]-x+1)/2,(t[1]-y+1)/2,(t[2]-z+1)/2,c])
 }
 items[id]={pal,cubes,pic,joins:count}
}
const tide='162c48 27517a 3789a7 6bd6dc b6f4f1 a97a60 ebd9ad'
function hull(){
 start('breakwater',tide)
 // Rolled rim, six side scutes, central keeled plate. Concave inside.
 for(let y=2;y<=29;y++)for(let x=3;x<=28;x++){
  let a=A(x-15.5),v=y-14,d=Math.max((a-.04)/12,(a+.86*A(v)-1)/16.15,(a*.58+A(v))/15.9)
  if(d>1.04||a>12.5-Math.max(0,y-20)*.59)continue
  let z=R(6-8*d*d),top=x+y<26
  col(x,y,z-3,z-1,d>.79?13:2)
  let c
  if(d>.96)c=top?14:13
  else if(d>.86)c=top?7:14
  else if(d>.78)c=8
  else if(d>.73)c=top?11:9
  else {
   const b=A(v),u=R(a-.5),X=x<16?-1:1
   const border=R(b<=2?4:Math.max(.5,4-.94*(b-2)))
   const seam=(u===border&&b<=6)||(u>border&&A(b-3)===0)||(u===0&&b>=6)
   if(seam)c=1
   else{
    let light=X<0
    if(u<border){
     c=(x+y<26?4:y>16||x>18?2:3)
     if(v===-4||x===13&&v<=1)c=5
     if(v===2||x===18&&b<2)c=2
    }else{
     c=b<3?(light?4:3):v<0?(light?5:4):(light?3:2)
     if(v===-2||v===4)c=4
     if(v===2||v===-4)c=2
    }
    z++
   }
  }
  col(x,y,z-2,z,c)
 }
 // Separate raised lip and laced grip on the hollow back.
 box(13,6,18,8,-6,3,2);box(13,20,18,22,-6,3,2)
 box(14,7,17,21,-8,-6,3)
 for(let y=8;y<22;y+=3)box(14,y,17,y,-9,-5,5)
 for(let [x,y] of [[6,13],[25,13],[15,5],[15,24]])gem(x,y,2,1,1,1,[3,4,5,6])
 line(5,1,7,8,14,12,15,11,16,11);dot(14,12,9,6)
 dot(14,13,8,4)
 finish()
}
function claw(){
 start('spur','182441 283963 485e90 9188b7 b8deec e02f67 ff8095')
 // Swept white keratin arc over a short indigo sleeve.
 for(let y=3;y<=20;y++){
  let t=(y-3)/17,x0=R(27-18*Q(1-(1-t)**2)),x1=R(27-11*Q(1-(1-t)**2)+2*t)
  for(let x=x0;x<=x1;x++){
   let q=(x-x0)/Math.max(1,x1-x0),w=1+R(2*S(q*PI))
   col(x,y,-w,w,q<.14?7:q<.35?12:q<.6?11:q<.83?10:8)
  }
 }
 line(11,1,0,1,26,3,28,3);line(8,5,-3,3,14,18,6,26);line(10,2,4,4,12,18,5,25)
 line(4,3,-3,3,4,25,7,28);line(6,1,4,4,4,24,7,27)
 for(let i=0;i<3;i++)line(1,1,4,5,6+2*i,22-2*i,9+2*i,25-2*i)
 line(9,4,-4,4,9,15,17,23);line(12,1,5,5,8,14,16,22)
 gem(13,19,5,3,3,2,[2,3,5,6]);gem(13,19,7,2,2,2,[1,13,13,14])
 reverse((x,y,z,c)=>{
  if(c===9){
   let d=(x-13)**2+(y-19)**2
   if(d<=5)return [2,d>=4?4:d===0?2:5]
   if(x-y===-5)return [11]
  }
  if(c===8&&y>=20&&x<12)return [(x-y+29)%4===0?2:x+y<32?10:9]
 })
 finish()
}
function boots(){
 start('float','162940 255478 398da1 6de0db ad3525 fa7021 ffa938')
 for(let s of [-1,1]){
  let X=x=>R(15.5+s*(x+.5))
  for(let y=6;y<=26;y++){
   let toe=Math.max(0,y-17),w=y<19?4:5,mid=6+Math.min(2,R(toe/3))
   let front=y>=21?10:y>=18?6:3
   for(let i=-w;i<=w;i++){
    let x=X(mid+i),k=A(i),d=R((front+5)*.5*Q(1-(i/(w+.25))**2)),z=R((front-5)*.5)
    let c=y>=25?8:y===24?4:y>=21?(k===w?8:i>0?9:10):i<-2?10:i<2?9:8
    for(let a=z-d;a<=z+d;a++)if(y>12||A(a-z)>=d-1||k>=3)dot(x,y,a,c)
   }
  }
  for(let j=0;j<5;j++)for(let i=-5;i<=5;i++){
   let k=A(i),z=R(Q(33-i*i)),x=X(6+i),y=5+j+(k<4?1:0)
   for(let d of [-1,1])col(x,y,d*z-1,d*z+1,j===0?6:j===1?14:j<4?13:12)
   if(k===5)col(x,y,-3,3,j===0?6:12)
  }
  for(let j=0;j<2;j++)line(5,1,4,5,X(3),13+3*j,X(9),14+3*j)
  box(X(5)-1,13,X(5)+1,15,5,6,3);dot(X(5),14,7,6)
  line(11,1,9,10,X(6),22,X(9),21)
 }
 finish(2)
}
function lamp(){
 start('vigil','242038 433969 7369a4 b390e5 6534c9 b159ff fbbcff')
 // Curved iron hook and a suspended, open hexagonal lantern.
 line(8,3,-1,1,7,28,7,9,10,5,14,3,19,3,22,5,22,8)
 line(10,1,2,2,6,26,6,9,9,5,13,3,18,3)
 line(10,1,0,1,14,13,19,9,25,13);for(let j of [13,19,25,28])box(5,j,9,j,-2,2,j===28?4:5)
 line(1,2,-1,1,21,6,21,10)
 for(let j=0;j<4;j++){
  let r=1+j*2
  box(20-r,9+j,20+r,9+j,-j-1,j+1,j===3?10:8)
  box(20-r,25-j,20+r,25-j,-j-1,j+1,j===3?5:9)
 }
 for(let x of [14,26])box(x,12,x,22,-2,2,9)
 for(let x of [16,24])for(let side of [-4,4])box(x,12,x,22,side,side,10)
 gem(20,19,0,3,3,3,[9,12,13,14])
 line(13,2,-1,1,20,19,19,17,21,14)
 line(7,1,2,3,20,20,20,18);dot(19,18,4,14);dot(21,14,1,14)
 gem(20,26,0,1,2,1,[3,4,5,6]);finish()
}
function compass(){
 start('needle','1c2738 394361 697e93 a5bdc1 f54b4f 235aa1 64ccfa')
 for(let i=-12;i<=12;i++)for(let j=-12;j<=12;j++){
  let r=Math.hypot(i,j);if(r>12.38)continue
  col(15+i,17+j,-4,-2,2)
  col(15+i,17+j,-1,r<8?0:r<10?1:2,r<8?8:r<9?9:r<10?2:r<11?4:(i+j<0?6:3))
 }
 box(13,2,17,3,-1,1,5);for(let x of [13,17])box(x,3,x,6,-1,1,4)
 for(let j=0;j<16;j++){
  let a=PI*j/8
  col(15+8*C(a),17+8*S(a),0,2,j%4?10:6)
 }
 // A continuous diamond needle on a raised axle, with a facet on each side.
 for(let x=-6;x<=6;x++)for(let y=-6;y<=6;y++){
  let length=x-y,width=x+y
  if(A(width)>3-A(length)/4)continue
  let hue=length>=0?(width<=-1?6:width===0?12:3):(width<=-1?11:width===0?14:13)
  col(15+x,17+y,1,A(width)<2?3:2,hue)
 }
 gem(15,17,4,2,2,1,[1,3,5,6])
 // Aperture for the copper pivot, four screws and a recessed winding plate.
 reverse((x,y,z,c)=>{
  let u=x-15,v=y-17,r=Math.hypot(u,v)
  if(r>12.38)return
  if(r>11.1)return [3,u+v<0?4:3]
  if(r>10)return [4,5]
  if(A(u)*A(v)===0&&A(r-9)<.9)return [2,6]
  if(r>8)return [3]
  if(r<2.6)return [3,4,v===0?1:5]
  return [r>7?9:Math.min(A(u),A(v))<1&&r>4?10:8]
 })
 finish()
}
function rose(){
 start('briar','143c3a 237451 58ac55 bfe565 b71f52 ff5f7c 479ce8')
 line(2,3,-1,1,8,28,12,20,15,16,14,11,9,8)
 line(9,3,-1,1,15,16,20,13,22,9)
 line(4,1,2,2,7,27,11,20,14,16)
 for(let [x,y] of [[8,27],[11,21],[14,16]])line(5,1,-2,2,x-2,y-1,x+2,y+1)
 for(let [x,y,t] of [[14,18,-1],[14,17,1],[21,14,1],[13,14,-1]]){
  line(8,3,-1,1,x,y,x+t*5,y-2,x+t*7,y-4)
  line(10,2,2,2,x+t*2,y,x+t*7,y-4);line(11,1,2,3,x+t*3,y-2,x+t*7,y-4)
 }
 for(let [x,y,k] of [[9,8,12],[22,8,14]]){
  let p=k===12?[2,12,13,13]:[8,9,14,11]
  for(let j=0;j<5;j++)gem(x+R(3*C(j*PI*.4)),y+R(3*S(j*PI*.4)),0,3,3,2,p)
  gem(x,y,2,4,4,2,p)
  line(p[0],1,4,5,x-3,y,x-1,y+2,x+2,y+1,x+2,y-2,x,y-2,x-1,y)
  dot(x,y,5,6)
 }
 finish()
}
function silk(pull){
 start(pull?'loom_pull'+(pull-1):'loom','231737 47316b 72509c ae91eb f5971b ffd52f 6598ea')
 let X=9+pull
 for(let s of [-1,1]){
  let Y=y=>R(15.5+s*y)
  line(8,3,-2,2,19,Y(0),22,Y(5),20,Y(9),15,Y(12),X,Y(12))
  line(10,2,3,3,21,Y(2),23,Y(6),20,Y(10),16,Y(12))
  line(11,1,3,4,24,Y(5),21,Y(10),16,Y(13))
  line(13,2,3,4,19,Y(3),19,Y(7),16,Y(10),X,Y(12))
  line(9,2,2,3,X,Y(11),X-2,Y(13))
  line(13,1,0,0,X,Y(13),X-2-2*pull,Y(0))
  box(18,Y(5)-1,22,Y(5)+1,-2,4,9)
  gem(20,Y(5),5,2,2,1,[8,10,14,11])
 }
 box(17,12,20,19,-2,2,4)
 for(let j=0;j<3;j++)line(2,1,3,3,17,13+j*2,20,12+j*2)
 reverse((x,y,z,c)=>{
  if(z!==-2)return
  if(c===4)return [(y+x)%3===1?2:3]
  if(c===9)return [A(y-15.5)<5?10:11]
  if(c===8)return [A(y-15.5)>10?10:9]
 })
 if(pull){
  let t=X-2-2*pull
  line(5,1,0,0,t,16,27,16);line(11,2,-1,1,26,15,29,16,26,17)
  line(14,2,0,1,t+2,16,t,14)
 }
 finish()
}
function jewel(){
 start('beacon','231d34 694049 942739 db2731 ff6043 ffcd21 fff38a')
 // Elliptical aperture remains open through the band.
 for(let y=-9;y<=9;y++)for(let x=-11;x<=11;x++){
  let r=(x/11)**2+(y/9)**2
  if(r>1.04||r<.39)continue
  let z=R(y*.35)
  col(16+x,19+y,z-3,z+2,r<.53?2:r>.87?3:(x+y<3?13:4))
  if(A(x)>7&&y<2&&y>-3)dot(x+16,19+y,z+2,8)
 }
 for(let s of [-1,1])line(5,3,0,4,16+s*5,16,16+s*8,11,16+s*6,7)
 gem(16,10,3,8,7,3,[2,4,13,14])
 gem(16,10,6,6,6,4,[9,10,11,12])
 for(let x of [11,21])for(let y of [6,14])gem(x,y,7,1,1,2,[2,4,5,6])
 line(7,1,9,11,13,9,14,8,16,8)
 line(12,1,9,10,16,14,18,13,19,12)
 finish()
}
function dune(){
 start('dune','533025 8f5428 c27e33 e2a53c f4c65a fde68d fff7db')
 // Side and shoulder straps bridge the open neck and rounded barrel.
 for(let y=6;y<=26;y++)for(let x=-10;x<=10;x++){
  let k=A(x)
  if(k>9-((y>17&&y<23)?1:0)||y<10-k*.44)continue
  let z=R(6*Q(1-(k/10)**2))
  let row=Math.floor((y-.29*(9-k))/4),l=(x+18+3*(row%2))%6,h=R(y-.29*(9-k))%4
  for(let s of [-1,1]){
   let v=(h===0||l===0)?8:h===1?(x<1?13:12):(h===2?11:10)
   col(x+16,y,z*s-1,z*s+1,v)
   if(v!==8)dot(x+16,y,(z+2)*s,v)
  }
  if(k>=8&&y>=14)col(x+16,y,-z,z,2)
 }
 for(let s of [-1,1]){
  for(let j=0;j<7;j++){
   let x=16+s*(5+j),y=4+R(j*j/13)
   box(x,y,x,y+4,-5,5,8)
   box(x,y,x,y+2,-6,6,j<2?4:12)
   box(x,y+3,x,y+3,-6,6,10)
   if(j>2)box(x,y+4,x,y+6,-6,6,j<5?11:9)
   dot(x,y,7,13)
  }
  line(8,2,6,8,16+s*6,6,16+s*4,10,16,13)
  line(5,1,8,9,16+s*5,6,16+s*3,10,16,12)
 }
 box(8,21,24,23,6,8,2);box(13,20,19,24,8,9,5);box(14,21,18,23,9,10,8)
 line(6,1,10,11,16,22,19,22)
 finish()
}
function axe(){
 start('molt','152d32 326657 7eab50 cbda75 9d9ca1 d5d7ca f6ebcc')
 line(1,4,-2,2,5,27,21,5)
 line(3,2,3,3,4,26,19,6);line(5,1,4,4,4,25,16,9)
 for(let j=0;j<4;j++)line(2,1,3,5,3+j*2,25-j*2,6+j*2,28-j*2)
 // Crescent tusk has one convex ivory bevel and a recessed root.
 for(let y=4;y<=21;y++){
  let t=(y-4)/17,hi=R(21+7*S(t*PI)+2*t),lo=R(19-3*S(PI*t)+3*t*t)
  for(let x=lo;x<=hi;x++){
   let d=hi-x,w=1+Math.min(d,3)
   col(x,y,-w,w,d===0?7:d<=2?14:d<=4?13:d<=6?12:(x+y<27?10:9))
  }
 }
 line(8,4,-4,4,14,6,22,13);line(10,2,4,5,13,5,21,12)
 line(11,1,5,6,13,4,20,10)
 gem(17,8,5,2,2,1,[1,3,5,6])
 reverse((x,y,z,c)=>{
  if(c===1&&y>=11)return [(x-y+31)%5===1?2:x+y>33?3:4]
  if(c===8&&z===-4){
   let d=(x-17)**2+(y-8)**2
   return d<5?[2,d===0?6:4]:[x-y===9?11:x-y<10?9:10]
  }
 })
 finish()
}
function fox(){
 start('ember','512136 922c28 c94027 f26524 ff9d38 ffd778 fff5b1')
 line(3,2,-2,-1,5,3,6,7,14,15,18,15,26,7,27,3)
 for(let s of [-1,1])for(let j=0;j<4;j++)gem(16+s*(4+2*j),12-2*j,0,1,1,1,[2,4,5,6])
 let spiral=[15,13,12,12,8,15,6,20,8,25,15,28,22,26,25,20,22,16,17,16,14,20,16,23,19,22,20,20]
 line(8,5,-2,2,...spiral);line(10,3,2,3,...spiral)
 line(12,2,3,4,9,16,8,21,11,24,16,26,22,23,23,20,20,17,16,18)
 line(13,1,4,5,9,18,9,21,12,24,17,25)
 gem(16,13,3,3,3,2,[2,4,5,6]);gem(16,13,5,1,2,1,[8,10,11,13])
 // Two dark red braids tuck behind a crimp at the cord joint.
 reverse((x,y,z,c)=>{
  if(c!==8)return
  if(y<16&&A(x-16)<3)return [2,y===14?5:4]
  let dx=x-16,dy=y-20,r=Math.hypot(dx,dy)
  let phase=Math.cos(r*1.25+Math.atan2(dy,dx))
  return phase>.3?[9,r<5?11:10]:[phase<-.5?8:9]
 })
 finish()
}
function mantle(){
 start('thermal','0b283b 164762 1c6f81 2c9b9c 68cec0 ea6329 ff993a')
 for(let s of [-1,1]){
  let X=i=>R(15.5+s*(i+.5))
  for(let i=0;i<=13;i++){
   let x=X(i),top=4+R(.65*i),end=28-R(3*A(S(i*PI/6)))-R(i*.45)
   for(let y=top;y<=end;y++){
    let k=(i+R((y-10)/5))%6,z=R(2*C(i*PI/6)-.4*(y-12))
    if(i>6&&y<top+1)continue
    if(i/2>(y-top)+1)continue
    let c=(i===0||i===13||y===end)?3:y===end-1?13:k===2?8:k<2?9:k===3?11:10
    col(x,y,z-1,z+1,c)
    if(k===2)dot(x,y,z+2,2);if(k===4&&y>12)dot(x,y,z+2,12)
    if(y===end-2)dot(x,y,z+2,14)
   }
  }
  for(let j=0;j<=9;j++){
   let y=4+R(j*j/13),x=X(j+2)
   box(x,y,x,y+3,-4,4,3);box(x,y,x,y+1,-5,5,j<6?14:13)
   line(4,2,1,4,x,y+2,X(1),12)
  }
  line(13,2,4,5,X(2),4,X(6),7,X(2),11,X(1),12)
  line(6,1,5,6,X(2),4,X(5),7,X(2),10)
  line(13,1,2,4,X(7),11,X(11),15,X(13),21)
 }
 gem(16,12,5,3,2,2,[2,3,5,6]);gem(16,12,7,1,1,1,[8,9,11,12]);finish()
}
hull();claw();boots();lamp();compass();rose()
for(let i=0;i<4;i++)silk(i)
jewel();dune();axe();fox();mantle()
process.stdout.write(JSON.stringify(items))
