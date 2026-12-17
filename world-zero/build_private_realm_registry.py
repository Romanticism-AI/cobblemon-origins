"""Build a replacement core plus composer for a fresh private World Zero test only."""
from __future__ import annotations
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from compose_districts import compile_districts, placement_token, read_manifest
from export_minecraft import SOIL
from sanctuary_runtime import REALMS, parse_realms, emit_realms, AIR

# Deliberately do not accept a generic "compatible" core or a second runtime overlay.
CORE_SHA = frozenset((
    "53d5c67a42b0f5bb7178b3a43f6c917e099f108d49a041cb49551e497260174f", # Articuno 1–10 independent audit
    'aac612ea18ae83b5f212398670c00145be8169f34b4f1ce2e22232f991598055',
    'f68df4e8379f1f8dc04651264d5a75265543ca4a15a7a15f1d06572c1a95ffdf',
))
NS = 'origins_zero'
PREFIX = f'data/{NS}/function/'
SCHEMA = 'origins.world-zero.private-realms.v1'
OW = 'execute in minecraft:overworld '


def check_registry(doc, districts):
    if not isinstance(doc,dict) or set(doc)!={'schema','private_test','sanctuaries'} or doc['schema']!=SCHEMA or doc['private_test'] is not True:
        raise ValueError('Explicit private test registry required')
    available={d.name:d for d in districts if d.status=='preview'}
    out={}
    if not isinstance(doc['sanctuaries'],list) or not 1<=len(doc['sanctuaries'])<=2:
        raise ValueError('Supply one or two verified authored sanctuaries')
    for e in doc['sanctuaries']:
        if not isinstance(e,dict) or set(e)!={'status','district','realm','sanctuary','local_anchor','absolute_anchor','yaw','pitch'} or e['status']!='built_verified':
            raise ValueError('Each test candidate needs a built_verified declaration and complete anchors')
        d=available.get(e['district'])
        realm=e['realm']
        if d is None or realm not in REALMS[1:] or d.realm!=realm or realm in out:
            raise ValueError('Requires one exact authored preview per newly admitted realm')
        claimed=(e['sanctuary'],e['local_anchor'],e['yaw'],e['pitch'])
        if d.authored_arrival!=claimed:
            raise ValueError('Registry must match explicit source sanctuary, anchor and facing')
        p=d.geometry
        def block_at(x,y,z):
            top,surface,water=p.terrain[z][x]
            if (x,y,z) in p.overlays:return p.overlays[x,y,z]
            if y==top:return surface
            if y<top:return 'minecraft:dirt' if top-y<=2 and surface.split('[')[0] in SOIL else 'minecraft:stone'
            return 'minecraft:water' if water is not None and y<=water else 'minecraft:air'
        planned={r:{'status':'planned'} for r in REALMS}
        planned[realm]={'status':'built','sanctuary':e['sanctuary'],'anchor':e['local_anchor'],'yaw':e['yaw'],'pitch':e['pitch']}
        s=parse_realms(planned,p.width,p.depth,p.base_y,block_at)[realm]
        x,y,z=s.anchor
        ox,oz=d.origin
        absolute=(x+ox,y,z+oz)
        if not isinstance(e['absolute_anchor'],list) or any(type(v)is not int for v in e['absolute_anchor']) or e['absolute_anchor']!=list(absolute):
            raise ValueError('Absolute anchor must exactly equal translated local anchor')
        if s.anchor!=p.spawn:
            raise ValueError('Local anchor does not match the authored preview spawn')
        # Authoring gate is stricter than the runtime 3×3 floor / 2-head-space check.
        if not (2<=x<p.width-2 and 2<=z<p.depth-2 and y<=315):
            raise ValueError('5×5 authored pad must lie entirely within its district')
        from sanctuary_runtime import SAFE_FLOOR
        for a in range(x-2,x+3):
            for b in range(z-2,z+3):
                if block_at(a,y-1,b).split('[')[0].removeprefix('minecraft:') not in SAFE_FLOOR or any(block_at(a,y+h,b) not in AIR for h in range(4)):
                    raise ValueError(f'5×5 authored pad is unsafe at {a},{y},{b}')
        from dataclasses import replace
        out[realm]=(d,replace(s,anchor=absolute,floor=tuple((a+ox,b+oz,m) for a,b,m in s.floor)))
    return out


