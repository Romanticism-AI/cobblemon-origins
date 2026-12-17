"""Canonical continental Reedglass Sluice L3, dry authored rooms and return loop."""
import argparse
import gzip
import json
from math import floor,sin
from pathlib import Path

import continental as geo
import freight_and_outwash as sparse
import fulgar_approach as later
from moraine_seam import cross


ROAD=later.START
CONTACT=(1553,69,672)
JOIN=(1552,69,672)
PORTAL=(1541,69,672)
ROOMS={
 'intake':dict(name='Intake Works',stand=(1534,69,672),purpose='Inspect intake height and the paired measuring sluices.'),
 'diversion':dict(name='Diversion Gallery',stand=(1520,68,667),purpose='Choose a side of the dry settling channel and read its recovered gate.'),
 'relief':dict(name='Relief Chamber',stand=(1500,69,673),purpose='Enter the final pressure vault; the south return stays dry.'),
}
ACTORS={
 'entry':PORTAL,'prepare':(1534,69,672),'test':(1520,68,667),
 'combine':(1509,69,672),'guardian':(1499,69,673),
 'return':(1503,69,681),'restore':(1547,69,672),
}
SILL=((1552,69,672),(1541,69,672),(1534,69,672),(1529,69,672),(1527,68,670),
      (1523,68,668),(1520,68,667),(1517,68,667),(1514,68,670),(1512,69,672),
      (1509,69,672),(1507,69,672),(1499,69,673))
LOWER=((1527,68,670),(1526,68,673),(1525,68,676),(1521,68,678),
       (1516,68,677),(1512,69,674),(1512,69,672))
RETURN=((1499,69,673),(1501,69,678),(1503,69,681),(1505,69,685),(1511,69,687),
        (1525,69,688),(1537,69,688),(1544,69,683),(1547,69,680),(1547,69,672))


def footprint():
    """Shell cells and opened load-bearing floor cells, all authored in global coordinates."""
    floors={}
    def pad(kind,x0,x1,z0,z1,h,fade):
        cx=(x0+x1)*.5;cz=(z0+z1)*.5;rx=(x1-x0)*.5+.65;rz=(z1-z0)*.5+.65
        for z in range(z0,z1+1):
            for x in range(x0,x1+1):
                t=(abs((x-cx)/rx)**fade+abs((z-cz)/rz)**fade)
                if t<=1:floors[x,z]=h,kind
    pad('intake',1527,1539,665,677,69,4)
    pad('west_service',1527,1533,675,680,69,2.2)
    pad('diversion',1512,1527,663,679,68,3.1)
    pad('relief',1493,1507,664,682,69,3.2)
    pad('relief_alcove',1491,1497,667,675,69,3.8)
    for kind,knots,w in (('arrival',SILL,1),('secondary',LOWER,1),('dry_return',RETURN,1)):
        for (x,z),y in cross(knots).items():
            for off in (-w,0,w):
                u,v=x,z+off
                floors[u,v]=(y,kind)
    for (x,z),y in cross(SILL).items():floors[x,z]=(y,'central')
    for (x,z),y in cross(LOWER).items():floors[x,z]=(y,'secondary')
    for (x,z),y in cross(RETURN).items():floors[x,z]=(y,'dry_return')
    return floors



# The sluice still reads like a waterwork with no actual fluid source or
# runtime on. Place furniture inside owned columns and keep each datum, room
# controller support and authored walking line independent of the scenery.
PRESS_BEARINGS=((1495,670),(1495,675))
RETURN_LINE=tuple((x,y,z) for (x,z),y in cross(RETURN).items())
RETURN_STATIONS=tuple(sorted({*range(0,len(RETURN_LINE),6),len(RETURN_LINE)-1}))
DATUM_LAMP=(1551,72,670)
CUES=(
    ('intake crown',(1547.5,70.62,672.5),(1542,72,672)),
    ('measuring rack',(1534.5,70.62,672.5),(1534,71,668)),
    ('settling gallery',(1520.5,69.62,667.5),(1520,69,673)),
    ('relief crown',(1510.5,70.62,672.5),(1508,72,672)),
    ('relief piston',(1499.5,70.62,673.5),(1495,71,675)),
)


