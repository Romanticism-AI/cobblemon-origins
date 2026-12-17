"""Compile disjoint, inactive ORIGINS district previews for a fresh World Zero test instance."""
from __future__ import annotations
import argparse
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

from export_minecraft import AIR, ATTACHABLE, chunk_geometry, read_plan

NS='origins_compose'
CHUNK_LIMIT=96
REFERENCE_Y=319
ABS_LIMIT=29999968
ROLES={'articuno','zapdos','moltres','shared'}
ID=re.compile(r'[a-z][a-z0-9_]{0,23}\Z')

@dataclass(frozen=True)
class District:
    name:str
    realm:str
    status:str
    origin:tuple[int,int]|None
    size:tuple[int,int]|None
    geometry:object=None
    digest:str|None=None
    discarded_realm_marker:bool=False
    authored_arrival:tuple|None=None
    @property
    def box(self):
        if self.origin is None:return None
        x,z=self.origin;w,d=self.size
        return x,z,x+w-1,z+d-1
    @property
    def chunk_box(self):
        return None if self.box is None else tuple(a//16 for a in self.box)


def pair(a,name,lo,hi,alignment=1):
    if not isinstance(a,list) or len(a)!=2 or any(type(x) is not int or not lo<=x<=hi or x%alignment for x in a):
        raise ValueError(f'{name} must be two integers in {lo}..{hi}, aligned to {alignment}')
    return tuple(a)


def read_manifest(doc,parent):
    if not isinstance(doc,dict) or doc.get('schema')!='origins.world-zero.compose.v1':
        raise ValueError('Wrong compose schema')
    inp=doc.get('districts')
    if not isinstance(inp,list) or not 1<=len(inp)<=12:
        raise ValueError('Supply 1..12 district entries')
    existing=[];districts=[]
    parent=parent.resolve()
    for d in inp:
        if not isinstance(d,dict):raise ValueError('Invalid district')
        name,realm,status=d.get('id'),d.get('realm'),d.get('status')
        if not isinstance(name,str) or not ID.fullmatch(name) or name in {x.name for x in districts}:
            raise ValueError('District id is invalid or repeated')
        if realm not in ROLES or status not in ('existing','preview','planned'):
            raise ValueError(f'{name}: unsupported realm or status')
        permitted={'id','realm','status','origin','size'}|({'geometry','sha256','discard_local_fixture_realm'} if status=='preview' else set())
        if set(d)-permitted:raise ValueError(f'{name}: unexpected field; no runtime activation through composer')
        origin=None if d.get('origin') is None else pair(d['origin'],name+'.origin',-ABS_LIMIT,ABS_LIMIT,16)
        size=None if d.get('size') is None else pair(d['size'],name+'.size',1,512)
        if (origin is None)!=(size is None) or (status!='planned' and origin is None):
            raise ValueError(f'{name}: give a complete origin and size or no planned allocation')
        if origin is not None and max(origin[i]+size[i]-1 for i in (0,1))>ABS_LIMIT:
            raise ValueError(f'{name}: outside bounded Minecraft coordinates')
        plan=h=None
        discarded=False
        authored_arrival=None
        if status=='existing':
            if realm!='articuno' or origin!=(0,0):raise ValueError('Only the existing Articuno layout at [0,0] is supported')
            if size[0]<320 or size[1]<432:raise ValueError('Reserve the complete current Articuno footprint (320×432 minimum)')
            existing.append(name)
        if status=='preview':
            path=d.get('geometry')
            if not isinstance(path,str) or Path(path).is_absolute():raise ValueError(f'{name}: geometry path must be relative')
            path=(parent/path).resolve()
            if not path.is_relative_to(parent):raise ValueError(f'{name}: geometry path escapes manifest folder')
            raw=path.read_bytes();h=sha256(raw).hexdigest()
            if d.get('sha256')!=h:raise ValueError(f'{name}: source digest differs from manifest')
            geom=json.loads(raw)
            # Collapse all author realms onto inert coordinates for geometry-only compilation.
            authored_realms=geom.get('realms',{})
            if not isinstance(authored_realms,dict) or any(not isinstance(x,dict) for x in authored_realms.values()):
                raise ValueError(f'{name}: malformed local realm metadata')
            built={key for key,value in authored_realms.items() if value.get('status')=='built'}
            ignored=d.get('discard_local_fixture_realm',False)
            if type(ignored) is not bool or (built and not ignored) or (ignored and (built!={realm} or realm=='articuno')):
                raise ValueError(f'{name}: local fixture realm requires explicit discard; cannot import an active realm')
            discarded=ignored
            fixture=authored_realms.get(realm) if ignored else None
            sandbox=geom.get('sandbox_arrival')
            if fixture is not None:
                authored_arrival=(fixture.get('sanctuary'),fixture.get('anchor'),fixture.get('yaw'),fixture.get('pitch'))
            elif (isinstance(sandbox,dict) and str(sandbox.get('realm','')).lower()==realm
                  and sandbox.get('status')=='isolated_architecture'):
                authored_arrival=(sandbox.get('name'),sandbox.get('anchor'),sandbox.get('yaw'),sandbox.get('pitch'))
            plan=read_plan({k:v for k,v in geom.items() if k!='realms'})
            if (plan.width,plan.depth)!=size:raise ValueError(f'{name}: claimed footprint differs from geometry')
            top=max(max(r[0] if r[2] is None else r[2] for r in row) for row in plan.terrain)
            top=max(top,max((y for _,y,_ in plan.overlays),default=top))
            if top>=REFERENCE_Y:raise ValueError(f'{name}: authored blocks enter the reserved empty reference plane')
        districts.append(District(name,realm,status,origin,size,plan,h,discarded,authored_arrival))
    if len(existing)!=1:raise ValueError('Exactly one reserved existing Articuno district is required')
    for i,a in enumerate(districts):
        for b in districts[i+1:]:
            if a.chunk_box and b.chunk_box:
                ax1,az1,ax2,az2=a.chunk_box;bx1,bz1,bx2,bz2=b.chunk_box
                if not (ax2<bx1 or bx2<ax1 or az2<bz1 or bz2<az1):
                    raise ValueError(f'Chunk allocations overlap: {a.name}, {b.name}')
    return districts


def translated(command,ox,oz):
    # These strings are produced by terrain.place(), not arbitrary user commands.
    words=command.split()
    if words[0] not in ('setblock','fill'):raise ValueError('Unexpected authored operation')
    coords=(1,) if words[0]=='setblock' else (1,4)
    for i in coords:
        words[i]=str(int(words[i])+ox);words[i+2]=str(int(words[i+2])+oz)
    return ' '.join(words)


def report(districts):
    out=[]
    for d in districts:
        v={'id':d.name,'realm':d.realm,'status':d.status,'origin':d.origin,'size':d.size,
           'world_bounds':d.box,'chunk_bounds':d.chunk_box,'placement_emitted':d.status=='preview',
           'can_activate_realm':False}
        if d.geometry is not None:
            p=d.geometry;ox,oz=d.origin;x,y,z=p.spawn
            v.update(source_sha256=d.digest,discarded_realm_marker=d.discarded_realm_marker,local_preview_point=p.spawn,
                     world_preview_point=(x+ox,y,z+oz),world_sites={
                         key:{**site,'x':site['x']+ox,'z':site['z']+oz} for key,site in p.sites.items()})
        out.append(v)
    return {'schema':'origins.world-zero.compose.report.v1','reference_y':REFERENCE_Y,
            'max_forceload_chunks_per_window':CHUNK_LIMIT,'districts':out,
            'realms_activated':[],'client_verified':False}


def placement_token(d):
    material=json.dumps([d.name,d.realm,d.origin,d.size,d.digest],separators=(',',':'))
    return int.from_bytes(sha256(material.encode()).digest()[:4],'big',signed=True)


def compile_districts(districts):
    files={'pack.mcmeta':json.dumps({'pack':{'pack_format':48,'description':'World Zero | inactive district previews'}})+'\n',
           'data/minecraft/tags/function/load.json':json.dumps({'values':[f'{NS}:load']})+'\n'}
    fnset=set()
    def fn(path,lines):
        assert path not in fnset,path
        fnset.add(path)
        files[f'data/{NS}/function/{path}.mcfunction']='\n'.join(lines)+'\n'
    ow='execute in minecraft:overworld '
    init=['scoreboard objectives add owzm_stage dummy','scoreboard objectives add owzm_proof dummy','scoreboard players add #lock owzm_stage 0']
    for d in districts:
        if d.status!='preview':continue
        p=d.geometry;ox,oz=d.origin
        pro=f'district/{d.name}'
        holder='#'+d.name
        init.append(f'scoreboard players add {holder} owzm_stage 0')
        top=max(max(r[0] if r[2] is None else r[2] for r in row) for row in p.terrain)
        top=max(top,max((y for _,y,_ in p.overlays),default=top))
        scan=tuple(chunk_geometry(p))
        cols=(p.width+15)//16
        per=max(1,CHUNK_LIMIT//cols)*cols
        windows=[scan[i:i+per] for i in range(0,len(scan),per)]
        phases=('preflight','base','water','solid','detail','verify')
        def schedule(target,ticks=1):return f'schedule function {NS}:{target} {ticks}t replace'
        def open_stage(phase,k):return f'{pro}/{phase}/{k}/open'
        def control(phase,k,i):return f'{pro}/{phase}/{k}/chunk/{i}'
        fn(f'admin/{d.name}/status',[f'scoreboard players get {holder} owzm_stage'])
        fn(f'admin/{d.name}/install',[
            'execute if entity @a run return 0',
            'execute unless score #build owz_state matches 2 run return 0',
            'execute unless score #lock owzm_stage matches 0 run return 0',
            f'execute unless score {holder} owzm_stage matches 0 run return 0',
            'scoreboard players set #lock owzm_stage 1',
            'scoreboard players set #errors owzm_stage 0',
            f'scoreboard players set {holder} owzm_stage 1',
            f'scoreboard players reset {holder} owzm_proof',
            schedule(open_stage('preflight',0)),
        ])
        fn(f'{pro}/reject',[
            'scoreboard players set #lock owzm_stage 0',
            f'scoreboard players set {holder} owzm_stage 0','return 0',
        ])
        fn(f'{pro}/done',[
            'scoreboard players set #lock owzm_stage 0',
            f'execute if score #errors owzm_stage matches 1.. run scoreboard players set {holder} owzm_stage 3',
            'execute if score #errors owzm_stage matches 1.. run return 0',
            f'scoreboard players set {holder} owzm_proof {placement_token(d)}',
            f'scoreboard players set {holder} owzm_stage 2','return 1',
        ])
        for k,strip in enumerate(windows):
            x0,z0=ox,oz+strip[0][1]
            x1,z1=ox+p.width-1,min(oz+p.depth-1,oz+strip[-1][1]+15)
            box=f'{x0} {z0} {x1} {z1}'
            assert (x1//16-x0//16+1)*(z1//16-z0//16+1)<=CHUNK_LIMIT
            for phase_i,phase in enumerate(phases):
                opened=open_stage(phase,k)
                after=open_stage(phase,k+1) if k+1<len(windows) else (
                    open_stage(phases[phase_i+1],0) if phase_i+1<len(phases) else f'{pro}/done')
                close=[ow+f'run forceload remove {box}',schedule(after)]
                pre=[]
                if phase=='preflight':
                    for lx,lz,*_ in strip:
                        pre.extend([
                            ow+f'store success score #prior owzm_stage run forceload query {ox+lx} {oz+lz}',
                            f'execute if score #prior owzm_stage matches 1 run return run function {NS}:{pro}/reject'])
                    fn(f'{pro}/reject/{k}',[
                        ow+f'run forceload remove {box}',f'function {NS}:{pro}/reject','return 0'])
                fn(opened,[
                    'execute if entity @a run return run '+schedule(opened,20),*pre,
                    ow+f'run forceload add {box}',schedule(control(phase,k,0),10),
                ])
                for j,(lx,lz,ground,fluids,overlays) in enumerate(strip):
                    u,v=ox+lx,oz+lz;ex=min(x1,u+15);ez=min(z1,v+15)
                    current=control(phase,k,j)
                    after=[schedule(control(phase,k,j+1))] if j+1<len(strip) else close
                    base=[
                        'execute if entity @a run return run '+schedule(current,20),
                        ow+f'unless loaded {u} {p.base_y} {v} run return run '+schedule(current,5),
                    ]
                    if phase=='preflight':
                        reject=f'run return run function {NS}:{pro}/reject/{k}'
                        # The comparator source is verified entirely empty before matching every
                        # mutable layer against it. No estimated corner-only occupancy checks.
                        commands=[
                            *(ow+f'unless block {xx} {REFERENCE_Y} {zz} minecraft:air {reject}'
                              for xx in range(u,ex+1) for zz in range(v,ez+1)),
                            *(ow+f'unless blocks {u} {h} {v} {ex} {h} {ez} {u} {REFERENCE_Y} {v} all {reject}'
                              for h in range(p.base_y,top+1)),
                        ]
                    elif phase=='verify':
                        h,mat,water=p.terrain[lz][lx]
                        actual=p.overlays.get((lx,h,lz),mat)
                        commands=[] if water is not None or actual.split('[')[0] in ATTACHABLE or actual in AIR else [
                            ow+f'unless block {u} {h} {v} {actual} run scoreboard players add #errors owzm_stage 1']
                    else:
                        raw=ground if phase=='base' else fluids if phase=='water' else [
                            cmd for detail,cmd in overlays if detail==(phase=='detail')]
                        commands=[ow+'run '+translated(cmd,ox,oz) for cmd in raw]
                    fn(current,[*base,*commands,*after])
    fn('load',init)
    for data in files.values():
        for dep in re.findall(r'\bfunction '+NS+r':([a-z0-9_/-]+)',data):
            if dep not in fnset:raise ValueError(f'Undefined compose function {dep}')
    return files


def export(manifest, destination):
    districts=read_manifest(json.loads(manifest.read_text(encoding='utf-8')),manifest.parent)
    files=compile_districts(districts)
    data=report(districts)
    destination.mkdir(parents=True,exist_ok=True)
    with ZipFile(destination/'ORIGINS-District-Composition.zip','w') as z:
        for name,text in sorted(files.items()):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),text.encode(),compress_type=ZIP_DEFLATED,compresslevel=9)
    (destination/'district-composition.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return data

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('manifest',type=Path)
    cli.add_argument('--output-dir',required=True,type=Path)
    args=cli.parse_args()
    summary=export(args.manifest,args.output_dir)
    print(json.dumps(summary,ensure_ascii=False,indent=2))
