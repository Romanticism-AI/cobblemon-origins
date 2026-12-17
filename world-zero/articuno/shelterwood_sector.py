"""Shelterwood Basin: v1–3 continuation of the published Stillwing voxel volume."""
import argparse
from collections import deque
from hashlib import sha1,sha256
from io import BytesIO
import json
from math import exp,hypot,sin
from pathlib import Path
from zipfile import ZipFile

SOURCE_REV='0dce4881c65bf26884d81453fa44c2cade646e8f'
SOURCE_ZIP_BLOB='a5c32fbca9646595d0072511ed832edb0d60e22c'
SOURCE_GEOMETRY='07c18142cbb6b71da7c4b95e4d202a904a4e9acea6fdefb40c87f764dbe7fb3e'
WIDTH=320
SEAM=256
DEPTH=432
SPAWN=(158,112,116)
AIRLIKE={'air','fern','short_grass','snow','sugar_cane','reeds'}
PROTECTED={'mouth':(145,385,72),'dungeon':(123,386,167,430,58,77)}
# x,z,support y. Main approach stays on the contour; the wet side route is optional.
CUTS={
 'frostpine_trail':[(93,256,80),(92,266,79),(89,280,78),(92,291,77),
                    (98,300,76),(102,312,75),(109,323,74),(112,337,73),
                    (118,350,72),(124,362,74),(132,371,74),(138,377,73),(141,380,72),(145,385,72)],
 'hollow_loop':[(98,300,76),(106,301,76),(112,304,75),(119,307,75),
                (126,310,75),(129,317,74),(125,324,74),(118,327,74),(110,325,74)],
 'meltwater_spur':[(118,350,72),(130,350,73),(145,343,73),(156,339,72),(167,337,70),(180,337,69)],
}
RIVER=((255,235,66),(278,220,65),(300,212,64),(324,199,63),(345,191,62),
       (369,205,61),(388,220,60),(410,226,60),(431,239,59))
MORAINE=((326,143,73),(346,140,76),(370,143,78),(385,145,84),(403,145,91),(431,157,87))
TREES=[
 (96,269),(100,272),(108,269),(109,277),(103,278),(107,283),(107,289),(111,293),
 (77,275),(74,281),(79,286),(78,295),(85,300),(88,311),(89,317),(79,322),(94,327),
 (107,296),(114,299),(122,298),(126,299),(130,302),(133,310),(132,318),(120,316),
 (136,329),(141,327),(136,337),(142,354),(153,351),(156,357),(157,346),
 (153,302),(159,308),(168,314),(178,319),(178,328),(183,328),(171,308),
 (178,361),(172,367),(169,375),(162,374),(113,358),(107,361),(104,366),(105,374),
 (273,280),(275,287),(270,299),(261,306),(265,312),(268,319),(270,335),
 (260,350),(255,358),(266,364),(273,369),(279,379),(278,388),(282,395),
]
SITES={
 'frostpine_hollow':{'name':'Frostpine Hollow','x':119,'z':307,'feet_y':76,'kind':'hunt','radius':8},
 'meltwater_bank':{'name':'Meltwater Bank','x':180,'z':337,'feet_y':70,'kind':'hunt','radius':4},
 'moraine_intake':{'name':'Moraine Intake','x':145,'z':385,'feet_y':73,'kind':'dungeon','radius':5},
}
FROSTPINE_RETAINED_FOOT_POSITIONS={(112,301),(113,302),(117,303),(118,304),(122,305),(111,306),
                                    (123,306),(116,308),(117,309),(121,310),(122,311)}
NODES=[
 ('frostpine_1',103,278,'Frostpine Timber'),
 ('frostpine_2',107,283,'Frostpine Timber'),
 ('frostpine_3',107,289,'Frostpine Timber'),
]

