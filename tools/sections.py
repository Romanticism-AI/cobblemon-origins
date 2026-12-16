"""Offline sections of real saved chunks. Run after world.py. No client or server dependencies."""
from functools import lru_cache
from pathlib import Path
import base64,io,struct,zlib,json
import numpy as np
import nbtlib
from cosmetics import BUILD,ROOT
from lands import LANDMARKS,REALMS,BOSSES
from continent import PROFILES
from PIL import Image
palette={'air':0}
@lru_cache(6)
def region(x,z):
    return (BUILD/f'Tres-Coronas/region/r.{x}.{z}.mca').read_bytes()
@lru_cache(512)
def read(x,z):
    buf=region(x//32,z//32)
    k=(x%32+32*(z%32))*4
    off=int.from_bytes(buf[k:k+3],'big')*4096
    n,codec=struct.unpack_from('>IB',buf,off)
    assert codec==2
    payload=nbtlib.File.parse(io.BytesIO(zlib.decompress(buf[off+5:off+4+n])))
    assert int(payload['xPos'])==x and int(payload['zPos'])==z
    grid=np.zeros((128,16,16),dtype='uint8')
    for s in payload['sections']:
        y=16*int(s['Y'])-48
        if y<0:continue
        b=s['block_states']
        ids=[]
        for obj in b['palette']:
            name=str(obj['Name']).split(':')[1]
            ids.append(palette.setdefault(name,len(palette)))
        if len(ids)==1:grid[y:y+16]=ids[0]
        else:
            bits=max(4,(len(ids)-1).bit_length())
            val=np.asarray(b['data'],dtype='uint64')
            shifts=np.arange(64//bits,dtype='uint64')*bits
            decoded=((val[:,None]>>shifts)&((1<<bits)-1)).ravel()[:4096]
            grid[y:y+16]=np.asarray(ids,dtype='uint8')[decoded].reshape(16,16,16)
    return grid
def volume(x,z):
    a,b=(x-64)//16,(z-64)//16
    area=np.empty((128,144,144),dtype='uint8')
    for i in range(9):
        for j in range(9):
            area[:,16*i:16*i+16,16*j:16*j+16]=read(a+j,b+i)
    ox,oz=x%16,z%16
    data=area[:,oz:oz+128,ox:ox+128].tobytes()
    raw=zlib.compress(data,5)
    assert data==zlib.decompress(raw)
    return base64.b64encode(raw).decode()
points=[]
def capture(title,category,r,x,z,y,desc):
    points.append(dict(title=title,cat=category,r=REALMS[r] if r<3 else 'Centro',x=x,z=z,y=y,desc=desc,src=volume(x,z)))
mask=Image.open(BUILD/'hab.png')
for i,(x,z,name,*_) in enumerate(PROFILES):
    # Only use a center on its own land. Sample local topography, not necessarily a waypoint.
    offsets=((a,b) for a in range(-240,241,8) for b in range(-240,241,8))
    candidates=[(a,b) for a,b in offsets if all(mask.getpixel((2048+x+a+h,2048+z+b+k))==i+1 for h in (-20,0,20) for k in (-20,0,20))]
    if not candidates:
        # Choose an interior sample from the actual climate mask, not a
        # potentially obsolete authored province center.
        from scipy.ndimage import distance_transform_edt
        field=distance_transform_edt(np.asarray(mask)==i+1)
        row,col=np.unravel_index(field.argmax(),field.shape)
        assert field[row,col]>=20,(i,field[row,col])
        candidates=[(int(col)-2048-x,int(row)-2048-z)]
    u,v=min(candidates,key=lambda p:p[0]**2+p[1]**2)
    capture(name,'Subbioma',i//7,x+u,z+v,None,'Fragmento del paisaje. La coordenada señala el centro de la muestra.')
for d in LANDMARKS:
    x,y,z=d['pos']
    typ='Alfa' if d['site'] in BOSSES else 'Coto' if d['hunt'] else {'vault':'Bóveda','edge':'Frontera','wild':'Hábitat'}.get(d.get('extra'),'Lugar')
    capture(d['name'],typ,d['r'],x,z,y+1,d['desc'])
assert len(points)==145 and len(palette)<256
out=BUILD/'ORIGINS-Relieve.html'
out.write_text((ROOT/'tools/sections.html').read_text().replace('/*DATA*/',json.dumps(points,ensure_ascii=False,separators=(',',':'))).replace('/*BLOCKS*/',json.dumps(list(palette))),encoding='utf8')
print('Verified',len(points),'sections with',len(palette),'materials,',out.stat().st_size,'bytes')
