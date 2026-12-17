"""Moltres midgame continuation and Blackglass Hoist, local coordinates."""
import argparse
import json
from math import exp,sin
from pathlib import Path
from cinderline_quarry import generate as quarry,ENTRY as QUARRY_ENTRY
from emberwell import grade

ENTRY=(73,55,421)
ROUTE=((57,288,52),(56,283,52),(63,288,53),(76,297,53),(83,322,51),
       (80,344,50),(67,360,51),(60,374,52),(70,390,52),(78,406,54),(73,421,54))
SHELTER=((60,374,52),(55,373,52),(49,372,52))
BASIN=((70,390,52),(76,390,52),(87,386,51),(93,385,51))
CONTROLS={'scale':(73,55,431),'cinder':(62,54,442),'tuff':(83,56,443),'glass':(78,53,454)}
WEIGHTS={'cinder':1,'tuff':2,'glass':3}
TARGET=4

def architecture(put,top):
    def cut(x0,x1,z0,z1,y,h,roof='basalt'):
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                put(x,y-1,z,'polished_blackstone' if (x+z)%4 else 'tuff_bricks')
                for dy in range(h):put(x,y+dy,z,'air')
                put(x,y+h,z,roof)
    cut(71,75,422,427,55,4)
    cut(67,80,428,435,55,5)
    cut(64,69,436,436,54,4)
    cut(59,71,437,447,54,6)
    cut(68,76,448,448,53,4)
    cut(68,82,449,459,53,7)
    cut(77,81,436,436,56,4)
    cut(77,87,437,447,56,6)
    cut(77,81,448,448,55,4)
    cut(77,81,449,449,54,4)
    # Old rope housing, load cradle, kiln side niches and material faces.
    for z in range(429,435):
        for x in (67,80):
            put(x,56,z,'stripped_spruce_log')
            put(x,57,z,'chain')
    for x,z,y,m in [
        (72,432,56,'lightning_rod'),(74,432,55,'tuff_bricks'),
        (61,442,54,'terracotta'),(61,442,55,'terracotta'),(60,442,54,'blackstone'),
        (84,443,56,'tuff'),(84,443,57,'tuff'),(85,444,56,'polished_tuff'),
        (79,454,53,'obsidian'),(79,454,54,'obsidian'),(80,454,55,'crying_obsidian'),
        (66,440,57,'lantern'),(82,444,59,'lantern'),(74,455,56,'lantern')]:
        put(x,y,z,m)
    for x in (69,70,81,82):
        for z in (455,456,457):
            for y in range(59,top(x,z)+1):put(x,y,z,'air')
    return CONTROLS.copy()

def generate():
    w=quarry();net={}
    for r in (ROUTE,SHELTER,BASIN):grade(net,r,2.6)
    for z in range(282,480):
        append=z>=w['depth']
        row=[] if append else w['terrain'][z]
        for x in range(w['width']):
            # Preserve actual old quarry block bounds and original mouth.
            if not append and ((x,z) not in net or (x<=72 and z>=288)):continue
            bank=18*exp(-((x-73)/24)**2-((z-448)/37)**2)
            wash=5*exp(-((x-88-5*sin(z/17))/12)**2)
            y=round(52+bank-wash+1.2*sin(x/8+z/16))
            m='basalt' if bank>5 else 'terracotta'
            if 59<=x<=88 and 422<=z<=460:y=max(y,63)
            if (x,z) in net:y=net[x,z][1];m='tuff_bricks'
            if append:row.append([y,m,None])
            else:row[x]=[y,m,None]
        if append:w['terrain'].append(row)
    blocks={tuple(v[:3]):v[3] for v in w['blocks']}
    def put(x,y,z,m):blocks[x,y,z]=m
    architecture(put,lambda x,z:w['terrain'][z][x][0])
    for x,z,h in ((70,421,7),(76,422,6),(77,423,5)):
        for k in range(1,h+1):put(x,54+k,z,'polished_blackstone')
    for x in range(71,77):put(x,60,422,'stripped_spruce_log')
    for x in range(46,53):
        for z in range(369,376):
            if (x,z) not in net:w['terrain'][z][x]=[52,'tuff',None]
            if (x,z) not in net and (x==46 or z==369):
                for y in (53,54,55):put(x,y,z,'tuff_bricks')
            if x<=50 and z<=372:put(x,56,z,'polished_blackstone')
    put(47,55,371,'lantern')
    # Blackglass is localized where the old hot front meets the dry wash.
    for x,z,h in [(95,385,3),(96,385,4),(96,384,3),(97,384,4),(95,386,2)]:
        y=w['terrain'][z][x][0]
        for k in range(1,h+1):put(x,y+k,z,'obsidian' if k==h else 'basalt')
    for x,z in ((101,388),(90,393),(88,381),(53,385),(60,366)):
        if (x,z) not in net:put(x,w['terrain'][z][x][0]+1,z,'dead_bush')
    w['blocks']=[[*p,m] for p,m in sorted(blocks.items())]
    w['depth']=len(w['terrain']);w['title']='Emberwell Sanctuary • Blackglass Hoist'
    w['routes']['Blackglass Approach']=list(ROUTE)
    w['routes']['Kilnkeeper Shelter']=list(SHELTER)
    w['routes']['Blackglass Wash']=list(BASIN)
    for k,n,p,t in [('blackglass_hoist','Blackglass Hoist',ENTRY,'dungeon'),
            ('kilnkeeper_shelter','Kilnkeeper Shelter',(49,53,372),'service'),
            ('blackglass_wash','Blackglass Wash',(93,52,385),'resource')]:
        x,y,z=p;w['sites'][k]=dict(name=n,x=x,feet_y=y,z=z,radius=5,kind=t)
    w['activation_plan']['blackglass_hoist']={'level':6,'status':'not_connected','acts':list(CONTROLS)}
    return w

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path)
    p.parse_args().output.write_text(json.dumps(generate(),separators=(',',':'))+'\n')
