"""The capstone west saddle beyond Hangingwater, without altering earlier levels."""
import argparse
import json
import importlib.util
from math import exp,sin,cos,hypot,ceil,floor
from pathlib import Path
from hashlib import sha256
from shelterwood_sector import walk,voxels,cells,AIRLIKE

WIDTH,SEAM,DEPTH=320,608,800
SPAWN=(158,112,116)
ENTRY=(95,122,744)
FIRST_INSIDE=(94,122,744)
SEAM_START=(180,106,608)
RIVER=((607,286,54),(636,282,54),(662,276,53),(689,271,52),(716,265,51),
       (746,262,51),(773,252,50),(799,254,50))
RIDGE=((607,178,111),(628,161,125),(650,142,139),(670,126,148),
       (689,111,154),(709,98,155),(730,78,148),(750,63,145),(776,60,137),(799,56,129))
TRAILS={
 'frostwake_ascent':[(180,608,105),(177,616,106),(173,626,109),(169,637,112),
                    (164,646,115),(157,652,116),(152,657,117)],
 'northwind_traverse':[(152,657,117),(146,668,119),(138,682,122),(127,698,124),
                       (120,709,124),(114,721,123),(109,730,122),(103,742,121)],
 'leeward_switchback':[(152,657,117),(160,663,114),(164,674,112),(158,687,112),
                      (151,697,113),(140,707,115),(133,718,117),(121,726,119),
                      (114,733,120),(109,738,121),(103,742,121)],
 'whiteout_threshold':[(103,742,121),(100,743,121),(95,744,121)],
}
SITES={
 'frostwake_ascent':{'name':'Frostwake Ascent','x':152,'z':657,'feet_y':118,'kind':'trail','radius':4},
 'northwind_traverse':{'name':'Northwind Traverse','x':127,'z':698,'feet_y':125,'kind':'overlook','radius':4},
 'leeward_switchback':{'name':'Leeward Switchback','x':140,'z':707,'feet_y':116,'kind':'shelter','radius':4},
 'whiteout_roost':{'name':'Whiteout Roost','x':95,'z':744,'feet_y':122,'kind':'dungeon','radius':5},
}
TREES=((190,619),(184,631),(186,641),(181,648),(174,659),(178,665),(169,689),
       (180,700),(181,709),(173,720),(198,666),(196,673),(196,703),(187,719),
       (250,620),(250,630),(239,652),(231,660),(234,681),(224,686))

def fade(a):
    a=max(0,min(1,a));return a*a*(3-2*a)
def linear(knots,z):
    for a,b in zip(knots,knots[1:]):
        if z<=b[0]:
            t=max(0,(z-a[0])/(b[0]-a[0]));return tuple(v+(w-v)*t for v,w in zip(a[1:],b[1:]))
    return knots[-1][1:]

