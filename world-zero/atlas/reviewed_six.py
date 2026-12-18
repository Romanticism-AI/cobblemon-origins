"""Render one pixel per real topmost occupied column; no extrapolation."""
from base64 import b64encode
import argparse, hashlib, io, json, math, sys
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'qa'))
from build_private_reviewed_six import decode, records, coords
from PIL import Image
from topography import material_rgb

GEOMETRY='c3397bf0191f4839b7a52561191ab48457960c504cfee77deac7ee6ec09c3664'
REHEARSAL='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
HERE=Path(__file__).parent
def sha(raw): return hashlib.sha256(raw).hexdigest()
def read_pin(path,expected):
    data=path.read_bytes()
    if sha(data)!=expected: raise ValueError('unreviewed input: '+str(path))
    return data

def raster(geometry):
    raw=read_pin(geometry,GEOMETRY)
    cols={}
    with ZipFile(io.BytesIO(raw)) as z:
        regions=json.loads(z.read('geometry-receipt.json'))['regions']
        blocks=0
        for name,row in sorted(regions.items()):
            region=z.read(name)
            assert sha(region)==row['sha256']
            rx,rz=coords(name)
            for i,packet in records(region).items():
                cx,cz=rx*32+i%32,rz*32+i//32
                b=decode(packet,cx,cz,name)
                blocks+=len(b)
                for (x,y,z0),m in b.items():
                    p=16*cx+x,16*cz+z0
                    if p not in cols or y>cols[p][0]:cols[p]=y,m.removeprefix('minecraft:')
    assert len(regions)==42 and blocks==4645259
    x0,x1=min(x for x,z in cols),max(x for x,z in cols)
    z0,z1=min(z for x,z in cols),max(z for x,z in cols)
    marks=sorted({m for y,m in cols.values()})
    ids={m:i+1 for i,m in enumerate(marks)}
    img=Image.new('RGBA',(x1-x0+1,z1-z0+1)); info=Image.new('RGBA',img.size)
    pix,rawpix=img.load(),info.load()
    for (x,z),(y,m) in cols.items():
        dx=cols.get((x+1,z),(y,m))[0]-cols.get((x-1,z),(y,m))[0]
        dz=cols.get((x,z+1),(y,m))[0]-cols.get((x,z-1),(y,m))[0]
        tone=1+max(-.28,min(.24,(dx+dz)*.035))
        color=material_rgb(m)
        pix[x-x0,z-z0]=tuple(max(0,min(255,round(tone*c))) for c in color)+(255,)
        assert -64<=y<=319 and ids[m]<=255
        h=y+64
        rawpix[x-x0,z-z0]=ids[m],h%256,h//256,255
    def png(im):
        f=io.BytesIO();im.save(f,format='PNG',optimize=True);return f.getvalue()
    return png(img),png(info),dict(origin=[x0,z0],size=list(img.size),materials=['',*marks],
                                    dataColumns=len(cols),regions=42,blocks=blocks,geometry=GEOMETRY)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('geometry','rehearsal','output'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--frostpine-inset',type=Path)
    a=p.parse_args()
    with ZipFile(io.BytesIO(read_pin(a.rehearsal,REHEARSAL))) as r:
        waypoints=json.loads(r.read('Region-Preview-Verification.json'))['waypoints']
    terrain,probe,meta=raster(a.geometry)
    meta['waypoints']=waypoints;meta['rehearsal']=REHEARSAL
    inset=read_pin(a.frostpine_inset,'46ce9d5e73031a5d712dfb02238af001ba17e90cae388133485f421a7fc781d2') if a.frostpine_inset else None
    meta['frostpineInset']=bool(inset)
    # Data URL keeps the readback canvas origin-clean when opened with file://.
    meta['probeData']='data:image/png;base64,'+b64encode(probe).decode('ascii')
    document=(HERE/'reviewed_six.html').read_bytes()
    # Classic script, intentionally no fetch(): file:// works offline.
    payload=('window.ORIGINS='+json.dumps(meta,ensure_ascii=True,separators=(',',':'))+';\n').encode()
    from build_exploration_save import zip_item
    with ZipFile(a.output,'x') as z:
        for n,b in [('index.html',document),('world.js',payload),('terrain.png',terrain),('probe.png',probe)]:
            zip_item(z,n,b)
        if inset: zip_item(z,'frostpine.png',inset)
    meta.pop('probeData')
    print(json.dumps({**meta,'waypoints':len(waypoints)},indent=2))
if __name__=='__main__': main()
