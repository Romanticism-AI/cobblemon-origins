"""Ashford Descent: contiguous Emberwell walkable extension, inactive markers."""
import argparse
import copy
import json
from math import exp, sin
from pathlib import Path
from emberwell import generate as emberwell, grade

ROUTE=((120,130,60),(121,143,59),(118,158,57),(105,172,56),
       (88,181,54),(75,197,51),(64,216,50),(53,231,50),(48,246,49))
VEIN=((88,181,54),(88,186,54),(97,194,53),(105,195,53))
HUNT=((64,216,50),(78,218,50),(91,216,50))
DRAIN=((53,231,50),(64,239,49),(75,239,49))

def generate():
    w=copy.deepcopy(emberwell())
    net={}
    for route in (ROUTE,VEIN,HUNT,DRAIN):grade(net,route,2.8)
    for z in range(131,256):
        if z>=w['depth']:w['terrain'].append([])
        row=w['terrain'][z]
        for x in range(w['width']):
            center=122-(z-144)*.70+9*sin((z-144)/20)
            shoulder=9*exp(-((x-center-14)/7)**2)+12*exp(-((x-center+19)/11)**2)
            y=round(max(49,59-.11*(z-144))+shoulder+1.8*sin(x/9-z/21))
            m='basalt' if shoulder>5 else 'terracotta'
            wet=None
            # Narrow outwash depression with soft dry benches, not lava.
            if z>222 and 70<x<96:
                y=round(48-3*exp(-((x-82)/6)**2))+int(sin(z/12))
                if y<47:wet=47
                m='gravel'
            if (x,z) in net:
                d,y=net[x,z];m='tuff' if d>2 else 'smooth_basalt';wet=None
            elif z<144:continue
            if z<144:row[x]=[y,m,wet]
            else:row.append([y,m,wet])
    blocks={tuple(p[:3]):p[3] for p in w['blocks']}
    def put(x,y,z,m): blocks[x,y,z]=m
    # Weathered retaining wall at outer bend; not a gate.
    for x,z in [(113,160),(114,159),(115,158),(116,157),(117,157)]:
        if (x,z) not in net:
            y=w['terrain'][z][x][0]
            put(x,y+1,z,'tuff')
    # Exposed ore seam should read as geology, not standalone ore rewards.
    for x,z,h in [(107,194,4),(107,195,5),(108,196,5),(109,195,4),(108,193,3)]:
        y=w['terrain'][z][x][0]
        for dy in range(1,h+1):put(x,y+dy,z,'basalt')
    for x,z,dy in [(107,194,1),(107,195,2),(108,193,2)]:
        y=w['terrain'][z][x][0];put(x,y+dy,z,'copper_ore')
    # Habitat signals, not runtime entities. Bench separated from main trail.
    for x,z in [(91,214),(94,215),(91,218),(73,239),(86,230),(88,236),(92,244)]:
        if (x,z) not in net:
            y,m,wet=w['terrain'][z][x]
            if wet is None:put(x,y+1,z,'dead_bush')
    w['blocks']=[[x,y,z,m] for (x,y,z),m in sorted(blocks.items())]
    w['depth']=len(w['terrain'])
    w['title']='Emberwell Sanctuary and Ashford Descent'
    for key,name,route,kind in [
        ('blackglass_cut','Blackglass Cut',VEIN,'resource'),
        ('cinder_bench','Cinder Bench',HUNT,'hunt'),
        ('rainwash_basin','Rainwash Basin',DRAIN,'habitat'),
        ('ashford_exit','Ashford Trail',ROUTE,'route')]:
        x,z,y=route[-1]
        w['sites'][key]=dict(name=name,x=x,z=z,feet_y=y+1,kind=kind,radius=6)
    for label,route in [('Ashford Descent',ROUTE),('Blackglass Cut',VEIN),('Cinder Bench',HUNT),('Rainwash Basin',DRAIN)]:
        w['routes'][label]=list(route)
    w['activation_plan']={
        'blackglass_cut':{'profession':'Miner','tier':1,'material':'Copper','runtime':'not_connected'},
        'cinder_bench':{'species':'Numel','registry':'F078','level_range':[2,3],'runtime':'not_connected'},
        'rainwash_basin':{'species':'Sandshrew','registry':'F083','level_range':[1,2],'runtime':'not_connected'}}
    return w

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    p.parse_args().output.write_text(json.dumps(generate(),separators=(',',':'))+'\n')

