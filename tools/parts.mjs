// 32 native cells. Pixel silhouettes, hard-edged shadows, no gradients or subpixel filtering.
export function part({pattern,colors}){
 const ink='20192d',rgb=x=>[0,2,4].map(j=>parseInt(x.slice(j,j+2),16))
 const [a,b,c]=colors.split(' ').map(rgb)
 const tint=(x,y,k)=>x.map((n,j)=>Math.round(n*(1-k)+y[j]*k))
 const dark=rgb(ink),milk=rgb('fff5de')
 const pal=[dark,a,b,c,...[a,b,c].map(x=>tint(x,dark,.42)),...[a,b,c].map(x=>tint(x,milk,.51)),milk,tint(a,dark,.69)]
 const out=Buffer.alloc(4096),g=new Int8Array(1024).fill(-1)
 let flip=false
 function stamp(x,y,i){if(flip)x=31-x;if(x>0&&x<31&&y>0&&y<31)g[x+y*32]=i}
 function line(k,t,...pts){
  for(let j=2;j<pts.length;j+=2){
   let x=pts[j-2],y=pts[j-1],u=pts[j]-x,v=pts[j+1]-y,N=Math.max(1,Math.abs(u),Math.abs(v))
   for(let q=0;q<=N;q++)for(let r=0;r<t;r++)for(let s=0;s<t;s++)stamp(Math.round(x+u*q/N+r-(t-1)/2),Math.round(y+v*q/N+s-(t-1)/2),k)
  }
 }
 function poly(k,...pts){
  for(let y=1;y<31;y++)for(let x=1;x<31;x++){
   let on=false
   for(let i=0,j=pts.length-2;i<pts.length;j=i,i+=2)
    if((pts[i+1]>y)!=(pts[j+1]>y)&&x<(pts[j]-pts[i])*(y-pts[i+1])/(pts[j+1]-pts[i+1])+pts[i])on=!on
   if(on)stamp(x,y,k)
  }
 }
 function disc(k,x,y,w,h){for(let i=-w;i<=w;i++)for(let j=-h;j<=h;j++)if((i/w)**2+(j/h)**2<=1.04)stamp(x+i,y+j,k)}
 function both(f){f();flip=true;f();flip=false}
 function shine(x,y){line(10,1,x-1,y,x+1,y);line(10,1,x,y-1,x,y+1)}
 function feather(){
  poly(1,3,26,8,14,18,6,29,3,26,13,21,19,24,18,17,24,8,25)
  poly(2,5,26,15,18,26,9,22,18,17,20,18,21,11,25)
  line(3,2,4,27,14,18,23,10);line(7,1,10,15,17,9,23,7)
 }
 switch(pattern){
 case 'bill':
  poly(2,3,19,8,15,12,10,17,7,25,7,29,12,28,18,25,21,18,25,8,25,3,23)
  poly(1,3,18,11,13,14,9,21,7,27,9,28,14,24,17,19,18,12,22,6,22,3,21)
  line(5,1,4,22,11,22,20,18,25,17,28,14);line(7,2,6,18,13,14,16,10,21,9)
  line(3,1,17,13,19,12);line(3,1,23,13,24,12);line(7,1,11,24,15,23);break
 case 'gem':
  disc(2,16,17,12,11);disc(5,16,16,10,10);disc(0,16,16,9,9)
  disc(4,16,16,8,8);disc(1,15,14,7,6);disc(7,13,12,4,3);shine(12,11)
  line(3,1,6,16,7,12,10,9);line(7,1,19,21,21,19);break
 case 'curl':
  for(let [k,t] of [[11,7],[1,5]])line(k,t,6,23,14,25,22,21,25,14,21,8,15,6,9,9,8,15,12,18,16,16,16,14)
  line(7,2,8,12,12,8,17,7,21,9);line(7,1,13,23,18,21,21,18);break
 case 'tuft':
  poly(1,2,24,8,17,4,18,15,8,13,13,25,3,22,13,29,9,25,21,16,27,6,26)
  poly(2,4,25,14,21,22,13,20,20,27,16,21,25,14,27);line(7,2,9,17,14,13);line(3,1,12,19,20,11);break
 case 'ear':
  poly(1,5,21,7,13,26,3,24,20,17,28,9,27)
  poly(2,10,22,13,15,23,8,19,20,15,24);line(3,2,7,18,10,14,21,8);break
 case 'whisker':case 'pair':
  function whisker(){line(2,3,15,11,12,10,9,12,6,21,3,23);line(1,2,15,10,11,10,9,12,6,20,2,22);line(3,1,9,12,11,10,14,10)}
  if(pattern==='pair')both(whisker)
  else {line(2,3,3,23,10,24,16,18,19,10,24,7,27,9);line(1,2,2,22,9,23,15,17,18,9,24,6,28,8);line(3,1,14,16,18,9,23,6)}break
 case 'wing':feather();line(0,1,16,17,12,19,7,19);line(0,1,19,14,20,9);line(3,2,8,24,17,17);break
 case 'ridge':
  for(let j=0;j<3;j++){let x=4+6*j;poly(2,x,21-j,x+1,13-j,x+10,6-j,x+9,18-j,x+4,25-j)
   line(1,3,x+1,19-j,x+3,13-j,x+8,8-j);line(7,1,x+1,17-j,x+3,12-j,x+8,8-j)}
  line(3,2,6,25,18,23,25,18);break
 case 'stripe':
  poly(1,3,16,7,8,19,4,27,8,29,18,22,26,12,28,5,23)
  poly(3,5,22,17,23,28,14,28,19,20,26,11,27)
  for(let j=0;j<3;j++)line(2,2,7+3*j,14+3*j,11+3*j,10+3*j,19+3*j,7+3*j)
  line(7,1,6,14,9,9,15,7);break
 case 'tooth':case 'horn':
  poly(1,4,27,11,20,13,10,16,5,23,4,28,10,25,16,16,24)
  poly(4,5,27,17,20,22,11,27,10,22,20,14,25)
  line(2,3,14,9,19,11,24,15);line(3,2,15,7,21,8,26,12);line(7,1,8,23,13,17,15,11)
  if(pattern==='horn'){line(2,1,12,17,17,19);line(2,1,10,21,13,22)} break
 case 'nose':
  disc(2,16,18,12,8);disc(1,16,15,12,8);disc(3,12,12,5,3);line(7,1,20,21,24,19);shine(10,11);break
 case 'spiral':
  disc(3,16,16,13,13);disc(1,15,15,11,11);line(2,2,15,16,17,16,18,14,16,12,12,12,10,15,11,19,15,21,20,20,23,16,22,11,18,8,12,8,7,12,6,17,9,22,14,25,19,25);break
 case 'collar':
  for(let [k,w,h] of [[2,13,10],[1,13,8],[-1,7,4]])disc(k,16,k===2?18:15,w,h)
  line(3,2,5,14,8,10,15,8);line(8,1,17,24,24,22);break
 case 'fin':
  feather();line(1,2,6,22,12,17,19,14);line(7,1,7,22,19,14);break
 case 'double':
  both(()=>{poly(flip?2:1,15,23,6,20,2,6,12,11,16,17,17,25);line(3,1,5,10,10,14,14,22)})
  line(1,3,15,21,15,26);break
 case 'star':
  line(2,4,4,27,18,15);poly(1,18,2,21,10,30,11,23,17,25,26,17,21,8,25,11,16,4,11,14,10)
  poly(3,17,15,28,11,23,17,24,24,17,20);line(7,1,8,12,15,11,18,6);shine(16,13);break
 case 'stem':
  line(2,5,7,25,20,12);line(3,2,6,24,19,11);disc(2,21,11,8,7);disc(1,20,10,7,6);shine(17,8);break
 case 'jaw':
  poly(1,4,8,12,13,24,4,28,12,26,23,18,28,7,24,17,19,12,16,6,21)
  line(2,2,7,11,13,14,19,9);line(3,2,11,24,20,22,25,15);break
 case 'xplate':
  disc(2,16,16,11,11);both(()=>{line(0,6,6,6,25,25);line(1,4,6,6,25,25);line(3,1,7,5,26,24)});shine(15,15);break
 default:throw Error(pattern)
 }
 for(let j=32;j<992;j++){
  let k=g[j],up=g[j-32],left=g[j-1],low=g[j+32],right=g[j+1]
  if(k<0){if(Math.max(up,left,low,right)<0)continue;k=0}
  else if(k>0&&k<4){if(Math.min(low,right)<0)k+=3;else if(Math.min(up,left)<0)k+=6}
  out.set([...pal[k],255],4*j)
 }
 return out
}