def dress(cells,opened):
    owned={(x,z) for x,y,z in cells}
    actors=set(ACTORS.values())|{v['stand'] for v in ROOMS.values()}|{JOIN}
    supports={(x,y-1,z) for x,y,z in actors}
    legal_walk=set().union(*(set((x,y,z) for (x,z),y in cross(k).items()) for k in (SILL,LOWER,RETURN)))
    clearance={(x,y+h,z) for x,y,z in legal_walk|actors for h in (0,1)}
    protected=supports|clearance
    motifs={}
    def stamp(kind,x,y,z,material,ground=False):
        if (x,z) not in owned or (x,y,z) in protected:
            raise ValueError(('Sluice fixture crosses a protected cell',kind,x,y,z))
        if ground and (x,y,z) not in cells:
            raise ValueError(('Sluice inset must replace existing support',kind,x,y,z))
        cells[x,y,z]=material
        motifs.setdefault(kind,{})[x,y,z]=material

    # Flush guide strips and tall ribbed intake / pressure lintels. The entry
    # pulls the eye from exposed road into the shadow of the three-block mouth.
    for x in (1550,1549,1546,1544,1542):
        for z in (671,673):
            stamp('road_inlays',x,68,z,'polished_tuff',ground=True)
    for x in (1541,1507):
        for z in (669,675):
            for y in (69,70,71,72,73):
                stamp('copper_gates',x,y,z,['deepslate_bricks','copper_block','smooth_basalt',
                                            'sea_lantern','deepslate_bricks'][y-69])
        for z in range(670,675):
            stamp('copper_gates',x,73,z,'sea_lantern' if z==672 else 'copper_block' if z in (671,673)
                  else 'deepslate_bricks')
        for z in range(670,675):
            stamp('copper_gates',x,74,z,'copper_block' if z==672 else 'deepslate_bricks')
        # Lower front lamp clears both lintels from the outward approach.
        stamp('copper_gates',x+1,72,672,'sea_lantern')
    # Flood Datum, outside the gate: a surveying bench tied into the exposed
    # north bank. Its short-to-tall buttresses show the rise of the road; the
    # fixed cyan course is the comparison datum, not a second path or control.
    # Highest brass mast and a single bright face read before the uphill turn.
    for x, z, top in ((1552,670,71),(1551,670,72),(1550,670,74),
                      (1549,670,75),(1548,670,73),(1547,670,72),
                      (1551,669,72),(1550,669,74),(1549,669,75),
                      (1548,669,73),(1547,669,72),
                      (1550,668,72),(1549,668,73),(1548,668,72)):
        stamp('flood_datum',x,70,z,'polished_tuff',ground=True)
        for y in range(71,top+1):
            material=('copper_block' if y==top and x in (1549,1550)
                      else 'smooth_basalt' if y==top
                      else 'cyan_terracotta' if y==72 and z==670
                      else 'deepslate_bricks')
            stamp('flood_datum',x,y,z,'sea_lantern' if (x,y,z)==DATUM_LAMP else material)
    for x in (1552,1551,1550,1548,1545):
        stamp('flood_datum_lead',x,68,671,'cyan_terracotta',ground=True)
    # Two intake gauges flank the player stance. The graph of the sill is inset
    # in the walking floor; the props stay out of the actual control footbed.
    for z in (668,676):
        for x in (1533,1534,1535):
            stamp('measure_racks',x,69,z,'polished_tuff')
            stamp('measure_racks',x,70,z,'basalt')
            stamp('measure_racks',x,71,z,'sea_lantern' if x==1534 else 'copper_block')
        stamp('measure_racks',1534,72,z,'smooth_basalt')
    for x,z in ((1532,671),(1532,673),(1534,671),(1534,673),(1536,671),(1536,673)):
        stamp('measure_racks',x,opened[x,z][0]-1,z,'cyan_terracotta',ground=True)
    # A low copper crossbeam spans the dry catch basin. Clay remains visible on
    # either side; the level footpath stays split around the workings.
    for x in range(1518,1523):
        stamp('settling_gate',x,69,673,'sea_lantern' if x==1520 else 'copper_block')
    for x in (1518,1522):
        for y in (66,67,68):
            stamp('settling_gate',x,y,673,'tuff_bricks' if y<68 else 'smooth_basalt')
    for x in (1517,1519,1521,1523):
        stamp('settling_gate',x,66,674,'cyan_terracotta',ground=True)
    # Large pistons sit behind the chamber floor rather than blocking the
    # guardian seat or the return fork. The low copper apron is passable.
    for x,z in PRESS_BEARINGS:
        for y in (69,70,71,72):
            stamp('relief_pistons',x,y,z,['deepslate_bricks','smooth_basalt','sea_lantern','copper_block'][y-69])
    for z in range(670,676):
        stamp('relief_pistons',1495,73,z,'copper_block' if z in (670,675) else 'deepslate_bricks')
    for x in (1496,1497,1498):
        for z in (671,675):
            stamp('relief_apron',x,68,z,'polished_tuff',ground=True)
    # Blue seams point into a discrete return lane. Lighting crosses the path
    # at three blocks high instead of turning navigational fixtures into steps.
    for i,(x,y,z) in enumerate(RETURN_LINE):
        if i>=3 and i%2==0 and (x,y-1,z) not in supports:
            stamp('return_seam',x,y-1,z,'cyan_terracotta',ground=True)
        if i in RETURN_STATIONS:
            stamp('return_lamps',x,y+3,z,'sea_lantern')
    return motifs


