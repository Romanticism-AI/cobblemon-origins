"""Natural unit-block visual shell review, no display placement or selector activation."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from io import BytesIO
from uuid import uuid5,NAMESPACE_URL
from PIL import Image
import json,base64,sys,math
HERE=Path(__file__).resolve().parent;ART=HERE.parent
from contracts import contracts,PINS,EXPECTED,require,digest,artifact_parity,geo
SOURCE_SHA='b6094d5f551c0e5626486ca0f2fba2d1d88cec21e4f68fac9e4a8d41acf7f559'
FACES=('north','east','south','west','up','down')
FACE_TILES={f:((i%4)*16,(i//4)*16) for i,f in enumerate(FACES)}
def atlas(study,state):
 im=Image.new('RGB',(64,64),'#302d36');pal=study['palette'];v=study['states'][state]
 for f,(x0,y0) in FACE_TILES.items():
    rows=v[f];require(len(rows)==16 and all(len(r)==16 and set(r)<=set(pal) for r in rows),'hand16 face')
    for y,r in enumerate(rows):
      for x,k in enumerate(r):im.putpixel((x+x0,y+y0),tuple(bytes.fromhex(pal[k])))
 relief={}
 for i,(m,rows) in enumerate(study['reliefTiles'].items()):
    require(len(rows)==8 and all(len(r)==8 and set(r)<=set(pal) for r in rows),'hand8 detail tile')
    x0,y0=32+i*8,16;relief[m]=(x0,y0)
    for y,r in enumerate(rows):
      for x,k in enumerate(r):im.putpixel((x+x0,y+y0),tuple(bytes.fromhex(pal[k])))
 b=BytesIO();im.save(b,'PNG');return b.getvalue(),relief
def model(study,state,out):
 key=study['key'];ns='origins_'+key+'_node_shell_'+state;uid=lambda n:str(uuid5(NAMESPACE_URL,ns+'/'+n))
 tex,relief=atlas(study,state);ref=ns+':item/atlas';els=[];editable=[]
 v=study['states'][state];parts=[{'name':'Original unit-block visual shell','face':'body','from':[0,0,0],'to':[16,16,16],'angle':0,'origin':[8,8,8]}]+v['relief']
 for p in parts:
    require(p['angle'] in geo.LEGAL and all(-16<=a<b<=32 for a,b in zip(p['from'],p['to'])),'legal Java cube bounds')
    if p['face']=='body':
       uv={f:[x+.125,y+.125,x+15.875,y+15.875] for f,(x,y) in FACE_TILES.items()}
    else:
       x,y=relief[p['face']];uv={f:[x+.125,y+.125,x+7.875,y+7.875] for f in FACES}
    e={'from':p['from'],'to':p['to'],'faces':{f:{'uv':[v/4 for v in q],'texture':'#atlas'} for f,q in uv.items()}}
    if p['angle']:e['rotation']={'axis':'z','angle':p['angle'],'origin':p['origin'],'rescale':False}
    els.append(e);editable.append({'name':p['name'],'uuid':uid(p['name']),'type':'cube','origin':p['origin'],'from':p['from'],'to':p['to'],'rotation':[0,0,p['angle']],'rescale':False,'box_uv':False,'faces':{f:{'uv':q,'texture':0} for f,q in uv.items()}})
 q=[(p['name'],'shell',p['face'],p['from'],p['to'],p['angle'],p['origin']) for p in parts]
 seen={0};todo=[0]
 while todo:
    i=todo.pop()
    for j,p in enumerate(q):
      if j not in seen and geo.intersects(q[i],p):seen.add(j);todo.append(j)
 require(len(seen)==len(q),'decorations connected to visual body')
 # Exact rotated XY projected envelope plus Z.
 xys=[xy for p in q for xy in geo.rect(p)];extent={'x':[min(x for x,y in xys),max(x for x,y in xys)],'y':[min(y for x,y in xys),max(y for x,y in xys)],'z':[min(p[3][2] for p in q),max(p[4][2] for p in q)]}
 require(all(-.01<=a<=0 and 16<=b<=17 for a,b in extent.values()),'tight local visual envelope')
 native={'ambientocclusion':False,'gui_light':'front','display':{},'textures':{'atlas':ref,'particle':ref},'elements':els}
 bb={'name':study['name']+' · '+state+' (shell review)','meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},'resolution':{'width':64,'height':64},'display':{},'elements':editable,
     'outliner':[{'name':'Original visual shell and connected relief','uuid':uid('group'),'origin':[8,8,8],'export':True,'visibility':True,'children':[e['uuid'] for e in editable]}],
     'textures':[{'id':'0','name':'atlas.png','uuid':uid('atlas'),'width':64,'height':64,'uv_width':64,'uv_height':64,'mode':'bitmap','saved':True,'source':'data:image/png;base64,'+base64.b64encode(tex).decode()}]}
 out.mkdir();(out/(key+'_'+state+'.bbmodel')).write_text(json.dumps(bb,indent=2)+'\n');base=out/'assets'/ns;mp=base/'models/item/shell.json';tp=base/'textures/item/atlas.png'
 mp.parent.mkdir(parents=True);tp.parent.mkdir(parents=True);mp.write_text(json.dumps(native,indent=2)+'\n');tp.write_bytes(tex);parity,_=artifact_parity(bb,out)
 return {'state':state,'localVisualBounds':extent,'connectedCuboids':len(q),'faceNativeGrid':[16,16],**parity}
def export(source,out):
 c=contracts();require(digest(source)==SOURCE_SHA,'exact authored visual shell source');v=json.loads(source.read_text());require(v['schema']=='origins/gathering-node-shell-models/1' and v['unbound'] is True,'unbound visual-only shell')
 out.mkdir();rows=[]
 for study in v['studies']:
    key=study['key'];name,host,carrier,cmd=EXPECTED[key];require(study['name']==name,'exact contract label')
    p=out/key;p.mkdir()
    ready=model(study,'available',p/'available');spent=model(study,'recovering',p/'recovering')
    require(ready['connectedCuboids']>spent['connectedCuboids'] and ready['localVisualBounds']['z'][1]>spent['localVisualBounds']['z'][1],'not color-only geometry')
    # Every ore visible face must remove copper and green oxide in recovering original skin.
    vspent=study['states']['recovering']
    if key=='blackglass_copper':require(all(not(set(''.join(vspent[f]))&set('cCHgG')) for f in FACES),'recovering visible ore texture still copper')
    rows.append({'key':key,'name':name,'nativeHost':host,'harvestedCarrier':carrier,'harvestedCMD':cmd,'canonicalContract':c[key],'states':[ready,spent],'visualHold':True})
 require({r['key'] for r in rows}==set(EXPECTED),'exact two shells')
 p={'reviewOnly':True,'mountAuthorized':False,'runtimeChanged':False,'activeSelectorAssigned':False,'collisionChanged':False,'nativeClientObserved':False,
    'sourceSHA256':digest(source),'canonicalSourcePins':PINS,'placement':v['placement'],'placementOrOcclusionActuallyProved':False,'hostBlockChanged':False,
    'excludedOtherHostContracts':{k:c[k] for k in ('stormfern_fiber','frostiron_ore')},'items':rows}
 (out/'Proof.json').write_text(json.dumps(p,indent=2)+'\n');return p
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.source,a.out)
