
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const {createCanvas,loadImage}=require('@napi-rs/canvas');
const root=process.argv[2]||'build';
const html=fs.readFileSync(path.join(root,'ORIGINS-Signature-Gallery.html'),'utf8');
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const elements={}; const canvas=createCanvas(800,580);
function control(obj={}){
 const handlers={};
 return Object.defineProperties(obj,Object.getOwnPropertyDescriptors({handlers,dataset:{},addEventListener:(name,f)=>{handlers[name]=f},
  add(op){if(!this._options.length)this.value=op.value;this._options.push(op)},
  _options:[],fire(name,arg={}){handlers[name]?.(arg);if(name==='click')this.onclick?.(arg)},
  setPointerCapture(){},
  get options(){return this._options},
  get length(){return this._options.length},
  set innerHTML(v){if(!v)this._options=[]}}));
}
for(const sel of ['#item','#state','#icon','#details','#reset'])elements[sel]=control();
elements.canvas=control(canvas);
vm.runInNewContext(script,{document:{querySelector:(x)=>elements[x]},Option:class{constructor(label,value){this.label=label;this.value=value}}});
const digest=(buf)=>crypto.createHash('sha256').update(buf).digest('hex');

(async()=>{
 const plate=createCanvas(1050,565),ctx=plate.getContext('2d');
 ctx.fillStyle='#1b201e';ctx.fillRect(0,0,1050,565);
 ctx.fillStyle='#edd6a7';ctx.font='bold 25px sans-serif';ctx.fillText('ORIGINS · Signature Equipment',16,32);
 ctx.fillStyle='#aeb7a8';ctx.font='14px sans-serif';ctx.fillText('Proyección de los modelos editables · arte original de inventario',16,55);
 let col=0;const digests=new Set();
 for (const [id,name,n] of [
  ['stonefist_gauntlets','Stonefist Gauntlets',1],
  ['boulder_mace','Boulder Mace',1],
  ['windfeather_bow','Windfeather Bow',4]
 ]) {
   elements['#reset'].fire('click');
   elements['#item'].value=id;elements['#item'].fire('change');
   assert.equal(elements['#state']._options.length,n);
   for(const opt of elements['#state']._options){elements['#state'].value=opt.value;elements['#state'].fire('change');
     assert.equal(canvas.dataset.ready,'true');assert.ok(Number(canvas.dataset.faces)>=20);
     const buf=canvas.toBuffer('image/png'),sig=digest(buf);assert.ok(!digests.has(sig));digests.add(sig);
   }
   const front=canvas.toBuffer('image/png');
   canvas.fire('keydown',{key:'ArrowLeft',preventDefault(){}});
   assert.notEqual(digest(front),digest(canvas.toBuffer('image/png')));
   canvas.fire('pointerdown',{pointerId:1,clientX:100,clientY:100});
   canvas.fire('pointermove',{clientX:230,clientY:125});
   canvas.fire('pointerup');
   const side=canvas.toBuffer('image/png');
   assert.notEqual(digest(front),digest(side));
   elements['#reset'].fire('click');
   assert.equal(digest(front),digest(canvas.toBuffer('image/png')));
   const x=col*350;
   for(const [i,buf] of [front,side].entries()){
      const y=86+i*161;
      ctx.fillStyle='#303930';ctx.fillRect(x+9,y,332,150);
      ctx.drawImage(await loadImage(buf),x+74,y+3,202,146.45);
      ctx.fillStyle='#c3c7ac';ctx.font='12px sans-serif';ctx.fillText(i===0?'¾ frontal':'Lateral',x+18,y+24);
   }
   ctx.fillStyle='#dbc294';ctx.font='bold 19px sans-serif';ctx.fillText(name,x+14,425);
   ctx.fillStyle='#acb5a2';ctx.font='12px sans-serif';
   ctx.fillText(n===4?'Arco tensado · cuarta pose':'Cubos agrupados por componente',x+14,443);
   ctx.fillText('16 px',x+17,548);ctx.fillText('32 px',x+53,548);ctx.fillText('32 px ampliado',x+107,548);
   ctx.fillText('1 bloque (16 u)',x+241,394);
   ctx.strokeStyle='#a7b39a';ctx.beginPath();ctx.moveTo(x+214,377);ctx.lineTo(x+327,377);ctx.stroke();
   ctx.moveTo(x+214,373);ctx.lineTo(x+214,381);ctx.moveTo(x+327,373);ctx.lineTo(x+327,381);ctx.stroke();
   const icon=await loadImage(elements['#icon'].src);
   ctx.imageSmoothingEnabled=false;
   ctx.drawImage(icon,x+18,507,16,16);
   ctx.drawImage(icon,x+54,493,32,32);
   ctx.drawImage(icon,x+107,451,80,80);
   ctx.imageSmoothingEnabled=true;
   col+=1;
 }
 fs.writeFileSync(path.join(root,'ORIGINS-Signature-Preview.png'),plate.toBuffer('image/png'));
 console.log('PASS: shipped gallery JS painted all six unique frames on Canvas; selector, keyboard/drag orbit, reset, PNG sprites and dual-angle preview verified offline.');
})().catch(e=>{console.error(e);process.exitCode=1});