def audit_source(json_path,zip_path,strict=True):
    src=json_path.read_bytes()
    pack=zip_path.read_bytes()
    blob=sha1(f'blob {len(pack)}\0'.encode()+pack).hexdigest()
    digest=sha256(src).hexdigest()
    if strict and (blob!=SOURCE_ZIP_BLOB or digest!=SOURCE_GEOMETRY):
        raise ValueError('Input must be the published Stillwing archive and matching authored JSON; use --allow-revised-stillwing only for explicitly rebased source.')
    with ZipFile(BytesIO(pack)) as outer:
        meta=json.loads(outer.read('world-zero-export.json'))
        with ZipFile(BytesIO(outer.read('ORIGINS-World-Zero-1.21.1.zip'))) as inner:
            if inner.testzip():raise ValueError('Damaged Stillwing Minecraft datapack')
            assert json.loads(inner.read('pack.mcmeta'))['pack']['pack_format']==48
    base=json.loads(src)
    if meta.get('terrain_columns')!=WIDTH*SEAM or tuple(meta.get('spawn',()))!=SPAWN:
        raise ValueError(('Archive does not describe Stillwing',meta.get('terrain_columns'),meta.get('spawn')))
    provenance={'source_commit':SOURCE_REV if strict else 'revised_source','source_zip_git_blob':blob,
                'source_geometry_sha256':digest,'zip_columns':meta['terrain_columns']}
    return base,provenance

def fade(k):
    k=min(1,max(0,k));return k*k*(3-2*k)

def interp(table,z):
    for a,b in zip(table,table[1:]):
        if z<=b[0]:
            f=(z-a[0])/(b[0]-a[0]);return tuple(u+(v-u)*f for u,v in zip(a[1:],b[1:]))
    return table[-1][1:]