def build_core(raw, registry):
    from io import BytesIO
    if sha256(raw).hexdigest() not in CORE_SHA:
        raise ValueError('Pinned Stillwing core SHA256 does not match')
    with ZipFile(BytesIO(raw)) as z:
        files={n:z.read(n) for n in z.namelist()}
    def read(n):return files[PREFIX+n+'.mcfunction'].decode().splitlines()
    def put(n,lines):files[PREFIX+n+'.mcfunction']=('\n'.join(lines)+'\n').encode()
    generated={}
    def fn(n,lines):generated[n]=list(lines)
    cooked={r: registry[r][1] if r in registry else None for r in REALMS}
    _, tick, _, _, _=emit_realms(fn,lambda *_:None,NS,cooked)
    ready_obj='owzr_ready'
    load=read('load')
    load.append(f'scoreboard objectives add {ready_obj} dummy')
    menu=read('realm/menu')
    previous_tick=read('tick')
    authoritative_next=[]
    for realm,(d,s) in registry.items():
        code=s.code
        own=f'realm/{realm}'
        hold='#'+d.name
        proof=placement_token(d)
        identity=json.dumps([d.digest,s.anchor,s.yaw,s.pitch,s.label],separators=(',',':'))
        ticket=int.from_bytes(sha256(identity.encode()).digest()[:4],'big',signed=True)
        # Guard for installed exact geometry, then explicit operator opt-in, then live collision.
        placed=[
            'execute unless score #build owz_state matches 2 run return 0',
            f'execute unless score {hold} owzm_stage matches 2 run return 0',
            f'execute unless score {hold} owzm_proof matches {proof} run return 0',
        ]
        known=[*placed,f'execute unless score #{realm} {ready_obj} matches {ticket} run return 0']
        put(own+'/available',[*known,f'return run function {NS}:{own}/safe'])
        floor=s.floor
        load_window=sorted({(a//16,b//16) for a,b,_ in floor})
        put(own+'/pin',[
            'execute if entity @a run return 0',*placed,
            *(OW+f'run forceload add {a*16} {b*16}' for a,b in load_window),
        ])
        put(own+'/enable',[
            'execute if entity @a run return 0',*placed,
            f'execute unless function {NS}:{own}/safe run return 0',
            f'scoreboard players set #{realm} {ready_obj} {ticket}','return 1',
        ])
        # Verify the pins separately from transient chunk presence.
        enable=read(own+'/enable')
        checks=[]
        for a,b in load_window:
            checks.extend([OW+f'store success score #pin {ready_obj} run forceload query {a*16} {b*16}',
                           f'execute unless score #pin {ready_obj} matches 1 run return 0'])
        put(own+'/enable',enable[:1+len(placed)]+checks+enable[1+len(placed):])
        for suffix in ('safe','travel','pick','respawn','protect'):
            name=f'{own}/{suffix}'
            lines=generated[name]
            if suffix=='travel':
                lines=[row.replace(f'function {NS}:{own}/safe',f'function {NS}:{own}/available') for row in lines]
            if suffix=='pick':
                lines=lines[:2]+[
                    f'execute unless function {NS}:{own}/available run return run function {NS}:{own}/dormant'
                ]+lines[2:]
            put(name,lines)
        put(own+'/dormant',['tellraw @s '+json.dumps({'text':s.label+' aún no está disponible en esta prueba.','color':'yellow'}),'return 0'])
        # Preserve the default menu and leave the prior locked choice logic unchanged.
        button=json.dumps({'text':f' [{realm.title()} · {s.label} · prueba privada]','color':'aqua',
                           'clickEvent':{'action':'run_command','value':f'/trigger owz_realm_pick set {code*10}'}},ensure_ascii=False)
        menu.append(f'execute if function {NS}:{own}/available run tellraw @s {button}')
        authoritative_next.extend(line for line in tick if f'{own}/' in line)
    put('load',load)
    put('realm/menu',menu)
    put('tick',previous_tick+authoritative_next)
    return files


def write_zip(path, files):
    with ZipFile(path,'x') as z:
        for n,b in sorted(files.items()):
            z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),b if isinstance(b,bytes) else b.encode(),
                       compress_type=ZIP_DEFLATED,compresslevel=9)


def run(core, manifest, registry_file, destination):
    districts=read_manifest(json.loads(manifest.read_text()),manifest.parent)
    registry=check_registry(json.loads(registry_file.read_text()),districts)
    raw=core.read_bytes()
    files=build_core(raw,registry)
    placed=compile_districts(districts)
    destination.mkdir(parents=True,exist_ok=False)
    write_zip(destination/'ORIGINS-Private-Realm-Core.zip',files)
    write_zip(destination/'ORIGINS-District-Composition.zip',placed)
    info={'private_test':True,'client_verified':False,'production_realms_activated':[],'input_core_sha256':sha256(raw).hexdigest(),
          'candidates':{r:{'district':d.name,'source_sha256':d.digest,'absolute_anchor':s.anchor,
                           'local_anchor':d.geometry.spawn,'yaw':s.yaw,'pitch':s.pitch,
                           'runtime_status':'dormant_until_console_pin_enable'} for r,(d,s) in registry.items()}}
    (destination/'private-registry.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
    return info


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('core','compose','registry','output-dir'):
        p.add_argument('--'+arg,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(run(a.core,a.compose,a.registry,a.output_dir),ensure_ascii=False,indent=2))
