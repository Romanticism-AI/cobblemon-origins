"""Articuno pre-Moraine L3 snowmelt fan, three meaningful physical beds. OFF."""
from argparse import ArgumentParser
from pathlib import Path
from math import exp,sin
import json
from three_realm_mid_hunt_landforms import export
PARENT='08a47654bb63699debce617d0a4af98f7221d3bc0a919d3f983239a31cf49310'
def height(realm,u,v,tie):
 b=tie[1]-1;c=-3+.12*u+2*sin(u/18)
 return round(b+6.8*exp(-((u-40)/22)**2-((v+22)/12)**2)+5.4*exp(-((u-60)/19)**2-((v-19)/14)**2)-2.7*exp(-((v-c)/6.5)**2-((u-36)/34)**2)+2.1*exp(-((u-22)/14)**2-((v-18)/14)**2))
def soil(realm,u,v,y,H,outer,site):
 depth=H-y;c=-3+.12*u+2*sin(u/18);dist=abs(v-c)
 if depth>=9:return 'stone'
 if depth in (6,7,8):return 'andesite'
 if depth in (3,4,5):return 'packed_ice' if dist<7 else 'tuff'
 if depth:return 'tuff' if dist>4 else 'packed_ice'
 if dist<1.7:return 'packed_ice'
 if dist<4:return 'andesite'
 if outer or abs(v)>23 and H%5<2:return 'andesite' if H%7<4 else 'tuff'
 return 'snow_block' if exp(-((u-35)/27)**2-((v+14)/21)**2)>.33 else 'tuff' if abs(v)<18 else 'andesite'
SITES={'articuno':dict(name='Moraine Snowmelt Fan',corners=((0,2),),oldWorld=(-1791,84,-1092),tieWorld=(-1809,101,-1129),direction=(-1,0),bounds=(-1940,-1680,-1250,-990),
 profile=((-30,10,44),(-24,4,62),(-16,2,70),(-7,1,78),(0,1,79),(8,2,75),(16,4,70),(26,12,56),(31,22,39)),
 beds=(('F028','Swinub',3,25,-14,'snow_block','ice'),('F087','Paras',3,27,16,'tuff','grove'),('F027','Starly',3,64,1,'andesite','perch')),
 trees=((18,23,2),(40,23,3),(53,18,1),(62,-19,3),(45,-22,2)),heightFunction=height,soilFunction=soil,independentRetreats=True,minBedSpacing=24)}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('parent','mask','catalog','out','codec'):p.add_argument(k,type=Path)
 print(json.dumps(export(**vars(p.parse_args()),sites=SITES,parent_pin=PARENT,receipt_key='moraineSnowmeltFan',readme=b'OFF Moraine Snowmelt Fan.\n'),sort_keys=True,indent=2))