def form(oldedge,x,z):
    cx,fy=interp(RIVER,z);d=abs(x-cx)
    west=x<cx
    bench=fy+2+(18 if west else 16)*fade((d-9)/(93 if west else 54))
    rise=4*exp(-((x-111)/38)**2-((z-299)/27)**2)
    mx,mh=interp(MORAINE,z)
    if west:
        mound=fy+(mh-fy)*exp(-((x-mx)/49)**2)*fade((z-331)/44)
        bench=max(bench+rise,mound)
        bench+=1.2*sin((z+x*.3)*.15)
    else:
        bench+=17*exp(-((x-(291-(z-337)*.16))/31)**2-((z-368)/93)**2)
    mat='grass_block' if west or bench<83 else 'andesite'
    if west and 98<x<145 and 270<z<326:mat='podzol'
    if z>353 and abs(x-mx)<34 and bench>76:mat='andesite' if (int(bench)+x//7-z//9)%4 else 'tuff'
    wet=None
    channel=4.2+1.2*sin((z-255)*.052)
    if d<=channel:
        wet=round(fy)
        bench=wet-1-int(d<channel*.56)
        mat='gravel'
    elif d<channel+11:
        bench=max(fy+1,bench)
        if mat=='grass_block':mat='mud' if d<channel+6 else 'coarse_dirt'
    # A continuous seam uses the old edge as a boundary condition. Only the new
    # volume is generated; old stands, roofs, water and paths are never edited.
    old_y,old_m,old_w=oldedge[x]
    g=fade((z-255)/19)
    y=round(old_y*(1-g)+bench*g)
    if g<.45 and d>channel+2:mat=old_m
    if wet is not None:y=min(y,wet-1)
    if z<=257 and old_w is not None and abs(d)<channel+2:
        wet=round(fy);y=min(y,wet-1);mat='gravel'
    return [max(51,y),mat,wet]

def cells(knots):
    result={}
    for (x,z,y),(X,Z,Y) in zip(knots,knots[1:]):
        steps=max(abs(X-x),abs(Z-z));assert steps
        for t in range(steps+1):
            p=(round(x+(X-x)*t/steps),round(z+(Z-z)*t/steps));h=round(y+(Y-y)*t/steps)
            if result:
                u,v=next(reversed(result))
                if u!=p[0] and v!=p[1]:result[p[0],v]=h
            result[p]=h
    return result

def tree(put,x,y,z,n):
    for h in range(1,n+1):put(x,y+h,z,'spruce_log')
    for h,r in ((max(3,n-3),2),(max(3,n-2),1),(n-1,2),(n,1),(n+1,0)):
        for u in range(-r,r+1):
            for v in range(-r,r+1):
                if abs(u)+abs(v)<=r+1 and (u or v or h>n):
                    put(x+u,y+h,z+v,'spruce_leaves')

def generate(base, dungeon=None, provenance=None):
    if (base['width'],base['depth'])!=(WIDTH,SEAM) or tuple(base['realms']['articuno']['anchor'])!=SPAWN:
        raise ValueError('Expected the authored, integrated Stillwing starting volume only')
    if base['realms']['articuno']['status']!='built':raise ValueError('Cannot attach basin to unbuilt sanctuary')
    basebase=base['base_y']
    ground=base['terrain']+[[form(base['terrain'][-1],x,z) for x in range(WIDTH)] for z in range(SEAM,DEPTH)]
    chosen={}
    routes={k:cells(v) for k,v in CUTS.items()}
    for key,parts in routes.items():
        for (x,z),y in parts.items():
            for u in range(x-5,x+6):
                for v in range(max(SEAM,z-5),z+6):
                    dis=hypot(u-x,v-z)
                    if dis>4.5 or ground[v][u][2] is not None:continue
                    score=dis,y,key
                    if (u,v) not in chosen or score<chosen[u,v]:chosen[u,v]=score
    for (x,z),(d,y,k) in chosen.items():
        h,m,w=ground[z][x]
        if d<=1.7:
            mat='andesite' if z>=373 else 'coarse_dirt' if k=='hollow_loop' else 'gravel'
            ground[z][x]=[y,mat,None]
        else:
            ground[z][x][0]=round(y+(h-y)*fade((d-1.7)/2.8))
    # Ease the short cut at the boundary into its existing low contour. Edit
    # only this side of the seam and end before the authored Frostpine stands.
    for z in range(SEAM,275):
        mids=[(x,y) for (x,v),y in routes['frostpine_trail'].items() if v==z]
        mid,level=mids[len(mids)//2]
        attenuation=fade((275-z)/6)
        for x in range(mid-15,mid+16):
            dis=abs(x-mid)
            orig,mat,wet=ground[z][x]
            if (x,z) in chosen and chosen[x,z][0]<=1.7 or wet is not None:continue
            low=level+max(1,round((dis-1)*.49))
            work=attenuation*fade((15-dis)/7)
            if orig>low:ground[z][x][0]=round(orig*(1-work)+low*work)
    # Uneven western forest-edge pen: slopes are rounded and outside the trail
    # where possible, not circled by temporary fences or new opaque borders.
    for z in range(293,322):
        for x in range(103,137):
            dist=hypot((x-119)/1.28,z-307)
            if dist>14 or (x,z) in FROSTPINE_RETAINED_FOOT_POSITIONS:continue
            if (x,z) in chosen and chosen[x,z][0]<=1.7:continue
            h,m,w=ground[z][x]
            if w is None:
                a=fade((14-dist)/9)
                ground[z][x]=[round(h*(1-a)+(75+sin((x+z)/4)*1.15)*a),m,None]
    for z in range(333,345):
        for x in range(169,187):
            dist=hypot(x-179,z-338)
            if dist>8 or (x,z) in chosen:continue
            h,m,w=ground[z][x]
            if w is None:
                a=fade((8-dist)/4)
                ground[z][x]=[round(h*(1-a)+(69+.6*sin(z*.6))*a),
                              'coarse_dirt' if x<180 else 'mud',None]
    blocks={}
    def put(x,y,z,m):
        if not(0<=x<WIDTH and basebase<=y<186 and SEAM<=z<DEPTH):raise ValueError(('Attempt to edit base or bounds',x,y,z,m))
        blocks[x,y,z]=m
    def top(x,z):return ground[z][x][0]
    for i,(x,z) in enumerate(TREES):
        if (x,z) in chosen or ground[z][x][2] is not None:continue
        tree(put,x,top(x,z),z,4+i%3)
    for z in range(304,371,3):
        cx,_=interp(RIVER,z)
        for u in (-12,-10,-8,7,10):
            x=round(cx+u+sin(z*.4)*2)
            if (x,z) in chosen or ground[z][x][2] is not None:continue
            if ground[z][x][1] in ('mud','coarse_dirt'):
                put(x,top(x,z)+1,z,'reeds')
    # Outer rock mass is backed by the moraine contour. Cut only the entrance;
    # underground continuation begins at z386 and is owned by the dungeon module.
    for z in range(378,386):
        for x in range(133,158):
            r=abs(x-146)
            crest=76+round((z-378)*.55-r*.40+1.4*sin(x*.62+z*.46))
            old=top(x,z)
            if r>=11 or (r>=6 and z<=380):continue
            for y in range(old+1,max(old,crest)+1):
                put(x,y,z,'andesite' if (x+y+z)%7!=0 else 'tuff')
            if crest>old and r in (6,7) and (x+z)%5==0:put(x,crest,z,'packed_ice')
    for z in range(380,386):
        wide=4 if z<=382 else 2
        for x in range(145-wide,146+wide):
            put(x,72,z,'andesite' if x in (143,147) else 'gravel')
            for y in range(73,78):put(x,y,z,'air')
    for (x,z),support in routes['frostpine_trail'].items():
        if 377<=z<=379:
            put(x,support,z,'andesite')
            for y in range(support+1,support+5):put(x,y,z,'air')
    # A rooted stone cap over the first covered cuts. The dungeon overlay owns
    # its original y≤77 roof/air from z386 onward; never write into that band.
    for z in range(386,392):
        for x in range(142,149):
            cap=80+int(144<=x<=147)+int(z in (389,390))
            for y in range(78,cap+1):
                if y>top(x,z):put(x,y,z,'andesite' if (x+y+z)%8 else 'tuff')
    # Bracing is deliberately one recessed frame: load transfers to stone cheeks,
    # not a freestanding gate template copied from a different biome.
    z=384
    for x in (142,148):
        for y in (73,74,75,76):put(x,y,z,'stripped_spruce_log')
    for x in range(142,149):put(x,77,z,'spruce_planks')
    for x,z in ((140,382),(148,380)):
        put(x,73,z,'andesite');put(x,74,z,'lantern')
    # Node coordinates are not invented from name placement. Each is an actual
    # trunk material with an independently sampled playable adjacent approach.
    for key,x,z,name in NODES:
        if (x,z) in chosen:raise ValueError(('Resource collides with trail',key))
        put(x,top(x,z)+1,z,'spruce_log')
    archmeta=dungeon(put,top) if dungeon else {}
    out=dict(base,depth=DEPTH,title='Stillwing Sanctuary & Shelterwood Basin',terrain=ground,
             blocks=[*base['blocks'],*[[x,y,z,m] for (x,y,z),m in sorted(blocks.items())]],
             sites={**base['sites'],**SITES},
             routes={**base['routes'],**{k:[[x,z,y] for (x,z),y in v.items()] for k,v in routes.items()}},
             sector_bbox=[0,SEAM,WIDTH-1,DEPTH-1],base_provenance=provenance or {},
             dungeon_status='authored_volume' if dungeon else 'entrance_geometry_only')
    if archmeta and archmeta.get('sites'):
        for key,site in archmeta['sites'].items():
            if key in out['sites']:raise ValueError(('Existing site overwrite',key))
            out['sites'][key]=site
    out['sector_cameras']=[
        {'label':'Shelterwood Pass','feet':[93,81,256],'toward':[98,82,294]},
        {'label':'Frostpine Hollow','feet':[112,76,304],'toward':[125,77,309]},
        {'label':'Meltwater Bank','feet':[167,71,337],'toward':[196,68,346]},
        {'label':'Moraine Intake - Last Turn','feet':[132,75,371],'toward':[145.5,75.0,385]},
        {'label':'Moraine Intake - Threshold','feet':[145,73,383],'toward':[145.5,74.0,393]},
    ]
    reached=walk(out)
    out['articuno_sector']=build_manifest(out,reached,*map(lambda s:set(s),routes.values()))
    return out

def voxels(d):
    layer={(x,y,z):m for x,y,z,m in d['blocks']}
    def at(x,y,z):
        if not (0<=x<d['width'] and 0<=z<d['depth'] and y>=d['base_y']):return 'air'
        if (x,y,z) in layer:return layer[x,y,z]
        h,m,w=d['terrain'][z][x]
        if y==h:return m
        if y<h:return 'stone'
        return 'water' if w is not None and y<=w else 'air'
    return at,layer

def walk(d):
    at,_=voxels(d)
    def ok(x,y,z):return at(x,y-1,z) not in AIRLIKE|{'water'} and at(x,y,z) in AIRLIKE and at(x,y+1,z) in AIRLIKE
    if not ok(*SPAWN):raise ValueError('Unwalkable Stillwing spawn')
    seen={SPAWN:0};q=deque([SPAWN])
    while q:
        x,y,z=q.popleft()
        for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if not(0<=u<d['width'] and 0<=v<d['depth']):continue
            for h in (y,y-1,y+1):
                key=u,h,v
                if key in seen or not ok(u,h,v):continue
                if h>y and at(x,h+1,z) not in AIRLIKE:continue
                if h<y and at(u,y+1,v) not in AIRLIKE:continue
                seen[key]=seen[x,y,z]+1;q.append(key)
    return seen

def build_manifest(d,reached,*routes):
    at,_=voxels(d); centre=set().union(*routes)
    def away(x,z):return not any((x+u,z+v) in centre for u in (-1,0,1) for v in (-1,0,1))
    def feet(x,z):return d['terrain'][z][x][0]+1
    def passable(x,z):
        y=feet(x,z)
        return at(x,y-1,z) not in AIRLIKE|{'water'} and all(at(x,y+i,z) in AIRLIKE for i in (0,1))
    hunts=[]
    for key,label,level,bbox in [('frostpine_hollow','Frostpine Hollow',1,(111,301,127,313)),
                                  ('meltwater_bank','Meltwater Bank',2,(172,333,185,344))]:
        u,v,U,V=bbox
        places=[[x,feet(x,z),z] for z in range(v,V+1) for x in range(u,U+1)
                if away(x,z) and passable(x,z) and (x,feet(x,z),z) in reached and abs(feet(x,z)-SITES[key]['feet_y'])<=2
                and (x+2*z)%3==0]
        if len(places)<8:raise ValueError(('hunt bench too small',key,len(places)))
        hunts.append(dict(id=key,label=label,level=level,bounds=bbox,cells=places,status='geometry_ready_no_spawns'))
    nodes=[]
    for key,x,z,name in NODES:
        y=feet(x,z)
        assert at(x,y,z)=='spruce_log',(key,x,y,z)
        neighbours=[(u,feet(u,v),v) for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1))
                    if passable(u,v) and abs(feet(u,v)-y)<=1 and (u,feet(u,v),v) in reached]
        if not neighbours:raise ValueError(('no dry player access',key))
        nodes.append(dict(id=key,name=name,block=[x,y,z],use_from=list(neighbours[0]),status='geometry_ready_external_harvest'))
    return dict(name='Shelterwood Basin',levels=[1,2,3],coordinate_order='x,y,z',
                protected_route_width=1,protected_areas=[dict(realm='Articuno',id='stillwing',bbox=[143,96,175,130])],
                hunts=hunts,resources=nodes,entrance=dict(id='moraine_intake',feet=[145,73,385],
                next=[145,73,386],status=d['dungeon_status']))

def load_dungeon(path):
    import importlib.util
    m=importlib.util.spec_from_file_location('moraine_dungeon',path)
    mod=importlib.util.module_from_spec(m);m.loader.exec_module(mod)
    return mod.architecture

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stillwing',type=Path,required=True);p.add_argument('--published-zip',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--dungeon',type=Path)
    p.add_argument('--manifest',type=Path,help='Optional precise hunt/resource/entrance metadata as a small file.')
    p.add_argument('--allow-revised-stillwing',action='store_true')
    a=p.parse_args()
    base,proof=audit_source(a.stillwing,a.published_zip,not a.allow_revised_stillwing)
    data=generate(base,load_dungeon(a.dungeon) if a.dungeon else None,proof)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    if a.manifest:
        a.manifest.parent.mkdir(parents=True,exist_ok=True)
        a.manifest.write_text(json.dumps(data['articuno_sector'],ensure_ascii=False,indent=2)+'\\n',encoding='utf8')
    print(data['title'],len(data['blocks']),[len(h['cells']) for h in data['articuno_sector']['hunts']],data['dungeon_status'])

if __name__=='__main__':main()
