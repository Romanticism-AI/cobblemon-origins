"""Independent nine-puzzle compatibility audit on exact OFF Stage33 Anvil.
No old source archive digest is replaced or implicitly adopted.
"""
from argparse import ArgumentParser
from collections import deque
import json,sys
from pathlib import Path
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'encounters'),str(ROOT/'continental'),str(ROOT/'platform'),str(ROOT/'encounters/starter')]
from check_stage33_guardian_witnesses import STAGE,GEOMETRY,PACKSET,PREFIX
from verify_stage33_return_geometry import COMPARISON,read_exact,require,digest
from rimecross_valley import floors,distances,neighbors
from build_starter import load_manifest
PUZZLE_GEOMETRY="65063c702beca0b68643caaf1363f657a172b03d975b92ac62aa1c2a65cda872"
import moraine_clarifier as mo
import reedglass_load_trial as re
import reedglass_gangboard as ga
import cinderline_tram_detour as ci
import iceglass_cross_lens as ic
import fulgar_conductor_loop as fu
import blackglass_balance as bl
import whiteout_compass as wh
import thunderhead_shunt as th
import ashen_vows as ash

def assert_equal(actual,expected,label):
    require(actual==expected,f'{label}: {actual!r} != {expected!r}')

def path_matrix(b,pts,more=()):
    f=floors(b);return [tuple(d[q] for q in (*pts,*more)) for d in (distances(b,f,p) for p in pts)]
def moraine(b):
    mo.geometry_ok(b)
    p=[v[0] for v in mo.ST.values()]
    paths=dict(zip(mo.ST,path_matrix(b,p,(mo.RET,)),strict=True))
    assert_equal(paths,{'screen':(0,26,58,32),'basin':(26,0,44,52),'runner':(58,44,0,78)},'Moraine dry controls')
    return {'paths':paths}
def dry_walker(b):
    f=floors(b)
    def walk(start,dy=1):
        require(start[1] in f.get(start[::2],()),'missing supported dry start')
        q=deque([start]);seen={start:0}
        while q:
            a=q.popleft()
            for n in neighbors(b,f,a):
                if dy==0 and n[1]!=a[1] or n in seen:continue
                seen[n]=seen[a]+1;q.append(n)
        return seen
    return walk
