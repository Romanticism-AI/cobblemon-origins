"""Build the browser-playable Quebrada Ciega encounter over the clean terrain."""
import argparse
import json
from pathlib import Path

from world import build, reachable, voxel

ROOT = Path(__file__).resolve().parent

def load_contract():
    return json.loads((ROOT/'encounter'/'quebrada.json').read_text(encoding='utf-8'))

def validate(data, contract):
    if data.get('schema') != 'origins-world-zero/1' or data.get('title') != 'Quebrada Ciega':
        raise ValueError('Requires the clean-room Quebrada Ciega authored geometry')
    if not 4000 <= contract['pressure_ms'] <= 12000:
        raise ValueError('Invalid pressure duration')
    points = contract['points']
    dry = reachable(data, False)
    restored = reachable(data, True)
    layers = {(x,y,z):block for x,y,z,block in data['blocks']}
    for name, p in points.items():
        key=(p['x'],p['z'],p['y'])
        route=restored if name.startswith('deck_') else dry
        # The original above-surface route scanner does not descend 8 blocks in
        # this cliff column. Check the carved alcove's exact voxels and dry entry.
        carved=(name=='shelter' and (p['x'],p['z']-1,p['y']) in dry
                and voxel(data,layers,p['x'],p['y'],p['z']) not in ('air','water','void')
                and all(voxel(data,layers,p['x'],p['y']+n,p['z'])=='air' for n in (1,2)))
        if key not in route and not carved:
            raise ValueError(f'Unreachable encounter point {name}: {p}')
        if name.startswith('deck_') and (p['x'],p['z'],p['y']) in dry:
            raise ValueError(f'Bypass: {name} reachable at deck height before lowering')
    shelter = points['shelter']
    if voxel(data,layers,shelter['x'],shelter['y']+1,shelter['z']+1) == 'air':
        raise ValueError('Shelter must have a back wall against the lane')
    for name in ('guide','survey','lever'):
        p = points[name]; site = data['sites'][name]
        if (site['x'],site['z']) != (p['x'],p['z']):
            raise ValueError(f'{name} no longer matches the authoring landmark')

def splice(source, start, end, new):
    if source.count(start)!=1 or source.count(end)!=1:
        raise ValueError(f'Template changed around {start}')
    i=source.index(start); j=source.index(end,i)
    return source[:i]+new+source[j:]

RESET = '''function currentPos(){return {x,z,h};}
function sayQC(line){notes.textContent=line;}
function syncQC(){
 stage=QC.state.phase>=6?4:QC.state.deck?3:QC.state.phase>=2?2:QC.state.phase;
 objective.textContent=QC.objective(performance.now());
}
function reset(wipe=false){
 if(wipe)QC.clear(); QC.load();
 data.fill(0);populate();
 if(QC.state.deck)for(const o of W.return_deck)set(...o);
 [x,z]=W.spawn.map(p=>p+.5);h=W.spawn_y-1;eye=h+2.62;
 yaw=0;pitch=-.03;reeds=false;
 notes.textContent=QC.state.phase?"Parte recuperado. Retomas desde el refugio; las maniobras a medio pulso no se guardan.":"Revisa el aforo, supera el pulso dentro de la galería y vuelve por el cruce real.";
 if(!QC.enabled())notes.textContent+=" Este navegador bloquea el guardado de esta sesión.";
 syncQC();paint();
}
'''
INTERACT = '''function nearQC(k){
 const p=QC.point(k);
 if(!p||Math.hypot(x-p.x-.5,z-p.z-.5)>1.75||Math.abs(h-p.y)>0)return false;
 const u=p.x+.5-x,v=p.z+.5-z,n=Math.max(1,Math.ceil(Math.hypot(u,v)*8));
 for(let i=1;i<n;i++)if(!seeThrough.has(at(Math.floor(x+u*i/n),h+1,Math.floor(z+v*i/n))))return false;
 return true;
}
function interact(){
 QC.update(performance.now(),currentPos(),sayQC);
 const current=QC.next();
 if(current&&nearQC(current)){
  const before=QC.state.deck;
  QC.action(current,performance.now(),sayQC);
  if(!before&&QC.state.deck)for(const o of W.return_deck)set(...o);
 }else if(nearQC("lever")&&QC.state.phase<4){
  QC.action("lever",performance.now(),sayQC);
 }else if(!reeds&&QC.state.phase>0&&near("reedbed")){
  reeds=true;sayQC("El carrizal retiene limo. La recogida de esta ribera es opcional; no abre la galería ni adelanta el contrapeso.");
 }else{
  sayQC("No hay una maniobra disponible al alcance. Busca suelo firme y una línea despejada.");
 }
 syncQC();
}
'''
PROMPT = ''' QC.update(t,currentPos(),sayQC);syncQC();
 const nextQC=QC.next(), atShelter=QC.point("shelter");
 const sheltered=Math.floor(x)===atShelter.x&&Math.floor(z)===atShelter.z&&h===atShelter.y;
 prompt.textContent=QC.state.phase===3?(sheltered?"Repisa seca · permanece aquí":"Cámara baja · busca la repisa lateral a la derecha"):
   nextQC&&nearQC(nextQC)?"E · "+QC.display(nextQC):!reeds&&QC.state.phase>0&&near("reedbed")?
   "E · Observar las junqueras":"Lee las marcas de humedad, los apoyos y las balizas.";
'''
def render(data,contract,template):
    validate(data,contract)
    source=(ROOT/'encounter'/'quebrada.js').read_text(encoding='utf-8').replace(
        '/* ENCOUNTER_DATA */',json.dumps(contract,ensure_ascii=False,separators=(',',':')))
    s=template.replace('const W=/* WORLD_DATA */;',
        'const W='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n'+source)
    s=splice(s,'const OBJECTIVES=[','function floor(',RESET)
    s=splice(s,'function interact(){','function ray(',INTERACT)
    s=splice(s,' prompt.textContent=',' if(!frame.rendered',PROMPT)
    s=s.replace('document.querySelector("#reset").onclick=reset;',
                'document.querySelector("#reset").onclick=()=>reset(true);')
    shade='const [k,d,f,a,b,c]=r,col=mat[k];'
    if s.count(shade)!=1:
        raise ValueError('View palette hook changed')
    s=s.replace(shade, '''const [k,d,f,a,b,c]=r;let col=mat[k];
  // Wash the existing dry channel during the warning. These cues are render-only,
  // use the authored floor coords and do not change geometry or collision.
  if(b===57&&a===97&&c===43)col=[173,151,106];
  if(b===57&&a===99&&c===45)col=[119,128,101];
  if(QC.state.phase===3&&b===57&&a>=97&&a<=102&&(c===42||c===43)){
   const depth=1-Math.min(1,Math.max(0,(QC.state.pulseEnd-frame.last)/QC.pressureMs));
   col=col.map((v,j)=>Math.round(v*(1-depth*.64)+[38,116,144][j]*depth*.64));
  }''')
    return s.replace('ORIGINS // Quebrada Ciega','ORIGINS // La galería del contrapeso',1)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'build'/'ORIGINS-Quebrada-Ciega-Encuentro.html')
    args=parser.parse_args()
    page=render(build(),load_contract(),(ROOT/'viewer.html').read_text(encoding='utf-8'))
    args.out.parent.mkdir(exist_ok=True,parents=True);args.out.write_text(page,encoding='utf-8')
    print(args.out.resolve())

if __name__=='__main__':main()

