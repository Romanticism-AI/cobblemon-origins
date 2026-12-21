"""Pure geometric target for a possible visual node shell; no native display transforms or collision assumptions."""
from pathlib import Path
from argparse import ArgumentParser
from itertools import product
import json,math
from contracts import contracts,require
from export_review import SOURCE_SHA,digest
# Local +Z artwork plane is mapped to the exact host-to-feet cardinal work face.
BASIS={
 'south':((1,0,0),(0,1,0),(0,0,1)),
 'east':((0,0,-1),(0,1,0),(1,0,0)),
 'north':((-1,0,0),(0,1,0),(0,0,-1)),
 'west':((0,0,1),(0,1,0),(-1,0,0))
}
SCALE=1.008
def rotate_xy(pos,origin,angle):
 x,y,z=pos;ox,oy,_=origin;c=math.cos(math.radians(angle));s=math.sin(math.radians(angle))
 return ox+(x-ox)*c-(y-oy)*s,oy+(x-ox)*s+(y-oy)*c,z
def vertices(part):
 for xyz in product(*zip(part['from'],part['to'])):yield rotate_xy(xyz,part['origin'],part['angle'])
def world(pos,host,basis):
 # This is a mathematical local/model coordinate mapping, not a Minecraft ItemDisplay command.
 q=[(a-8)*SCALE/16 for a in pos]
 return tuple(host[k]+.5+sum(q[i]*basis[i][k] for i in range(3)) for k in range(3))
def extent(points):return [[round(min(p[k] for p in points),7),round(max(p[k] for p in points),7)] for k in range(3)]
def evaluate(source):
 require(digest(source)==SOURCE_SHA,'exact shell art source')
 v=json.loads(source.read_text());require(v['unbound'] is True,'unbound source')
 c=contracts();records=[]
 for s in v['studies']:
    key=s['key']
    for anchor in c[key]['anchors']:
      host=anchor['host'];feet=anchor['feet'];face=anchor['workFace'];basis=BASIS[face]
      require(tuple(feet[k]-host[k] for k in range(3))==basis[2],'canonical work face direction mismatch')
      body={'from':[0,0,0],'to':[16,16,16],'angle':0,'origin':[8,8,8]}
      coverage=extent([world(p,host,basis) for p in vertices(body)])
      require(all(abs(lo-(h-.004))<1e-6 and abs(hi-(h+1.004))<1e-6 for h,(lo,hi) in zip(host,coverage)),'visual mathematical shell does not enclose host cube')
      states=[]
      for name in ('available','recovering'):
        parts=[body]+s['states'][name]['relief'];points=[world(p,host,basis) for q in parts for p in vertices(q)]
        e=extent(points);axis=next(k for k,x in enumerate(basis[2]) if x!=0);sign=basis[2][axis]
        front=e[axis][1] if sign>0 else e[axis][0];stance_center=feet[axis]+.5
        gap=abs(stance_center-front)
        require(gap>.43 and all(lo>=h-.07 and hi<=h+1.07 for h,(lo,hi) in zip(host,e)),'visual geometry exceeds bounded shell target')
        states.append({'state':name,'mathematicalVisualBounds':e,'minimumAxialDistanceToAdjacentStanceCenter':round(gap,7)})
      records.append({'key':key,'site':anchor['label'],'host':list(host),'feet':list(feet),'workFace':face,'positiveArtworkZ':list(basis[2]),'basisMatrixColumns':[list(a) for a in basis],
          'hostCubeUnitBounds':[[h,h+1] for h in host],'targetBodyBounds':coverage,'bodyMarginPerFace':.004,'states':states})
 return {'reviewOnly':True,'hostBlockChanged':False,'collisionChanged':False,'nativeDisplayTransformProved':False,'nativeClientObserved':False,'activeSelectorAssigned':False,
 'mathematicalUniformScale':SCALE,'scope':'A standalone local model math target around exact host center. No actual renderer transform, world display entity, occlusion, collision, reach, line-of-sight, or item selectors tested. Distances are to mathematical stance centers, not a player hitbox.','items':records}
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();a.out.write_text(json.dumps(evaluate(a.source),indent=2)+'\n')
