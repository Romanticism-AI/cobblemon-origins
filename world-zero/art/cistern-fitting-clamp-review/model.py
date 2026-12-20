"""Editable matching clamp geometry output, with no item route or pack metadata."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from io import BytesIO
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
import json
from PIL import Image, ImageDraw
import export

ROOT=Path(__file__).resolve().parent
NS='origins_cistern_clamp_review'
REF=NS+':item/cistern_clamp'
PALETTE=dict(export.cistern_fitting.PALETTE)
PALETTE['thread']=('#322f2c','#564e45','#817364','#af9e82','#e2ca9b')
FACES=export.cistern_fitting.FACES

def validate(parts):
    bounds={name:(a,b) for name,_,_,a,b in parts}
    if len(bounds)!=len(parts) or any(not all(0<=x<y<=16 for x,y in zip(a,b)) for a,b in bounds.values()):
        raise ValueError('Duplicated or invalid geometry')
    def overlap(first,second):
        a,b=bounds[first];c,d=bounds[second]
        return all(min(v,w)>max(x,y) for x,v,y,w in zip(a,b,c,d))
    visited=set();stack=[parts[0][0]]
    while stack:
        name=stack.pop()
        if name in visited:continue
        visited.add(name);stack.extend(n for n in bounds if n not in visited and overlap(name,n))
    if visited!=bounds.keys():raise ValueError('Parts must be positively connected')
    a,b=bounds['Fixed verdigris shoe'];c,d=bounds['Moving verdigris shoe']
    if not (a[1]>d[1] and all(min(b[i],d[i])>max(a[i],c[i]) for i in (0,2))):
        raise ValueError('Opposed pressure shoes must remain aligned and open')
    return round(a[1]-d[1],4)

def atlas():
    im=Image.open(BytesIO(export.cistern_fitting.atlas())).convert('RGB')
    draw=ImageDraw.Draw(im)
    for i in range(6):
        x=i*8;y=32; colors=PALETTE['thread']; mid=(3,2,2,1,4,1)[i]
        draw.rectangle((x,y,x+7,y+7),fill=colors[mid])
        for j in range(7):
            draw.point((x+j,y+1+j//4),fill=colors[min(mid+1,4)])
            draw.point((x+j,y+5+j//4),fill=colors[mid-1])
    b=BytesIO();im.save(b,'PNG');return b.getvalue()

def model():
    spec=json.loads((ROOT/'geometry.json').read_text());parts=spec['parts'];gap=validate(parts)
    display={k:dict(rotation=r,translation=t,scale=[s]*3) for k,(r,t,s) in spec['poses'].items()}
    uid=lambda name:str(uuid5(NAMESPACE_URL,NS+'/'+name)); groups=defaultdict(list); cubes=[]; elements=[]
    tex=atlas()
    for name,group,mat,a,b in parts:
        row=list(PALETTE).index(mat)*8
        uv={f:[col*8+.125,row+.125,col*8+7.875,row+7.875] for col,f in enumerate(FACES)}
        bounds={'from':a,'to':b}
        cubes.append(dict(bounds,name=name,uuid=uid(name),origin=[8,8,8],type='cube',box_uv=False,
                          faces={f:{'uv':u,'texture':0} for f,u in uv.items()}))
        elements.append(dict(bounds,faces={f:{'uv':[n/4 for n in u],'texture':'#0'} for f,u in uv.items()}))
        groups[group].append(uid(name))
    bb=dict(name='Cistern Fitting clamp study',meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
            resolution=dict(width=64,height=64),elements=cubes,display=display,
            textures=[dict(id='0',uuid=uid('atlas'),name='cistern_clamp.png',width=64,height=64,uv_width=64,uv_height=64,namespace=NS,folder='item',mode='bitmap',internal=True,source='data:image/png;base64,'+b64encode(tex).decode())],
            outliner=[dict(name=g,uuid=uid(g),origin=[8,8,8],children=ids,export=True,visibility=True) for g,ids in groups.items()])
    item=dict(gui_light='front',textures={'0':REF,'particle':REF},display=display,elements=elements)
    return bb,item,tex,gap

def write(out):
    bb,item,tex,gap=model()
    out.mkdir(parents=True,exist_ok=False)
    (out/'Cistern-Clamp.bbmodel').write_text(json.dumps(bb,indent=2)+'\n')
    (out/'cistern_clamp.json').write_text(json.dumps(item,indent=2)+'\n')
    (out/'cistern_clamp.png').write_bytes(tex)
    export.icon().save(out/'cistern_clamp_icon.png')
    (out/'model-review.json').write_text(json.dumps({'parts':len(bb['elements']),'pressureGap':gap,'connected':True,'nativeClientTested':False,'selectorChanged':False,'packMounted':False},indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('out',type=Path);write(p.parse_args().out)
