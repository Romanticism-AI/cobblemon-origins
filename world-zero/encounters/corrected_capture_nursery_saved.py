"""Independent read-only saved nursery InteractionEntity roster for rebind.
No world writes, marker creation, codec substitution, or native load claim.
A new native boot must separately observe the same loaded marker and palette.
"""
from pathlib import Path
from uuid import UUID
import math,os,struct,stat
from native_stage33_scheduler import canonical,digest,need
from selected_ordinary_saved_absence import entity_roster
from saved_absence import read,raw_nbt,MAX_REGION,_finger
from capture_save_artifact import _NBT,field,exact

def geometry(site,node,survey):
 x,y,z=node['target'];sx,sy,sz=survey['stance'];dx,dz=sx-x,sz-z
 need(abs(dx)+abs(dz)==1,'exact authored nursery marker stance')
 apr=node['resource']=='cobblemon:red_apricorn';offset=.40 if apr else .53
 return (x+.5+offset*dx,y+.15,z+.5+offset*dz),.42,.55 if apr else .70

def _tags(d):
 if 'Tags' not in d:return ()
 code,rows=field(d,'Tags',9);need(code in (0,8) and (code==8 or not rows),'exact saved marker tags')
 return tuple(exact(t,8) for t in rows)

# Exact released 1.21.1 native FULL ticket dependency radius, independently
# checked against class_8563.field_51859 in the actual native GameTest.
TICKET_RADIUS=11
def ticket_rings(root,book,survey,sites,radius=TICKET_RADIUS):
 need(radius==TICKET_RADIUS,'exact reviewed native FULL dependency radius')
 regions={};chunks={};used_bytes=0
 def chunk(cx,cz):
  nonlocal used_bytes
  coord=(cx,cz)
  if coord in chunks:return chunks[coord]
  name=f'region/r.{cx//32}.{cz//32}.mca'
  try:
   if name not in regions:
    f=root/name;before=_finger(f.stat());raw=read(root,name,MAX_REGION);need(_finger(f.stat())==before and len(raw)>=8192 and len(raw)%4096==0,'stable complete terrain region')
    used_bytes+=len(raw);need(used_bytes<=256*1024*1024,'bounded saved ticket region evidence')
    sectors={0,1};allocation={}
    for i in range(1024):
     v=int.from_bytes(raw[4*i:4*i+4],'big')
     if not v:continue
     off,n=v>>8,v&255;need(off>=2 and n>0 and off+n<=len(raw)//4096,'saved block region allocation');span=set(range(off,off+n));need(not sectors&span,'overlapping saved block records');sectors|=span;allocation[i]=(off,n)
    regions[name]=(raw,before,allocation)
   r=regions[name]
   if r is None:return None
   raw,before,allocation=r;loc=(cx%32)+(cz%32)*32
   if loc not in allocation:chunks[coord]=None;return None
   off,n=allocation[loc];p=off*4096;length=int.from_bytes(raw[p:p+4],'big');need(1<length<=n*4096-4,'native saved block record length')
   data=raw_nbt(raw[p+5:p+4+length],raw[p+4]);v=_NBT(data).root()
   need(field(v,'DataVersion',3)==3955 and field(v,'xPos',3)==cx and field(v,'zPos',3)==cz and field(v,'Status',8)=='minecraft:full','existing exact FULL saved chunk')
   chunks[coord]=digest(data);return chunks[coord]
  except (ValueError,OSError,KeyError,TypeError,OverflowError,struct.error):
   if name not in regions:regions[name]=None
   chunks[coord]=None;return None
 proofs={}
 for site in sorted(sites):
  pos,_,_=geometry(site,book.nodes[site],survey[site]);cx,cz=math.floor(pos[0])//16,math.floor(pos[2])//16;entries=[]
  for x in range(cx-radius,cx+radius+1):
   for z in range(cz-radius,cz+radius+1):
    q=chunk(x,z)
    if q is not None:entries.append([x,z,q])
  if len(entries)==(2*radius+1)**2:proofs[site]=dict(radius=radius,chunk=[cx,cz],proofSha=digest(canonical(entries)))
 # An existing file changing during scan invalidates all ticket admission.
 try:
  if any(v is not None and _finger((root/n).stat())!=v[1] for n,v in regions.items()):return {}
 except OSError:return {}
 return proofs
def scan(root,book,survey,roster,states):
 need(type(root)is type(Path()) and root.is_absolute() and root.resolve(strict=True)==root and root.is_dir() and root.stat().st_uid==os.geteuid(),'actual saved nursery world')
 need(set(roster)==set(book.nodes)==set(states) and all(s in ('INSTALLED','READY') for s in states.values()),'exact predecessor nursery states')
 marker_ids={UUID(hex=r['marker']).bytes:s for s,r in roster.items()};marker_tags={'owcapture.'+s:s for s in roster};seen={};start=_finger(root.stat())
 files,dirs=entity_roster(root);pins={}
 def observe(t,name,chunk,region_sha,record_sha,passenger=False):
  d=exact(t,10);uid=field(d,'UUID',11);tags=_tags(d)
  names={marker_tags[v] for v in tags if v in marker_tags}
  if uid in marker_ids:names.add(marker_ids[uid])
  if names:
   need(len(names)==1 and not passenger,'saved nursery marker alias or passenger')
   site=next(iter(names));r=roster[site];need(states[site]=='INSTALLED' and site not in seen and uid==UUID(hex=r['marker']).bytes and tags==('owcapture.'+site,) and field(d,'id',8)=='minecraft:interaction' and name.startswith('entities/') and '/' not in name[len('entities/'):],'wrong, duplicate, foreign or unacknowledged saved native nursery marker')
   expected,width,height=geometry(site,book.nodes[site],survey[site]);code,items=field(d,'Pos',9);need(code==6 and len(items)==3,'exact native marker position');pos=tuple(exact(x,6) for x in items)
   need(all(math.isfinite(x) and abs(x-y)<=.035 for x,y in zip(pos,expected)) and (math.floor(pos[0])//16,math.floor(pos[2])//16)==chunk and abs(field(d,'width',5)-width)<.000001 and abs(field(d,'height',5)-height)<.000001 and field(d,'response',1)==1 and 'Passengers' not in d,'actual saved marker shape or position mismatch')
   seen[site]=dict(site=site,marker=r['marker'],intent=r['intent'],region=name,regionSha=region_sha,chunk=list(chunk),recordSha=record_sha,position=list(pos),width=field(d,'width',5),height=field(d,'height',5),response=True)
  if 'Passengers' in d:
   sub,rows=field(d,'Passengers',9);need(sub in (0,10) and (sub==10 or not rows),'exact native passenger list')
   for row in rows:observe(row,name,chunk,region_sha,record_sha,True)
 for name in sorted(files):
  f=root/name;before=_finger(f.stat())
  if f.stat().st_size==0:
   # A real stock server creates zero-byte empty entity region placeholders.
   # Retain exact stable empty inode in the full roster; never count a marker.
   fd=os.open(f,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
   try:
    z=os.fstat(fd);need(stat.S_ISREG(z.st_mode) and z.st_uid==os.geteuid() and z.st_nlink==1 and z.st_size==0 and _finger(z)==before and os.read(fd,1)==b'' and _finger(os.fstat(fd))==before,'changed empty native entity region');raw=b''
   finally:os.close(fd)
  else:raw=read(root,name,MAX_REGION)
  need(_finger(f.stat())==before,'changed native marker source region');pins[name]=(before,digest(raw));region_sha=pins[name][1]
  if not raw:continue
  need(len(raw)>=8192 and len(raw)%4096==0,'invalid saved entity sector length');rx,rz=map(int,Path(name).name[2:-4].split('.'));used={0,1}
  for i in range(1024):
   v=int.from_bytes(raw[4*i:4*i+4],'big')
   if not v:continue
   offset,n=v>>8,v&255;need(offset>=2 and n>0 and offset+n<=len(raw)//4096,'invalid saved entity region allocation');ss=set(range(offset,offset+n));need(not used&ss,'overlapping saved entity records');used|=ss
   off=offset*4096;length=int.from_bytes(raw[off:off+4],'big');need(1<length<=n*4096-4,'wrong saved entity record length');nbt=raw_nbt(raw[off+5:off+4+length],raw[off+4]);data=_NBT(nbt).root();chunk=(rx*32+i%32,rz*32+i//32)
   need(field(data,'DataVersion',3)==3955 and field(data,'Position',11)==struct.pack('>ii',*chunk),'wrong saved native entity chunk');sub,rows=field(data,'Entities',9);need(sub in (0,10) and (sub==10 or not rows),'exact native saved entity list')
   for row in rows:observe(row,name,chunk,region_sha,digest(nbt))
 need(set(seen)=={s for s,v in states.items() if v=='INSTALLED'} and entity_roster(root)==(files,dirs) and all(_finger((root/n).stat())==v[0] for n,v in pins.items()) and _finger(root.stat())==start,'incomplete or changed whole saved nursery marker roster')
 roster_sha=digest(canonical([sorted(dirs),{n:v[1] for n,v in sorted(pins.items())},sorted((s,r['marker'],states[s]) for s,r in roster.items())]))
 rings=ticket_rings(root,book,survey,seen)
 return {s:canonical(dict(v,rosterSha=roster_sha,**({'ticket':rings[s]} if s in rings else {}))) for s,v in seen.items()}
