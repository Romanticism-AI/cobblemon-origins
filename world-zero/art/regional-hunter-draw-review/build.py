"""Separate original nine-bow pose studies. No carrier migration or selector."""
from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import json,math,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'rootweave-curved-model-review'))
from model import bounds,corners,overlaps
INDEX='9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0'
SOURCES={'regional-tier1-hunter-rogue-models':'e902da1e8dd9395ea19f464171a7e96e4967ec9f576a4333f76e7c0a658c5204','regional-tier1-weapon-models':'970196c0de3ed95036a04d93d5c549994737e5d3e428fe655a355413650146ab','regional-tier2-bow-models':'9d6bf909b1acaeae465e9c2f0cab11f22edbb6b527b68e25ef0f170497ec0c7d','regional-tier3-bow-models':'748ad6a3daff586eb763ec2189bbf83611f9f95ac09a00895d6e5ae670d37c83'}
JOINTS={('Frostpine Winter Bow',45,'outer bend'):(.3,.38),('Frostpine Winter Bow',45,'stepped limb tip'):(.25,.28),('Reedlock Reedbow',45,'reverse shoulder'):(.32,.42),('Fulgar Longbow',45,'outward shoulder'):(.3,.45),('Thunderhead Sky Bow',22.5,'wind-swept shoulder'):(0,.52),('Thunderhead Sky Bow',45,'wind-swept shoulder'):(0,.52)}
STATES=(('rest',0),('half',22.5),('full',45))
def need(x,msg):
 if not x:raise ValueError(msg)
def digest(raw):return sha256(raw).hexdigest()
def validate(parts,pal):
 need(10<=len(parts)<=30 and len({p[0] for p in parts})==len(parts),'named geometry')
 for p in parts:
  a,b=bounds(p);need(p[2] in pal and p[5] in (-45,-22.5,0,22.5,45) and all(-16<x<y<32 for x,y in zip(a,b)),'native extent/angle '+p[0]);need(all(-1<x<19 and 0<y<16 for x,y in corners(p)),'review projection envelope '+p[0])
 seen={0};stack=[0]
 for i in stack:
  for j in range(len(parts)):
   if j not in seen and overlaps(parts[i],parts[j]):seen.add(j);stack.append(j)
 need(len(seen)==len(parts),'disconnected cuboid')
 for i,p in enumerate(parts):
  for q in parts[i+1:]:
   if overlaps(p,q):
    a,b=bounds(p);c,d=bounds(q);need(min(abs(a[2]-c[2]),abs(b[2]-d[2]))>1e-4,'coplanar '+p[0]+' '+q[0])
 return seen

def flex(s,ang):
 if not ang:return deepcopy(s['parts'])
 src=s['parts'];strings=[p for p in src if p[1]=='string'];need(len(strings)==1,'single rest string');st=strings[0];x,_,z=st[3];L=st[4][1]/2
 a=math.radians(ang);ny=L*math.cos(a);dx=L*math.sin(a);out=[]
 for p in deepcopy(src):
  if p[1]=='string':continue
  if p[1] in ('limb','limbs'):
   t=max(0,min(1,(abs(p[3][1]-8)-1.2)/(L-1.2)))
   p[3][0]+=.45*t*t;p[3][1]-=math.copysign((L-ny)*t,p[3][1]-8)
  for (label,angle,fragment),(w,h) in JOINTS.items():
   if s['label']==label and ang==angle and fragment in p[0]:p[4][0]+=w;p[4][1]+=h
  out.append(p)
 for sign in (-1,1):
  out.append(['draw string '+str(sign),'string','string',[x+.45+dx/2,8+sign*ny/2,z],[st[4][0],L+.22,st[4][2]+(.012 if sign>0 else 0)],sign*ang])
 return out

def export(index,out):
 raw=index.read_bytes();need(digest(raw)==INDEX,'exact canonical index');rows={r['identity']:r for r in json.loads(raw)['rows']};out.mkdir(parents=True,exist_ok=False)
 doc={'schema':'origins/regional-hunter-draw-review/1','mounted':False,'nativeClientVerified':False,'carrierMigrationAuthorized':False,'selectorAssigned':False,'arrowProjectileOrTimingAssigned':False,'basicIndexSHA256':INDEX,'sourceGeometry':SOURCES,'models':{}}
 for fi,h in SOURCES.items():
  path=HERE.parent/fi;g=(path/'geometry.json').read_bytes();need(digest(g)==h,'exact resting source '+fi)
  spec=spec_from_file_location('draw_source_'+fi,path/'build.py');m=module_from_spec(spec);spec.loader.exec_module(m);m.validate=validate
  for source in json.loads(g)['models']:
   if source['role']!='Hunter':continue
   ident=source['identity'];r=rows[ident];need(r['label']==source['label'] and r['slot']=='weapon' and r['roleMask']==4,'canonical Hunter identity')
   need(r['nativeCarrierProposal']=='minecraft:heart_of_the_sea','exact neutral carrier; animated bow property cannot activate')
   variants={}
   for state,ang in STATES:
    s=deepcopy(source);s['parts']=flex(source,ang);s['identity']=ident+'_'+state;s['label']=source['label']+' / '+state+' pose study';bb,game,tex=m.build(s)
    slug=s['identity'].split('/')[1];d=out/slug;d.mkdir();(d/(slug+'.bbmodel')).write_text(json.dumps(bb,indent=2)+'\n');(d/(slug+'.json')).write_text(json.dumps(game,indent=2)+'\n');(d/(slug+'.png')).write_bytes(tex)
    variants[state]={'stringAngle':ang,'namedCuboids':len(game['elements']),'files':{f.name:digest(f.read_bytes()) for f in sorted(d.iterdir())},'visualApproval':False}
   doc['models'][ident]={'label':source['label'],'carrier':r['nativeCarrierProposal'],'variants':variants}
 need(len(doc['models'])==9,'all nine canonical Hunter bows');(out/'Review-Only.json').write_text(json.dumps(doc,indent=2)+'\n');return doc
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('index',type=Path);p.add_argument('out',type=Path);a=p.parse_args();print(len(export(a.index,a.out)['models']))