def build_details(detail=True):
    old_dry,old_wet,nearby,*_=later.terrain()
    earlier={**old_dry,**nearby}
    reserved={(x,z) for x,y,z in earlier}|{(x,z) for x,y,z in old_wet}
    opened=footprint()
    if reserved&set(opened):
        raise ValueError(('Reedglass floor would replace old road',sorted(reserved&set(opened))[:8]))
    cells={}
    envelope={}
    for (x,z),(h,label) in opened.items():
        for v in range(z-5,z+6):
            for u in range(x-5,min(1552,x+5)+1):
                if (u,v) in reserved:continue
                dx=abs(u-x);dz=abs(v-z)
                if dx+dz>8:continue
                rank=(dx+dz,h)
                if (u,v) not in envelope or rank<envelope[u,v]:envelope[u,v]=rank
    for (x,z),(d,h) in envelope.items():
        is_room=(x,z) in opened
        if is_room:h,label=opened[x,z]
        tall=5 if is_room and label in ('relief','intake','diversion') else 4
        grade=(2 if 1510<x<1538 else 1)+int(sin(x*.49+z*.31)>.2)
        if x>=1540:grade=0
        cap=h+tall+grade-(d//3)
        if x>=1545:cap=h-1 if is_room else h+1
        for y in range(h-5,cap+1):
            if is_room and h<=y<h+tall:continue
            if y==h-1 and is_room:material='polished_tuff' if label in ('dry_return','secondary') else 'stone_bricks'
            elif y==cap:material='tuff' if (x+z)%5 else 'basalt'
            elif d<=1 and y>=h:material='andesite' if (x+z)%4 else 'tuff_bricks'
            else:material='stone'
            cells[x,y,z]=material

    # A retained dry settling channel in the middle bay visually separates the two traverses.
    routes=frozenset({*cross(SILL),*cross(LOWER),*cross(RETURN)})
    for z in range(671,676):
        for x in range(1516,1525):
            if (x,z) not in opened or (x,z) in routes:continue
            h,_=opened[x,z]
            cells.pop((x,h-1,z),None)
            cells[x,h-2,z]='clay'
            if (x+z)%4==0:cells[x,h-1,z]='tuff_bricks'

    # Blue copper is not a player-facing sign: paired mass markers read as waterworks.
    for x,z,lo,hi in [(1541,669,69,73),(1541,675,69,73),(1534,668,69,72),
                      (1534,676,69,72),(1521,664,68,71),(1517,677,68,71),
                      (1507,669,69,73),(1507,675,69,73),(1496,669,69,72)]:
        if (x,z) in routes or (x,z) in reserved:continue
        for y in range(lo,hi):
            cells[x,y,z]='basalt' if y<hi-1 else 'copper_block'
    for x,z in [(1536,666),(1537,676),(1497,676),(1502,666)]:
        if (x,z) in opened and (x,z) not in routes:
            h,_=opened[x,z];cells[x,h,z]='tuff_bricks';cells[x,h+1,z]='copper_block'
    # Readable assembly planes (no doors or invisible triggers).
    for x,zset,h in [(1541,range(669,676),73),(1507,range(669,676),73)]:
        for z in zset:
            if (x,z) in reserved:raise ValueError('Gate overlaps exterior route')
            cells[x,h,z]='tuff_bricks'
    motifs=dress(cells,opened) if detail else {}
    if reserved&{(x,z) for x,y,z in cells}:raise ValueError('Would change approved continental road')
    return earlier,old_wet,cells,opened,motifs


def build():
    """Existing geometry interface used by downstream districts."""
    return build_details()[:4]


def vox_dist(cells,start):
    test={p:('stone' if v not in sparse.SOLIDS and v!='water' else v) for p,v in cells.items()}
    return sparse.vox_walk(test,start)


def verify(raw):
    old,water,new,_,motifs=build_details()
    owner,_=geo.ownership(json.loads(geo.PLAN.read_text()))
    if any(geo.realm_at(owner,x,z)!='zapdos' for x,y,z in new):raise ValueError('Reedglass outside realm ownership')
    all_dry={**old,**new}
    from_road=vox_dist(all_dry,ROAD)
    from_room=vox_dist(all_dry,ACTORS['guardian'])
    wet=vox_dist({**all_dry,**water},ROAD)
    for spot in (CONTACT,JOIN,*ACTORS.values()):
        if spot not in from_road or spot not in from_room or spot not in wet:
            raise ValueError(('Dungeon anchor disconnected',spot))
    for track in (SILL,LOWER,RETURN):
        missing=[(x,y,z) for (x,z),y in cross(track).items() if (x,y,z) not in from_room]
        if missing:raise ValueError(('Exact dry room path broken',missing[:10]))
    # A temporary proof-only occlusion at the encounter door must not trap a player.
    blocked=dict(all_dry)
    for x in range(1507,1510):
        for z in range(668,677):
            for y in range(69,73):blocked[x,y,z]='stone'
    retreat=vox_dist(blocked,ACTORS['guardian'])
    if ROAD not in retreat or ACTORS['return'] not in retreat or PORTAL not in retreat or not all((x,y,z) in retreat for (x,z),y in cross(RETURN).items()):
        raise ValueError('Dry return fails with encounter doorway blocked')
    rays=[]
    for name,obs,target in [('entrance',(1547.5,70.62,672.5),(1541.5,70.7,672.5)),
                            ('gate',(1510.5,70.62,672.5),(1507.5,70.7,672.5))]:
        for i in range(1,100):
            c=tuple(floor(a+(b-a)*i/100) for a,b in zip(obs,target))
            if c in new:raise ValueError(('Doorway not visible at eye level',name,c))
        rays.append(name)
    # Sight checks are made toward the actual decorative lamp, not a point
    # somewhere in the aisle. Skip only that target block itself.
    for name,obs,t in CUES:
        target=tuple(i+.5 for i in t)
        if new.get(t)!='sea_lantern':raise ValueError(('Missing fixed wayfinding marker',name,t))
        for i in range(1,100):
            p=tuple(floor(a+(b-a)*i/100) for a,b in zip(obs,target))
            if p!=t and p in all_dry:raise ValueError(('Hidden wayfinding fixture',name,p))
    sight_solids={**all_dry,**water}
    datum_views={}
    for label,(x,y,z) in (('upper_freight_road',ROAD),('sluice_contact',CONTACT)):
        eye=(x+.5,y+1.62,z+.5)
        target=tuple(k+.5 for k in DATUM_LAMP)
        if new.get(DATUM_LAMP)!='sea_lantern':
            raise ValueError('Flood Datum lacks its fixed survey light')
        for i in range(1,200):
            p=tuple(floor(a+(b-a)*i/200) for a,b in zip(eye,target))
            if p!=DATUM_LAMP and p in sight_solids:
                raise ValueError(('Flood Datum hidden from approach',label,p))
        datum_views[label]=(x,y,z)
    job=sparse.job_for('zapdos','reedglass_l3',new,raw)
    proof=dict(schema='origins.world-zero.canonical-dungeon-terrain.v1',name='Reedglass Sluice',
        realm='zapdos',level=3,status='authored_dry_interior_no_runtime_no_install',
        old_road_anchor=ROAD,existing_road_contact=CONTACT,first_new_foot=JOIN,
        rooms=ROOMS,anchors=ACTORS,gate_planes=dict(intake=[1541,69,672],encounter=[1507,69,672]),
        entrance_faces='east',dry_return_path=[(x,y,z) for (x,z),y in cross(RETURN).items()],
        physical_road_to_entry_steps=from_road[PORTAL],
        physical_road_to_guardian_steps=from_road[ACTORS['guardian']],
        physical_return_road_steps_when_gate_blocked=retreat[ROAD],
        reached_identically_with_prior_water_preview=all(from_road[v]==wet[v] for v in ACTORS.values()),
        verified_eye_rays=rays,visible_markers={name:target for name,_,target in CUES},
        authored_motifs={key:len(v) for key,v in motifs.items()},
        flood_datum=dict(lamp=DATUM_LAMP,observers=datum_views,eye_rays_clear=True,
                         static_geometry_only=True),
        return_lamps=[(x,y+3,z) for i,(x,y,z) in enumerate(RETURN_LINE) if i in RETURN_STATIONS],
        unchanged_previous_road_voxels=len(old),
        previous_water_preview_preserved=len(water),new_voxels=len(new),selected_chunks=len(job['chunks']))
    return job,proof


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mask',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();raw=a.mask.read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    j,r=verify(raw);a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'Reedglass-Sluice-L3-Sparse-Job.json').write_text(json.dumps(j,separators=(',',':'))+'\n')
    (a.out/'Reedglass-Sluice-L3-Proof.json').write_text(json.dumps(r,indent=2)+'\n')
    print({k:v for k,v in r.items() if k!='dry_return_path'})


if __name__=='__main__':main()
