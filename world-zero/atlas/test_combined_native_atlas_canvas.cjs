const fs=require('fs'),vm=require('vm'),assert=require('assert');const {createCanvas,Image}=require('@napi-rs/canvas');
const source=fs.readFileSync(process.argv[2],'utf8').match(/<script>([\s\S]+)<\/script>/)[1];
const canvas=createCanvas(1000,740);const handlers={};const nodes=new Map();
function element(){return {children:[],style:{},textContent:'',events:{},append(x){this.children.push(x)},classList:{toggle(k,v){this[k]=v}},addEventListener(k,f){this.events[k]=f}}}
const doc={createElement(){return element()},querySelector(k){if(k==='#map')return canvas;if(!nodes.has(k))nodes.set(k,element());return nodes.get(k)}};
canvas.getBoundingClientRect=()=>({width:1000,height:740,left:0,top:0});canvas.addEventListener=(k,f)=>handlers[k]=f;canvas.setPointerCapture=()=>{};
const ctx=vm.createContext({document:doc,window:{devicePixelRatio:1,addEventListener(){}},Image,console,Math});
vm.runInContext(source,ctx);
function run(s){return vm.runInContext(s,ctx)}
const hash=s=>require('crypto').createHash('sha256').update(s).digest('hex');
(async()=>{
 for(let i=0;i<100&&!run("imgs.base.complete&&imgs.combined.complete&&imgs.combined.naturalWidth>0");i++)await new Promise(r=>setTimeout(r,25));
 assert(run("imgs.base.naturalWidth>0&&imgs.combined.naturalWidth>0"));run('draw()');
 const newImage=hash(canvas.toBuffer('image/png'));nodes.get('#base').onclick();
 assert.notEqual(hash(canvas.toBuffer('image/png')),newImage);
 nodes.get('#new').onclick();const buttons=nodes.get('#pois').children.filter(n=>typeof n.onclick==='function');
 assert.equal(buttons.length,21);buttons.find(n=>n.textContent.startsWith('Fulgar Runworks')).onclick();
 assert.equal(run('zoom'),1.5);assert.equal(run('filter'),'zapdos');
 handlers.wheel({preventDefault(){},clientX:500,clientY:360,deltaY:-120});assert(run('zoom')>1.5);
 if(process.argv[3])fs.writeFileSync(require('path').join(process.argv[3],'native-atlas-canvas-fulgar.png'),canvas.toBuffer('image/png'));
 nodes.get('#reset').onclick();assert.equal(run('filter'),null);
 if(process.argv[3])fs.writeFileSync(require('path').join(process.argv[3],'native-atlas-canvas-overview.png'),canvas.toBuffer('image/png'));
 assert(nodes.get('#scale').textContent.includes('bloques'));
 console.log('PASS: actual PNG decode and canvas drawing, simulated DOM 21 waypoint buttons, comparison, zoom and reset. Not a real browser test.');
})().catch(e=>{console.error(e);process.exit(1)});
