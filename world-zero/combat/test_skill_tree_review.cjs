const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2],'utf8'),script=html.match(/<script>([\s\S]+)<\/script>/)[1];
function make(){return {children:[],value:'',textContent:'',attrs:{},className:'',disabled:false,append(...xs){this.children.push(...xs)},replaceChildren(){this.children=[]},setAttribute(k,v){this.attrs[k]=v}}}
const els=new Map(['role','level','lv','reset','points','tree'].map(k=>[k,make()]));
const document={getElementById:k=>els.get(k),createElement:make};const ctx=vm.createContext({document});
vm.runInContext(script,ctx);
const run=s=>vm.runInContext(s,ctx);
assert.equal(run('DATA.length'),5);
for(const role of ['Warrior','Rogue','Hunter','Mage','Priest']){
 els.get('role').value=role;els.get('role').onchange();
 assert.equal(els.get('tree').children.length,9);
 assert.equal(els.get('tree').children[1].children[1].disabled,true);
 for(const row of els.get('tree').children){if(!row.children[1].disabled)row.children[1].onclick()}
 // Every click redraws, so select from latest DOM for each tier in order.
 for(let i=0;i<9;i++){const row=els.get('tree').children[i];if(row.children[1].attrs['aria-pressed']!=='true')row.children[1].onclick()}
 assert.equal(run('Object.keys(selected).length'),9);assert.equal(els.get('points').textContent,'0 / 9 points available');
 els.get('level').value='3';els.get('level').oninput();assert.equal(run('Object.keys(selected).length'),2);
 assert.match(els.get('points').textContent,/0 \/ 2/);els.get('reset').onclick();assert.equal(run('Object.keys(selected).length'),0);
 els.get('level').value='10';els.get('level').oninput();
}
assert.equal(els.get('role').children.some(x=>x.value==='Guardian'),false);
console.log('5 roles, 90 branch options, real dependency/level/reset/point UI states PASS (simulated DOM only)');