def reedglass(b,datum,source):
    solid,air=ga.required();require(all(b.get(k)==v for k,v in solid.items()) and not set(b)&air,'changed gangboard foundations or dry clearance')
    proof=json.loads((source/'reedglass/Reedglass-Sluice-L3-Proof.json').read_bytes())
    job=json.loads((source/'reedglass/Reedglass-Sluice-L3-Sparse-Job.json').read_bytes())
    require(digest((source/'reedglass/Reedglass-Sluice-L3-Proof.json').read_bytes())==ga.PROOF and digest((source/'reedglass/Reedglass-Sluice-L3-Sparse-Job.json').read_bytes())==ga.JOB,'wrong original Reedglass input')
    source_cells={(c['cx']*16+x,y,c['cz']*16+z):m for c in job['chunks'] for x,z,a,d,m in c['columns'] for y in range(a,d+1)}
    footprint={**solid,**{q:'air' for q in air},ga.DATUM_LAMP:'sea_lantern',(1495,71,675):'sea_lantern'}
    for q,m in footprint.items():
        actual=b if q[0]//512==2 else datum
        require(actual.get(q,'air')==m and source_cells.get(q,'air')==m,'changed exact Reedglass footprint/datum')
    signed={(x,y,z) for route in (ga.SILL,ga.LOWER,ga.RETURN) for (x,z),y in ga.cross(route).items()}
    stations={tuple(q) for q in proof['anchors'].values()}
    reserved={q for lane in ga.LANES.values() for q in lane['plates']}
    require(len(reserved)==5 and not {(x,z) for x,_,z in reserved}&{(x,z) for x,_,z in signed|stations},'gangboards overlap signed route or station')
    f=floors(b);anchor=tuple(proof['anchors']['prepare']);base=dry_walker(b)
    require(signed|stations<=set(base(anchor)),'changed fixed dry paths')
    assert_equal(distances(b,f,tuple(proof['anchors']['combine']))[re.RETURN],15,'Reedglass independent return')
    tracks={};results={};scopes={};eye=(ga.WINCH[0]+.5,ga.WINCH[1]+1.62,ga.WINCH[2]+.5)
    for key,lane in ga.LANES.items():
        a,end=lane['landings'];deck=tuple((x,y+1,z) for x,y,z in lane['plates']);track=(a,*deck,end)
        require(all(abs(u[2]-v[2])==1 and u[:2]==v[:2] for u,v in zip(track,track[1:])),'changed level deck')
        w=b|{p:ga.PLANK for p in lane['plates']};wf=floors(w);walk=dry_walker(w)
        require(signed|stations<=set(walk(anchor)),'board blocks ordinary survey route')
        d=distances(w,wf,a);assert_equal(d[end],len(deck)+1,'Reedglass actual level crossing')
        catch=distances(b,f,a);require(all((x,67,z) in catch for x,_,z in deck),'dry catch inaccessible')
        tracks[key]=track;results[key]=(d[end],catch[end],distances(w,wf,end)[ga.WINCH])
        barrier=w|{(x,y,z):'stone' for x in range(1507,1510) for z in range(668,677) for y in range(69,73)}
        escape=dry_walker(barrier)(tuple(proof['anchors']['guardian']))
        require(tuple(proof['anchors']['entry']) in escape and tuple(proof['anchors']['return']) in escape,'sealed pressure-vault route changed')
        low=ga.LANES['west' if key=='east' else 'east'];options={}
        for other in (lane,low):
            lo,hi=other['landings'];historic=base(lo,0).get(hi);live=walk(lo,0).get(hi)
            options['active' if other is lane else 'idle']={'landings':other['landings'],'level_detour_before':historic,'level_path_in_mode':live}
            if other is lane:require(live==len(other['plates'])+1 and (historic is None or historic>live),'no distinct mechanical bridge')
            else:require(all(lo in walk(q) and hi in walk(q) for q in other['plates']),'idle dry catch stranded')
        visible=[q for q in lane['plates'] if ga.ray(w,eye,q)==q];require(visible,'winch lacks visible consequence')
        scopes[key]={'active_board':lane['plates'],'first_hit_board_from_winch':visible,'options':options,'all_signed_routes_preserved':True,'dry_pressure_return_with_plane_blocked_steps':escape[tuple(proof['anchors']['entry'])]}
    require(b.get((re.TEST[0],re.TEST[1]-1,re.TEST[2]))=='stone_bricks','changed test footing')
    return {'tracks':tracks,'crossings':results,'gangboardStates':scopes,'verifiedFootprint':len(footprint),'mutatedAirCells':sorted(reserved),'guardian':proof['anchors']['guardian']}
def cinderline(b,source):
    proof=json.loads((source/'cinderline/Cinderline-Quarry-L3-Proof.json').read_bytes())
    require(b.get(ci.BLOCK)=='basalt' and b.get((ci.BLOCK[0],94,ci.BLOCK[2]))=='basalt' and ci.first_hit(b,ci.PADS['read'],ci.BLOCK)==ci.BLOCK,'actual basalt tram obstruction changed')
    for k,(x,y,z) in ci.PADS.items():
        require(b.get((x,y-1,z))=='polished_tuff' and all((x,y+i,z) not in b for i in range(3)),f'tram pad {k} changed')
        if k in ('finish','wrong'):require(b.get((x,99,z))=='sea_lantern' and (x,99,z,'sea_lantern') in map(tuple,proof['fixtures']['tram_gantry']),'changed signed gantry lamp')
    f=floors(b);p=tuple(ci.PADS[k] for k in ('read','near','far','finish'));d=[distances(b,f,k) for k in p]
    paths=[d[i][p[i+1]] for i in range(3)];assert_equal(paths,[2,5,5],'split tram detour')
    require(all(d[i+1][p[i]]==paths[i] for i in range(3)) and d[-1][ci.TEST]==8 and all(x in d[-1] for x in ci.EXITS),'changed tram return')
    return {'paths':paths,'sourceFirstHit':ci.BLOCK}
def iceglass(b):
    ic.material_ok(b);f=floors(b);paths={}
    for k,p in ic.SIG.items():
        d=distances(b,f,p);paths[k]=[d[ic.SIG['east' if k=='west' else 'west']],d[ic.TEST],d[ic.RETREAT]]
    assert_equal(paths,{'west':[22,11,40],'east':[22,11,40]},'iceglass distinct lens and return')
    return {'paths':paths}
