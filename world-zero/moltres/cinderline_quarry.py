"""Cinderline Quarry, contiguous Ashford Moltres extension. Authoring only."""
import argparse
import json
from math import exp, sin
from pathlib import Path
from ashford_descent import generate as ashford
from emberwell import grade

ENTRY=(57,53,288)
ROUTE=((48,246,49),(48,256,49),(45,266,50),(47,275,51),(54,282,52),(57,288,52))
POINTS={'survey_desk':(55,53,294),'fracture':(47,52,305),
        'vent_sightline':(67,54,312),'cold_seam':(53,51,323)}
def architecture(put,top):
    def room(x0,x1,z0,z1,y,h):
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                put(x,y-1,z,'smooth_basalt' if (x+z)%5 else 'tuff_bricks')
                for dy in range(h):put(x,y+dy,z,'air')
                put(x,y+h,z,'basalt')
    room(55,59,289,291,53,4)
    room(51,61,292,299,53,5)
    room(51,59,300,300,52,4)
    room(44,61,301,310,52,6)
    room(60,62,305,309,53,4)
    room(63,71,305,317,54,5)
    room(50,58,311,324,51,5)
    room(51,57,325,328,51,4)
    # Broad ragged skylight made of actual explicitly cleared voxels.
    for x in range(65,70):
        for z in range(311,315):
            if (x,z) in ((65,311),(69,314),(65,314)):continue
            for y in range(58,top(x,z)+1):put(x,y,z,'air')
    # Wall seams and remains of support/haul equipment that never obstruct lane.
    for x,z,y,m in [(44,303,53,'copper_ore'),(44,304,54,'raw_copper_block'),
        (44,306,52,'terracotta'),(51,322,52,'white_terracotta'),(51,324,53,'calcite'),
        (61,295,54,'stripped_spruce_log'),(60,295,55,'chain'),
        (51,298,55,'lantern'),(44,309,55,'lantern'),(61,301,55,'lantern')]:
        put(x,y,z,m)
    for x,z in ((51,325),(57,327),(53,328)):
        put(x,51,z,'cobbled_deepslate')
    return POINTS.copy()

def generate():
    w=ashford();net={};grade(net,ROUTE,2.9)
    for z in range(248,338):
        new=z>=w['depth']
        row=[] if new else w['terrain'][z]
        for x in range(w['width']):
            if not new and (x,z) not in net:continue
            scarp=16*exp(-((x-58)/21)**2-((z-317)/44)**2)
            y=round(48+scarp+1.3*sin(x/7+z/14))
            m='basalt' if scarp>7 else 'terracotta'
            if 44<=x<=71 and 289<=z<=329:
                y=max(y,61)
            if (x,z) in net:y=net[x,z][1];m='tuff_bricks'
            if new:row.append([y,m,None])
            else:row[x]=[y,m,None]
        if new:w['terrain'].append(row)
    blocks={tuple(v[:3]):v[3] for v in w['blocks']}
    architecture(lambda x,y,z,m:blocks.__setitem__((x,y,z),m),lambda x,z:w['terrain'][z][x][0])
    # Exterior recessed opening has a retaining lip, not a frame everywhere.
    for x,z in [(54,287),(60,289),(61,288)]:
        y=w['terrain'][z][x][0]
        if (x,z) not in net:
            blocks[x,y+1,z]='tuff_bricks'
    w['blocks']=[[*p,m] for p,m in sorted(blocks.items())]
    w['depth']=len(w['terrain'])
    w['title']='Emberwell Sanctuary • Cinderline Quarry'
    w['sites']['cinderline_quarry']=dict(name='Cinderline Quarry',x=ENTRY[0],feet_y=ENTRY[1],z=ENTRY[2],radius=5,kind='dungeon')
    w['routes']['Cinderline Approach']=list(ROUTE)
    w['activation_plan']['cinderline_quarry']={'level':3,'status':'not_connected','acts':list(POINTS)}
    return w

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path)
    p.parse_args().output.write_text(json.dumps(generate(),separators=(',',':'))+'\n')
