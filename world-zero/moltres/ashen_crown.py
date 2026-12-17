"""Ashen Crown: Moltres capstone and authored 7–10 approach."""
import argparse
import json
from math import exp,hypot,sin
from pathlib import Path
from blackglass_hoist import generate as blackglass
from emberwell import grade

STATIONS={'lookout':(76,68,566),'west_record':(57,67,586),
          'east_record':(99,67,585),'guardian_echo':(77,68,603),'egg':(77,69,617)}
ROUTE=((78,406,54),(84,410,54),(94,416,54),(100,429,55),(103,450,55),
       (106,470,57),(99,490,59),(92,505,60),(97,524,63),(94,538,65),
       (87,550,66),(76,566,67))
WEST=((76,566,67),(68,571,67),(59,576,66),(57,586,66),(62,596,66),(70,601,67),(77,603,67))
EAST=((76,566,67),(84,572,67),(94,575,67),(99,585,66),(94,594,66),(85,602,67),(77,603,67))
ALTAR=((77,603,67),(77,607,67),(77,613,68),(77,617,68))
SHELTER=((92,505,60),(87,506,60),(83,507,60))
ECOLOGY=((94,538,65),(101,538,65),(108,541,64))
GUARDIAN={'display_name':'Calderhorn','species':'Camerupt','family':'F078',
          'wild_only':True,'status':'candidate_echo_only'}

def generate():
    w=blackglass();net={}
    for route in (ROUTE,WEST,EAST,ALTAR,SHELTER,ECOLOGY):grade(net,route,2.6)
    for z in range(408,654):
        append=z>=w['depth']
        row=[] if append else w['terrain'][z]
        for x in range(w['width']):
            if not append and ((x,z) not in net or x<83):continue
            # Open, asymmetric inward basin: northern rupture feeds the
            # western dry chute; the eastern rim preserves thick welded ash.
            r=hypot((x-78)/1.05,(z-596)*1.07)
            wall=18*exp(-((r-33)/8)**2)*(1+.19*sin(x/8+z/16))
            cleft=10*exp(-((x-67)/7)**2-((z-563)/18)**2)
            ridge=7*exp(-((x-98)/31)**2-((z-523)/62)**2)
            y=round(57+wall+ridge-cleft+2*sin(x/14+z/18))
            m='basalt' if wall>6 else 'terracotta'
            if r<18 and z>=579:
                y=min(y,61);m='tuff'
            if (x,z) in net:
                d,y=net[x,z];m='tuff_bricks' if d>1.8 else 'smooth_basalt'
            if append:row.append([y,m,None])
            else:row[x]=[y,m,None]
        if append:w['terrain'].append(row)
    blocks={tuple(v[:3]):v[3] for v in w['blocks']}
    def put(x,y,z,m):blocks[x,y,z]=m
    # Survivor's lean-to is on the climb, not perched directly at the egg.
    for x in range(80,86):
        for z in range(503,510):
            if (x,z) not in net:w['terrain'][z][x]=[60,'tuff',None]
            if (x==80 or z==503) and (x,z) not in net:
                for y in range(61,65):put(x,y,z,'polished_blackstone_bricks')
            if x<=84 and z<=507:put(x,65,z,'polished_blackstone_bricks')
    put(81,64,506,'lantern')
    # Welded volcanic columns; no lava painting on the traversal surface.
    for x,z,n in ((61,542,5),(112,546,5),(104,569,6),(48,585,6),(112,606,8),
                    (65,625,7),(93,627,9),(97,514,4)):
        if (x,z) in net:continue
        for h in range(1,n+1):put(x,w['terrain'][z][x][0]+h,z,'basalt' if h%3 else 'blackstone')
    # Wood remnants and copper markers distinguish who was here, not a
    # second industrial instance. The twin traverse is open above.
    for x,z in [(56,583),(58,585),(97,585),(101,586),(87,552),(65,594)]:
        if (x,z) in net:continue
        y=w['terrain'][z][x][0];put(x,y+1,z,'cut_copper')
    for key,(x,y,z) in STATIONS.items():
        ledge='chiseled_polished_blackstone' if key=='egg' else 'tuff_bricks'
        put(x,y-1,z,ledge)
    # Noninteractive, readable dormant egg-shaped placeholder beside path.
    for x,z,y,m in [(78,617,68,'polished_blackstone'),(79,617,68,'polished_blackstone'),
                     (78,617,69,'yellow_terracotta'),(79,617,69,'yellow_terracotta'),
                     (78,618,69,'yellow_terracotta'),(78,617,70,'orange_stained_glass')]:
        put(x,y,z,m)
    # Deliberately low crescent holding structure: keep the sky and entry
    # axis visible; left remnant wing is broken by long weathering.
    for x,z,h in [(73,619,2),(75,620,3),(77,621,4),(79,620,4),(81,619,4),(82,617,3)]:
        if (x,z) not in net:
            w['terrain'][z][x]=[68,'basalt',None]
            for i in range(1,h+1):put(x,68+i,z,'polished_blackstone_bricks')
    w['blocks']=[[*p,m] for p,m in sorted(blocks.items())]
    w['depth']=len(w['terrain']);w['title']='Emberwell Sanctuary • Ashen Crown'
    for k,n,p,t in [
      ('ashen_crown','Ashen Crown',STATIONS['lookout'],'dungeon'),
      ('lapsed_terrace','Lapsed Terrace',(83,61,507),'service'),
      ('scoria_shelf','Scoria Shelf',(108,65,541),'habitat'),
      ('crown_egg','Crown Eyrie',STATIONS['egg'],'ritual')]:
        x,y,z=p;w['sites'][k]=dict(name=n,x=x,feet_y=y,z=z,radius=5,kind=t)
    for key,route in [('Crown Approach',ROUTE),('West Processional',WEST),('East Processional',EAST),('Crown Eyrie',ALTAR)]:
        w['routes'][key]=list(route)
    w['activation_plan']['ashen_crown']={'level':10,'status':'not_connected','guardian':GUARDIAN,'acts':list(STATIONS)}
    return w

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path)
    p.parse_args().output.write_text(json.dumps(generate(),separators=(',',':'))+'\n')