def fulgar(b,source):
    j=json.loads((source/'fulgar/Fulgar-Runworks-L6-Proof.json').read_bytes());planned={k:tuple(map(tuple,j['catwalks'][v])) for k,v in fu.BR.items()}
    for a in planned.values():require(a[0]==fu.BEGIN and a[-1]==fu.END,'changed signed fulgar endpoints')
    closed=b|{(2396,y,z):'stone' for y in range(113,117) for z in range(226,229)};f=floors(closed)
    def shortest(a,z,sign):
        q=deque([a]);used={a:None}
        while q:
            here=q.popleft()
            if here==z:
                out=[]
                while here is not None:out.append(here);here=used[here]
                return tuple(reversed(out))
            for pos in sorted(neighbors(closed,f,here)):
                if pos in used or sign*(pos[2]-227)<0 or not 2384<=pos[0]<=2417 or sign<0 and pos[1]<113 or sign>0 and pos[1]>115:continue
                used[pos]=here;q.append(pos)
        raise ValueError('closed-freight branch inaccessible')
    tracks={};supports={}
    for k,story in planned.items():
        sign=-1 if k=='high' else 1;track=[]
        for a,z in zip(story,story[1:]):
            sec=shortest(a,z,sign);require(shortest(z,a,sign)[0]==z,'nonreciprocal fulgar branch')
            track.extend(sec if not track else sec[1:])
        for x,y,z in story:
            require((x,y,z) not in b and (x,y+1,z) not in b and (x,y-1,z) in b,'changed fulgar signed sample')
            supports[(x,y,z)]=b[(x,y-1,z)]
        tracks[k]=tuple(track)
    require(len(set(tracks['high'])&set(tracks['low']))<13,'fulgar branches collapse into ordinary freight')
    sealed=b|{(2418,y,z):'stone' for y in range(113,117) for z in range(224,231)};d=distances(sealed,floors(sealed),fu.END);require(fu.EXIT in d,'fulgar final gate blocks independent return')
    return {'planned':planned,'tracks':tracks,'supports':[[*p,m] for p,m in sorted(supports.items())],'returnEdges':d[fu.EXIT]}
def blackglass(b,source):
    base=bl.verify(source/'blackglass/Blackglass-Hoist-L6-Sparse-Job.json',source/'blackglass/Blackglass-Hoist-L6-Proof.json')
    basis={k:p for k,(p,_,_,_) in bl.STANDS.items()};target=(-1175,101,2071)
    expected={p:m for p,m,_,_ in bl.STANDS.values()}|{bl.BASKET:'obsidian',**{p:'blackstone' for p,_ in bl.BRAKES.values()}}
    for (x,y,z),m in expected.items():require(b.get((x,y-1,z))==m and all((x,y+h,z) not in b for h in range(3)),'blackglass shared brake contact changed')
    chain=[basis['inspect'],basis['glass'],basis['tuff'],basis['clinker'],bl.BASKET,*(p for p,_ in bl.BRAKES.values()),basis['weigh'],target]
    paths=[list(t) for t in path_matrix(b,chain)]
    shared={'poses':{**basis,'basket':bl.BASKET,'eastBrake':bl.BRAKES[1][0],'southBrake':bl.BRAKES[2][0],'return':target},
        'dryReciprocalEdges':paths,'worldWrites':False,'reward':False,'active':False}
    return {'base':base,'shared':shared}
def whiteout(b):
    wh.floor_ok(b);pts=[q for q,_ in wh.PADS.values()]
    paths=dict(zip(wh.PADS,path_matrix(b,pts,(wh.ROOM,wh.RETURN)),strict=True))
    assert_equal(paths,{'drive':(0,10,9,5,13,45,140),'trim':(10,0,9,15,13,55,150),'crown':(9,9,0,6,4,48,143),'north':(5,15,6,0,10,42,137),'east':(13,13,4,10,0,52,147)},'whiteout compass approach and return')
    return {'paths':paths}
def thunderhead(b):
    th.pad_ok(b);pts=[q for q,_,_ in th.PADS.values()]
    paths=dict(zip(th.PADS,path_matrix(b,pts,(th.EX,)),strict=True))
    assert_equal(paths,{'chart':(0,18,19,21,40),'vane':(18,0,17,15,34),'lee':(19,17,0,14,21),'array':(21,15,14,0,19)},'thunderhead independent feeds')
    return {'paths':paths}
