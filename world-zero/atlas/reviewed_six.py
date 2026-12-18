"""Render one pixel per real topmost occupied column; no extrapolation."""
from base64 import b64encode
import argparse, hashlib, io, json, math, sys
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'qa'))
from build_private_reviewed_six import decode, records, coords, payload
from offline_anvil import parse_chunk
from PIL import Image
from topography import material_rgb
from resource_layers import points, validate
import hunt_layers
import wayfinding_layer

GEOMETRY='c3397bf0191f4839b7a52561191ab48457960c504cfee77deac7ee6ec09c3664'
REHEARSAL='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
HERE=Path(__file__).parent
def sha(raw): return hashlib.sha256(raw).hexdigest()
def read_pin(path,expected):
    data=path.read_bytes()
    if sha(data)!=expected: raise ValueError('unreviewed input: '+str(path))
    return data

def raster(geometry, expansion=None, resources=(), zapdos_ledger=None, moltres_channels=None, articuno_hollows=None, middle=None, late=None):
    raw=read_pin(geometry,GEOMETRY)
    cols={}
    probes={}
    overlay,fields,owners,reserve=expansion or ({},[],{}, {})
    hunts=[]
    if zapdos_ledger or moltres_channels or articuno_hollows or middle or late:
        with ZipFile(io.BytesIO(raw)) as z:
            base_pins={k:v['sha256'] for k,v in json.loads(z.read('geometry-receipt.json'))['regions'].items()}
        final_pins={**base_pins,**{n:sha(r[0]) for n,r in overlay.items()}}
        signed=set(final_pins.values()) | {f['retainsRegion'] for f in fields if 'retainsRegion' in f}
        if zapdos_ledger: hunts.extend(hunt_layers.zapdos(zapdos_ledger,signed))
        if moltres_channels: hunts.extend(hunt_layers.moltres(moltres_channels,signed))
        if articuno_hollows: hunts.extend(hunt_layers.articuno(articuno_hollows,signed))
        for realm, raw_proof in (middle or {}).items():
            hunts.extend(hunt_layers.mid(raw_proof,signed,realm))
        for realm, raw_proof in (late or {}).items():
            hunts.append(hunt_layers.late(raw_proof,signed,realm))
    for node in [*resources,*hunts]:
        for x,y,z in node['witness']:
            probes.setdefault((x//16,z//16),set()).add((x,y,z))
    observed={};baseline_observed={}
    with ZipFile(io.BytesIO(raw)) as z:
        regions=json.loads(z.read('geometry-receipt.json'))['regions']
        blocks=0
        for name,row in sorted(regions.items()):
            region=z.read(name)
            if sha(region)!=row['sha256']: raise ValueError("Unexpected base region: "+name)
            if name in overlay:
                original=region
                replacement, original_pin, _=overlay[name]
                if sha(region)!=original_pin: raise ValueError("Wrong review base for "+name)
                region=replacement
            rx,rz=coords(name)
            original_packets=records(original) if name in overlay else {}
            for i,packet in records(region).items():
                cx,cz=rx*32+i%32,rz*32+i//32
                spruce_regions={'region/r.-4.-2.mca','region/r.1.1.mca','region/r.4.-2.mca','region/r.1.0.mca','region/r.-4.-3.mca','region/r.4.-1.mca','region/r.-3.-2.mca'}
                b=(parse_chunk(payload(packet),cx,cz,persistent_spruce=True,
                   extra_dry={'moss_block'} if name in {'region/r.4.-2.mca','region/r.1.0.mca','region/r.-4.-3.mca','region/r.4.-1.mca','region/r.-3.-2.mca'} else ())
                   if name in overlay and name in spruce_regions else decode(packet,cx,cz,name))
                blocks+=len(b)
                required=probes.get((cx,cz),())
                original_blocks=(decode(original_packets[i],cx,cz,name)
                                 if required and name in overlay and i in original_packets
                                 else {} if name in overlay else b)
                for p in required:
                    x,y,z0=p
                    material=b.get((x%16,y,z0%16))
                    observed[p]=material.removeprefix('minecraft:') if material is not None else None
                    material=original_blocks.get((x%16,y,z0%16))
                    if material is not None: baseline_observed[p]=material.removeprefix('minecraft:')
                for (x,y,z0),m in b.items():
                    p=16*cx+x,16*cz+z0
                    if p not in cols or y>cols[p][0]:cols[p]=y,m.removeprefix('minecraft:')
    expected_cols=653995+sum(f['newColumns'] for f in fields)
    expected_blocks=4645259+sum(x[2] for x in overlay.values())
    if (len(regions),len(cols),blocks)!=(42,expected_cols,expected_blocks):
        raise ValueError("Unexpected native raster byte content")
    if any(tuple(row[::2]) not in cols for f in fields for trail in f['paths'] for row in trail):
        raise ValueError("Pinned terrain route lies off the saved surface")
    report={"resources":validate(resources,baseline_observed)} if resources else {}
    if resources and fields: validate(resources,observed)
    if hunts:
        for h in hunts:
            if any((x,z) not in cols for x,y,z in h['paths'][0]):
                raise ValueError('Hunt withdrawal is not entirely on authored terrain')
        report['huntSurvey']=hunt_layers.validate(hunts,observed)
    if fields:
        from expansion_inputs import counts
        report.update(fields=fields,reserveCells=reserve,authoredColumnsByRealm=counts(cols,owners,reserve))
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
                                    dataColumns=len(cols),regions=42,blocks=blocks,geometry=GEOMETRY,**report)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('geometry','rehearsal','output'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--frostpine-inset',type=Path)
    p.add_argument('--wayfinding-reviewed',type=Path)
    p.add_argument('--expansion',type=Path,nargs=3,metavar=('RIMEFOLD','SPLITREED','KILNWARD'))
    p.add_argument('--realm-mask',type=Path)
    p.add_argument('--slatewake',type=Path)
    p.add_argument('--gustbreak',type=Path)
    p.add_argument('--outwash',type=Path)
    p.add_argument('--leegrass',type=Path)
    p.add_argument('--kettlecut',type=Path)
    p.add_argument('--slagveil',type=Path)
    p.add_argument('--rainwake',type=Path)
    p.add_argument('--firedrain',type=Path)
    p.add_argument('--winnow',type=Path)
    p.add_argument('--zapdos-hunt-ledger',type=Path)
    p.add_argument('--moltres-hunt-coverage',type=Path)
    p.add_argument('--articuno-hunt-coverage',type=Path)
    for realm in hunt_layers.MIDDLE: p.add_argument('--'+realm+'-mid-hunt',type=Path)
    for realm in hunt_layers.LATE: p.add_argument('--'+realm+'-late-hunt',type=Path)
    a=p.parse_args()
    if bool(a.expansion)!=bool(a.realm_mask): p.error('--expansion and --realm-mask must be paired')
    if a.slatewake and not a.expansion: p.error('--slatewake extends the exact expansion edition only')
    if a.gustbreak and not a.slatewake: p.error('--gustbreak expects the same edition including Slatewake')
    if a.outwash and not a.gustbreak: p.error('--outwash expects the same edition including Gustbreak')
    if a.leegrass and not a.outwash: p.error('--leegrass expects the same edition including Cistern Outwash')
    if a.kettlecut and not a.leegrass: p.error('--kettlecut expects the exact edition including Leegrass')
    if a.slagveil and not a.kettlecut: p.error('--slagveil expects all exact earlier fields')
    if a.winnow and not a.firedrain: p.error('--winnow expects the grounded Firedrain edition')
    if a.firedrain and not a.rainwake: p.error('--firedrain expects exact ten-field geometry')
    if a.rainwake and not a.slagveil: p.error('--rainwake expects all exact earlier fields')
    mid_sources={r:getattr(a,r+'_mid_hunt') for r in hunt_layers.MIDDLE}
    late_sources={r:getattr(a,r+'_late_hunt') for r in hunt_layers.LATE}
    if any(late_sources.values()) and not a.winnow: p.error('late hunt overlay needs exact twelve-field edition')
    if (a.zapdos_hunt_ledger or a.moltres_hunt_coverage or a.articuno_hunt_coverage or
        any(mid_sources.values())) and not a.rainwake: p.error('hunt survey needs the ten-field edition')
    expansion=None
    if a.expansion:
        from expansion_inputs import load
        expansion=load(a.expansion,a.realm_mask,read_pin,sha,a.slatewake,a.gustbreak,a.outwash,a.leegrass,a.kettlecut,a.slagveil,a.rainwake,a.firedrain,a.winnow)
    with ZipFile(io.BytesIO(read_pin(a.rehearsal,REHEARSAL))) as r:
        waypoints=json.loads(r.read('Region-Preview-Verification.json'))['waypoints']
        resources=points(r)
    led=read_pin(a.zapdos_hunt_ledger,hunt_layers.ZAPDOS_LEDGER) if a.zapdos_hunt_ledger else None
    mol=read_pin(a.moltres_hunt_coverage,hunt_layers.MOLTRES_COVERAGE) if a.moltres_hunt_coverage else None
    ice=read_pin(a.articuno_hunt_coverage,hunt_layers.ARTICUNO_COVERAGE) if a.articuno_hunt_coverage else None
    mid={realm:read_pin(path,hunt_layers.MIDDLE[realm][0]) for realm,path in mid_sources.items() if path}
    last={realm:read_pin(path,hunt_layers.LATE[realm][0]) for realm,path in late_sources.items() if path}
    terrain,probe,meta=raster(a.geometry,expansion,resources,led,mol,ice,mid,last)
    meta['waypoints']=waypoints+meta.get('fields',[]);meta['rehearsal']=REHEARSAL
    inset=read_pin(a.frostpine_inset,'46ce9d5e73031a5d712dfb02238af001ba17e90cae388133485f421a7fc781d2') if a.frostpine_inset else None
    meta['frostpineInset']=bool(inset)
    if a.wayfinding_reviewed:
        meta['atlasGlyphs']=wayfinding_layer.read(read_pin(a.wayfinding_reviewed,wayfinding_layer.PIN))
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
    if 'atlasGlyphs' in meta: meta['atlasGlyphs']=sorted(meta['atlasGlyphs'])
    proof={**meta,'waypoints':len(meta['waypoints'])}
    if 'fields' in proof: proof['fields']=[{k:v for k,v in f.items() if k!='paths'} for f in proof['fields']]
    print(json.dumps(proof,indent=2))
if __name__=='__main__': main()
