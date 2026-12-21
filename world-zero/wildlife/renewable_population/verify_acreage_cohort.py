"""Independent exact c2cf cohort: prove every prior protected native site and 12 new authored beds."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from argparse import ArgumentParser
from math import dist
import json,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/p) for p in ('platform','continental','moltres','wildlife','qa')]
from verify_signed_population_late_commercial_map import roster,geom
from outwash_starter_habitats import sense
OLD='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
NEW='c2cf4ef840e5237a5b2b1c259c78d7635363b51a285a9329c5924042c03203dc'
SOURCE='056d809995c00fcaee8ac32b305ee009255639e3af69a48b84d49e502faa57af'
REVIEW='f4575929ef880b5c8fe1b19f5c80f9c879b27264c835dad8bd3d789155997ebf'
REVIEW_REPO='1574c363c3b18878e128179ab4bf282f6694c1573990dc8cfe7804e904a39e36'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
OLD_POLICY='2cad6d3872ce3c7d3f661bef9149b0d6cd4a4bfa136c8615d71c1970d10de1d4'
def digest(v):return sha256(v).hexdigest()
def obj(v):return digest(json.dumps(v,sort_keys=True,separators=(',',':')).encode())
def need(x,m):
 if not x:raise ValueError(m)
def tread(cells,row):
 x,y,z,m=row
 expect=[((x,y-1,z),m),*(((x,y+i,z),'minecraft:air')for i in range(3))]
 for p,v in expect:
  need(cells.get(p,v)==v,'contradictory exact tread/ray '+str(p));cells[p]=v
def add_rays(cells,rays):
 for p in rays:
  q=tuple(p);need(cells.get(q,'minecraft:air')=='minecraft:air','blocked source ray');cells[q]='minecraft:air'
def old_sites():
 sites=roster()
 # actual 48-tread Rushwater contact/pursuit enclosure, not merely managed bed.
 for x in range(928,940):
  for z in range(568,572):
   tread(sites['F059']['cells'],(x,70,z,'minecraft:tuff'))
 evidence=ROOT/'qa/evidence'
 c=json.loads((evidence/'F065-Commercial-Warm-Lee-Geometry-OFF.json').read_bytes())
 for x in [dict(family='F065',bed=c['bed'],observer=c['observer'],treads=c['exactTreads'],rays=c['rayCells'])]+json.loads((evidence/'Commercial-New-Wild-Habitats-OFF.json').read_bytes())['sites']:
  cells={}
  for t in x['treads']:tread(cells,t)
  add_rays(cells,x['rays'])
  sites[x['family']]=dict(bed=x['bed'],observer=x['observer'],cells=cells)
 need(len(sites)==14,'wrong previous physical cohort')
 return sites
def row(old,new,source_name,site_name,family,species,realm,level,bed,observer,cells):
 before,ap,ast=old;after,bp,bst=new
 witness=[]
 for p,m in sorted(cells.items()):
  a,b=before(p),after(p)
  need(a==b and (m=='*exact_previous*' and a['Name']!='minecraft:air' or a['Name']==m),'protected old/new native cell mismatch '+str((site_name,p,a,b,m)))
  witness.append([list(p),b])
 x,y,z=bed
 chunks={(p[0]//16,p[2]//16) for p in cells}
 chunks|={(cx,cz)for cx in range((x-8)//16,(x+8)//16+1)for cz in range((z-8)//16,(z+8)//16+1)}
 altered=[];missing=[]
 def optional_packet(reader,cx,cz):
  try:return reader(cx,cz)
  except ValueError as err:
   if 'unloaded exact native chunk' not in str(err):raise
   return None
 for cx,cz in sorted(chunks):
  one,two=optional_packet(ap,cx,cz),optional_packet(bp,cx,cz)
  if two is None:
   missing.append([cx,cz]);continue
  if one is None:
   altered.append([cx,cz,'new-envelope-packet']);continue
  if one==two:continue
  a,b=ast(cx,cz),bst(cx,cz);changed=0
  for p in a.keys()|b.keys():
   if a.get(p)!=b.get(p):
    q=(16*cx+p[0],p[1],16*cz+p[2]);need(q not in cells,'protected raw voxel changed')
    changed+=1
  altered.append([cx,cz,changed])
 return dict(site=site_name,family=family,species=species,realm=realm,level=level,source=source_name,bed=bed,observer=observer,
             nativeRegion=f'region/r.{x//512}.{z//512}.mca',uniqueCells=len(cells),cellWitness=obj(witness),protectedChunks=len(chunks),
             alteredLocalPackets=altered,missingInsertionEnvelopeChunks=missing,insertionEnvelopeComplete=not missing,compatible=True)
def verify(old,source,review,new,catalog,policy,*,separate_final=None):
 final=NEW if separate_final is None else separate_final
 need(final in (NEW,"cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e"),"unreviewed separate geometry candidate")
 for p,pin in ((old,OLD),(source,SOURCE),(new,final),(catalog,CAT),(policy,OLD_POLICY)):
  need(digest(p.read_bytes())==pin,'wrong exact pinned source '+p.name)
 registry={r['id']:r for r in json.loads(catalog.read_bytes())['registry']}
 previous={r['family']:r for r in json.loads(policy.read_bytes())['slots']}
 rawreview=review.read_bytes();reviewpin=digest(rawreview);need(reviewpin in (REVIEW,REVIEW_REPO),'wrong exact authored review')
 reviewobj=json.loads(rawreview) if reviewpin==REVIEW else json.loads(rawreview)['geometry'];need(reviewobj['candidate']==SOURCE,'wrong authored review candidate');rows=[]
 with ZipFile(old) as oldzip,ZipFile(source) as sourcezip,ZipFile(new) as newzip:
  oldread=geom(oldzip);sourceread=geom(sourcezip);newread=geom(newzip)
  for f,x in old_sites().items():
   q=previous[f];r=row(oldread,newread,OLD,q['site'],f,q['species'],q['realm'],q['level'],x['bed'],x['observer'],x['cells'])
   r.update(oldRegionSha=digest(oldzip.read(r['nativeRegion'])),regionSha=digest(newzip.read(r['nativeRegion'])),originalWitness=q['witness'])
   rows.append(r)
  for realm,cluster in sorted(reviewobj['realms'].items()):
   beds=cluster['beds'];need(len(beds)==4,'unequal early bed count')
   slug=cluster['name'].lower().replace(' ','-');title=realm.title()
   for i,x in enumerate(beds):
    f,sp,level=x['family'],x['species'],x['level'];bed=tuple(x['bed']);observer=tuple(x['observer']);cells={}
    rr=registry[f];need(rr['species']==sp and title in rr['realms'] and rr['approval']=='user_approved','wrong canonical early species')
    for other in beds[i+1:]:need(dist(bed,other['bed'])>=16,'shared/overlapping physical bed')
    bx,by,bz=bed
    for a in range(bx-1,bx+2):
     for c in range(bz-1,bz+2):tread(cells,(a,by,c,'minecraft:'+x['bedSupport']))
    for path in (x['retreatA'],x['retreatB']):
     need(tuple(path[0])==observer and 10<=len(path)<=22,'wrong authored independent retreat')
     for p in path:
      a,b,c=p;tread(cells,(*p,sourceread[0]((a,b-1,c))['Name']))
     for p,q in zip(path,path[1:]):
      need(abs(p[0]-q[0])+abs(p[2]-q[2])==1 and abs(p[1]-q[1])<=1,'wrong native cardinal retreat')
    need(not(set(map(tuple,x['retreatA'][1:]))&set(map(tuple,x['retreatB'][1:]))),'overlapping retreat')
    add_rays(cells,sense(observer,bed)[1])
    # Nearby current native species body not forced into that observation point.
    need(dist(observer,bed)>=6.5,'observer inside protected landing exclusion')
    r=row(sourceread,newread,SOURCE,slug+'-'+sp.lower(),f,'cobblemon:'+sp.lower(),title,level,bed,observer,cells)
    r.update(sourceRegionSha=digest(sourcezip.read(r['nativeRegion'])),regionSha=digest(newzip.read(r['nativeRegion'])),review='user_approved_species_new_site_not_native_authority',dualDryRetreats=[len(x['retreatA'])-1,len(x['retreatB'])-1])
    rows.append(r)
 need(len(rows)==26 and len({r['site'] for r in rows})==26,'incorrect independent cohort')
 return dict(previous=OLD,starterSource=SOURCE,archive=final,previousSlots=14,newStarterSlots=12,physicalSlots=26,completeInsertionEnvelopes=sum(not r['missingInsertionEnvelopeChunks'] for r in rows),rows=rows,runtimeApproved=False,migration=False,visualApproval=False)
def candidate(proof,old_policy):
 need(proof["archive"]==NEW,"old candidate policy cannot repin separate final geometry")
 old={r['site']:r for r in json.loads(old_policy.read_bytes())['slots']}
 rates={'F001':(500,850),'F002':(650,1000),'F004':(600,900),'F006':(500,800)}
 out=[]
 for r in proof['rows']:
  if not r['insertionEnvelopeComplete']:continue # physically authored, but no signed native insertion until full envelope exists
  oldrow=old.get(r['site'])
  lo,hi=(oldrow['cooldownMinTicks'],oldrow['cooldownMaxTicks']) if oldrow else rates[r['family']]
  out.append(dict(slot=r['site']+'/bed-01',site=r['site'],family=r['family'],species=r['species'],realm=r['realm'],level=r['level'],
    region=r['regionSha'],witness=r['cellWitness'],cooldownMinTicks=lo,cooldownMaxTicks=hi,dayWindow=oldrow['dayWindow'] if oldrow else 'any',proposalOnly=True))
 return dict(schema='origins-renewable-acreage-candidate-v1',archive=NEW,geometryOnly=True,previous=OLD,previousPolicy=OLD_POLICY,ratesApproved=False,heldPhysicalSites=[r['site'] for r in proof['rows'] if not r['insertionEnvelopeComplete']],slots=out)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('old','source','review','new','catalog','policy'):p.add_argument(n,type=Path)
 p.add_argument('--candidate-policy',type=Path)
 v=vars(p.parse_args());out=v.pop('candidate_policy');proof=verify(**v)
 if out:out.write_text(json.dumps(candidate(proof,v['policy']),indent=2)+'\n')
 print(json.dumps(proof,indent=2))
