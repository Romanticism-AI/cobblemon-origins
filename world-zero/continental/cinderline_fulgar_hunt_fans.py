"""Two actual broad multi-bed hunt fans on narrow Cinderline and Fulgar territory."""
from argparse import ArgumentParser
from pathlib import Path
from math import exp,sin
import json
from three_realm_mid_hunt_landforms import export
PARENT='4518276a81a15d1e2618e22c081e871df8308c04a77d02eef5c419d86f4c819d'
def height(realm,u,v,tie):
 b=tie[1]-1
 # Cinderline old ash-cut fan vs Fulgar wind-sheltered wet-clay basin.
 # Unequal flanking masses and a curved continuous low channel.
 if realm=='moltres':
  c=-4+.13*u+3*sin(u/17)
  return round(b+8.5*exp(-((u-41)/21)**2-((v+22)/12)**2)+6.3*exp(-((u-63)/20)**2-((v-21)/13)**2)-2.8*exp(-((v-c)/6.5)**2-((u-38)/34)**2)+1.7*exp(-((u-19)/10)**2-((v-16)/9)**2))
 c=-8+.20*u+3*sin(u/20)
 return round(b+7.4*exp(-((u-49)/23)**2-((v+21)/14)**2)+7.0*exp(-((u-63)/20)**2-((v-19)/14)**2)-3.1*exp(-((v-c)/7)**2-((u-35)/28)**2)+2.3*exp(-((u-19)/13)**2-((v-15)/12)**2))
def soil(realm,u,v,y,H,outer,site):
 depth=H-y
 if realm=='moltres':
  c=-4+.13*u+3*sin(u/17);d=abs(v-c)
  if depth>=9:return 'basalt'
  if depth in (6,7,8):return 'andesite'
  if depth in (3,4,5):return 'terracotta' if d<10 else 'blackstone'
  if depth:return 'blackstone' if abs(v)>17 else 'smooth_basalt' if d<4 else 'andesite'
  if d<2.2:return 'terracotta'
  if d<5:return 'smooth_basalt'
  if abs(v)>19 or outer:return 'basalt' if H%7<4 else 'blackstone'
  return 'andesite' if exp(-((u-25)/18)**2-((v-14)/14)**2)>.38 else 'tuff'
 c=-8+.20*u+3*sin(u/20);d=abs(v-c)
 if depth>=9:return 'basalt'
 if depth in (6,7,8):return 'andesite'
 if depth in (3,4,5):return 'clay' if d<7 else 'tuff'
 if depth:return 'tuff' if abs(v)<17 else 'andesite'
 if d<2.3:return 'clay'
 if d<4:return 'tuff'
 if outer or abs(v)>22 and H%5<2:return 'basalt' if H%6<3 else 'andesite'
 return 'moss_block' if exp(-((u-29)/26)**2-((v-15)/19)**2)>.35 or exp(-((u-56)/23)**2-((v+15)/15)**2)>.40 else 'andesite'
SITES={
'moltres':dict(name='Cinderline West Ash Fan',corners=((0,2),),oldWorld=(-1755,96,1249),tieWorld=(-1825,85,1221),direction=(-1,0),bounds=(-1955,-1680,1090,1345),
 profile=((-31,9,38),(-26,4,64),(-18,2,75),(-8,1,77),(0,1,78),(8,2,75),(18,5,70),(27,13,57),(32,25,42)),
 beds=(('F078','Numel',3,23,-16,'terracotta','mineral'),('F070','Ekans',3,27,17,'blackstone','rock'),('F065','Charmander',4,59,-15,'smooth_basalt','rock'),('F084','Torchic',3,60,16,'andesite','glade')),
 trees=(),heightFunction=height,soilFunction=soil,independentRetreats=True,minBedSpacing=24),
'zapdos':dict(name='Fulgar Leeward Basin',oldWorld=(2381,113,227),tieWorld=(2323,97,252),direction=(-1,0),bounds=(2200,2450,120,375),
 profile=((-32,12,42),(-25,4,64),(-16,2,73),(-8,1,77),(0,1,79),(9,2,75),(18,5,76),(24,9,73),(27,12,67),(32,23,46)),
 beds=(('F051','Riolu',6,23,-15,'andesite','rock'),('F039','Croagunk',7,28,17,'clay','glade'),('F056','Shinx',7,60,-15,'moss_block','meadow'),('F048','Mareep',6,60,16,'moss_block','meadow')),
 trees=((17,-24,2),(33,-24,3),(47,-24,1),(67,3,3),(39,23,1),(51,25,3)),heightFunction=height,soilFunction=soil,independentRetreats=True,minBedSpacing=24),
}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','catalog','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args()),sites=SITES,parent_pin=PARENT,receipt_key='cinderlineFulgarHuntFans',readme=b'OFF Cinderline and Fulgar hunt fans.\n'),sort_keys=True,indent=2))