def ashencrown(b):
    ash.geometry(b);pts=[q for q,_,_ in ash.PADS.values()]
    paths=tuple(path_matrix(b,pts,(ash.PLAZA,ash.RETURN)))
    assert_equal(paths,((0,43,74,76,77,76,59),(43,0,35,37,38,37,90),(74,35,0,4,5,4,121),(76,37,4,0,3,6,123),(77,38,5,3,0,3,124)),'ashen three vows')
    return {'paths':paths}

def audit(archive,source):
    pin=digest(archive.read_bytes());require(pin in (STAGE,GEOMETRY),'exact Stage33 archive required')
    prefix=PREFIX if pin==STAGE else ''
    comparison=Path(__file__).with_name('stage33-guardian-witness-comparison.json').read_bytes();require(digest(comparison)==COMPARISON,'wrong preserved region inventory')
    regions=json.loads(comparison)['stageRegions'];manifest=source/'Starter-Placement-Manifest.json';rooms=load_manifest(manifest)
    plans=(('moraine',(-4,-3)),('reedglass',(2,1),(3,1)),('cinderline',(-4,2)),('iceglass',(-3,-4)),('fulgar',(4,0)),('blackglass',(-3,3),(-3,4)),('whiteout',(-2,-5)),('thunderhead',(3,-2)),('ashencrown',(0,4)))
    rows=[]
    with ZipFile(archive) as z:
        require(len(z.namelist())==len(set(z.namelist())),'duplicate archive member')
        for site,*rcs in plans:
            pins={}
            def load(rc):
                name=f'region/r.{rc[0]}.{rc[1]}.mca';raw=z.read(prefix+name);require(digest(raw)==regions[name],'changed actual puzzle region '+name);pins[name]=regions[name]
                return read_exact(raw,rc)
            try:
                b=load(rcs[0])
                if site=='blackglass':
                    b={q:m for q,m in b.items() if -1264<=q[0]<-1120 and 1952<=q[2]<2112 and 75<=q[1]<=118}
                    extra=load(rcs[1]);b.update({q:m for q,m in extra.items() if -1264<=q[0]<-1120 and 1952<=q[2]<2112 and 75<=q[1]<=118});del extra
                if site=='reedglass':
                    b={q:m for q,m in b.items() if 1460<=q[0]<1580 and 640<=q[2]<710 and 50<=q[1]<=100}
                    extra=load(rcs[1]);datum={q:m for q,m in extra.items() if 1460<=q[0]<1580 and 640<=q[2]<710 and 50<=q[1]<=100};del extra
                    b.update(datum)
                room=rooms[site]
                for k,p in room['anchors'].items():
                    x,y,w=p
                    require(b.get((x,y-1,w))==room['supports'][k] and (x,y,w) not in b and (x,y+1,w) not in b,'changed canonical '+site+' station '+k)
                fn=globals()[site]
                if site=='reedglass':result=fn(b,datum,source);del datum
                else:result=fn(b,source) if site in ('cinderline','fulgar','blackglass') else fn(b)
                rows.append(dict(site=site,status='compatible',regions=pins,details=result))
                del b
            except (ValueError,KeyError) as e:
                rows.append(dict(site=site,status='held',regions=pins,reason=str(e)))
    return dict(schema='origins/stage33-nine-puzzles-geometry-compatibility/1',stageArchiveSha256=STAGE,mapGeometrySha256=GEOMETRY,stagePacksetSha256=PACKSET,
        canonicalSourceManifestSha256=digest(manifest.read_bytes()),rows=rows,allNineCompatible=all(x['status']=='compatible' for x in rows),approval=False,nativeMounted=False,activation=False)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('dungeons',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    result=audit(a.archive,a.dungeons);data=json.dumps(result,sort_keys=True,separators=(',',':')).encode()+b'\n'
    require(result['allNineCompatible'] and digest(data)==PUZZLE_GEOMETRY,'Stage33 puzzle proof changed or incompatible')
    with a.out.open('xb') as f:f.write(data)
    print(digest(data));print([(x['site'],x['status'],x.get('reason')) for x in result['rows']])