def land(edge,x,z):
    water,fy=linear(RIVER,z);axis,peak=linear(RIDGE,z)
    d=x-water;dx=x-axis
    if d<0:
        incline=max(53,water-axis)
        land=fy+4+(peak-fy-4)*fade((abs(d)-11)/incline)
        land-=13*exp(-((x-(159-(z-675)*.29))/28)**2-((z-688)/59)**2)
    else:
        land=fy+3+(98-fy-3)*fade((d-8)/48)
    land+=8*sin((x+z*.28)*.094)*exp(-((dx+5)/41)**2)+1.2*sin(z*.18-x*.098)
    # Between two broad high spurs lies a U-shaped open-air saddle, not a square stage.
    saddle=fade((29-abs(x-75))/14)*fade((25-abs(z-745))/10)
    land=land*(1-saddle)+(120+2*sin((x+z)*.13))*saddle
    # Actual open-air footprint, plus taper at its natural rock edges. If
    # the raw ridge remained here the shallow trial carve would leave a roof.
    edge_dist=hypot(max(56-x,0,x-75),max(728-z,0,z-760))
    if edge_dist<11:
        drift=fade((11-edge_dist)/11)
        land=land*(1-drift)+min(land,123+2*sin((x-z)*.19))*drift
    y=round(land);mat='grass_block' if y<75 else 'podzol' if y<96 else 'andesite';wet=None
    if y>=119 and (x<155 or z>663):
        mat='snow_block' if abs((x*.33-z*.21+y)%11-4)>2 or dx<-11 else 'andesite'
    if 98<y<120 and x<200 and (y+z//11+x//7)%13 in (0,1):mat='tuff'
    if abs(d)<4.8:
        wet=round(fy);y=min(y,wet-1-int(abs(d)<2));mat='gravel'
    elif abs(d)<10 and y<fy+4:mat='gravel'
    a,m,w=edge[x];f=fade((z-607)/22)
    y=round(a*(1-f)+y*f)
    if f<.4 and wet is None:mat=m
    if z<611 and w is not None and abs(d)<8:wet=round(fy);mat='gravel'
    if wet is not None:y=min(y,wet-1)
    return [max(48,y),mat,wet]

def tree(put,x,y,z,n):
    for j in range(1,n+1):put(x,y+j,z,'spruce_log')
    for h,r in ((max(3,n-3),2),(max(3,n-2),1),(n-1,2),(n,1),(n+1,0)):
        for a in range(-r,r+1):
            for b in range(-r,r+1):
                if abs(a)+abs(b)<=r+1 and (a or b or h>n):
                    put(x+a,y+h,z+b,'spruce_leaves')

def load_dungeon(path):
    if not path:return None
    sp=importlib.util.spec_from_file_location('whiteout_dungeon',path)
    m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
    return m.architecture

def generate(base, dungeon=None):
    if (base['width'],base['depth'])!=(WIDTH,SEAM) or base.get('upper_pass_stage')!='authored_volume':
        raise ValueError('Load the actual connected Hangingwater geometry with Iceglass, not an empty stage')
    if tuple(base['realms']['articuno']['anchor'])!=SPAWN:
        raise ValueError('Not the original Stillwing anchor')
    grid=base['terrain']+[[land(base['terrain'][-1],x,z) for x in range(WIDTH)] for z in range(SEAM,DEPTH)]
    r={k:cells(v) for k,v in TRAILS.items()}
    blend={}
    for key,v in r.items():
        for (x,z),y in v.items():
            for a in range(x-9,x+10):
                for b in range(max(z-9,SEAM),z+10):
                    if a<95 and 723<=b<=765:continue
                    d=hypot(a-x,b-z)
                    if d>8.6 or grid[b][a][2] is not None:continue
                    item=d,y,key
                    if (a,b) not in blend or item<blend[a,b]:blend[a,b]=item
    for (x,z),(d,y,k) in blend.items():
        top,mat,w=grid[z][x]
        if d<1.65:
            grid[z][x]=[y,'andesite' if k in ('northwind_traverse','whiteout_threshold') else 'gravel',None]
        else:grid[z][x][0]=round(y+(top-y)*fade((d-1.65)/6.95))
    blocks={}
    def top(x,z):return grid[z][x][0]
    def put(x,y,z,m):
        if not(0<=x<WIDTH and base['base_y']<=y<186 and SEAM<=z<DEPTH):
            raise ValueError(('out of committed capstone geometry',x,y,z,m))
        blocks[x,y,z]=m
    for i,(x,z) in enumerate(TREES):
        if (x,z) in blend or grid[z][x][2] is not None or top(x,z)>113:continue
        tree(put,x,top(x,z),z,4+i%3)
    # Layered, detached ribs sit on the lee side and block high winds. Distinct
    # rock angles relate to the ridge and leave the slow track legible.
    for x,z,n in ((157,704,5),(154,708,4),(148,715,3),(142,716,5),(135,720,4),(128,737,4),
                  (124,741,5),(115,739,3),(114,736,4),(106,748,4)):
        for u in range(-n,n+1):
            for v in range(-n,n+1):
                if abs(u)+abs(v)>n+1 or (x+u,z+v) in blend:continue
                y=top(x+u,z+v)
                for j in range(1,max(1,n-(abs(u)+abs(v))//2)):
                    put(x+u,y+j,z+v,'tuff' if j==1 else 'andesite')
    # A freestanding shelter at the low contour turn. Orient solid side toward
    # the exposed west rim; east/south remain open. No duplicate dungeon arch.
    for x,z,n in ((137,706,3),(135,710,4),(140,710,4)):
        for j in range(1,n+1):put(x,top(x,z)+j,z,'stone_bricks')
    put(138,117,708,'stripped_spruce_log');put(138,118,708,'lantern')
    # Exposed shelf warning at three real cliff-edge teeth, off the drifted trail.
    for x,z in ((142,677),(135,692),(120,714)):
        if (x,z) in blend:continue
        y=top(x,z);put(x,y+1,z,'andesite');put(x,y+2,z,'cobblestone')
    # Westward throat opens to sky, not a corridor copied from Iceglass.
    for x in range(95,101):
        for z in range(742,747):
            put(x,121,z,'andesite' if z in (742,746) else 'gravel')
            for y in range(122,126):put(x,y,z,'air')
    for z,n in ((740,4),(741,3),(747,4),(748,5)):
        for x in (96,97):
            for j in range(1,n+1):
                put(x,top(x,z)+j,z,'andesite' if j<n else 'snow_block')
    for x,z in ((99,746),(97,741)):
        put(x,121,z,'stone_bricks');put(x,122,z,'stripped_spruce_log');put(x,123,z,'lantern')
    arch=dungeon(put,top) if dungeon else {}
    sites={**base['sites'],**SITES}
    d=dict(base,depth=DEPTH,title='Articuno — Stillwing to Whiteout Roost',terrain=grid,
           blocks=[*base['blocks'],*[[x,y,z,m] for (x,y,z),m in sorted(blocks.items())]],
           sites=sites,routes={**base['routes'],**{k:[[x,z,y] for (x,z),y in v.items()] for k,v in r.items()}},
           whiteout_stage='authored_volume' if dungeon else 'entrance_geometry_only')
    if arch and isinstance(arch.get('sites'),dict):
        for k,v in arch['sites'].items():
            if k in d['sites']:raise ValueError(('duplicate site',k))
            d['sites'][k]=v
    seen=walk(d)
    d['articuno_capstone']=dict(name='Frostwake Ascent',levels=[7,8,9,10],bounds=[0,SEAM,WIDTH-1,DEPTH-1],
        entrance=dict(name='Whiteout Roost',feet=list(ENTRY),next=list(FIRST_INSIDE),inward='west',status=d['whiteout_stage']),
        branches=dict(direct='Northwind Traverse',protected='Leeward Switchback'),
        runtime_status='no_live_encounter_added_by_geometry',reachable_count=len(seen),
        chamber_anchors=arch.get('anchors',{}) if arch else {},
        shelter_pockets=arch.get('pockets',[]) if arch else [])
    d['capstone_cameras']=[
        dict(label='Frostwake Ascent',feet=[173,110,626],toward=[151,124,657]),
        dict(label='Northwind Traverse',feet=[127,125,698],toward=[101,127,744]),
        dict(label='Leeward Switchback',feet=[140,116,707],toward=[126,121,733]),
        dict(label='Whiteout Roost - Approach',feet=[103,122,742],toward=[94,124,744]),
        dict(label='Whiteout Roost - Threshold',feet=list(ENTRY),toward=[75,125,744]),
    ]
    return d

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--hangingwater',required=True,type=Path);a.add_argument('--dungeon',type=Path)
    a.add_argument('--output',required=True,type=Path);a.add_argument('--manifest',type=Path)
    args=a.parse_args();raw=args.hangingwater.read_bytes()
    d=generate(json.loads(raw),load_dungeon(args.dungeon))
    d['articuno_capstone']['input_sha256']=sha256(raw).hexdigest()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    if args.manifest:args.manifest.write_text(json.dumps(d['articuno_capstone'],ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(d['title'],d['whiteout_stage'],d['articuno_capstone']['reachable_count'])

if __name__=='__main__': main()
