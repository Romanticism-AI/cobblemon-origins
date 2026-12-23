"""Strictly scoped native Anvil overlay for 61 real Cobblemon nursery states.
Original stable Woodland archive is never modified; no production repin,
guard authority, extraction or game installation. Independent actual
Cobblemon GameTest consumes exact generated raw chunks for native codec proof.
"""
from argparse import ArgumentParser
from collections import defaultdict,Counter
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
import json,re,sys,struct,zlib
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','economy','platform','continental','qa')]
from offline_anvil import NBT,VERSION,MIN_Y,HEIGHTS,field,compound,root,string,tag_list,tag_array,padded_words,decode_words,i32,SECTOR
from galespine_lee_spall import records,payload,chunk_key
from review_woodland_capture_nursery_gametest import BASE,review,h,need
PAL='2b9f28d75b9f5b12239fdb70187d3f72d6dc65a6804a76fcfdfea1d5a16d385b'
AIR={'Name':'minecraft:air'}
MOD_HEIGHT={
 'cobblemon:red_apricorn':{'WORLD_SURFACE'},
 'cobblemon:apricorn_log':set(HEIGHTS),
 'cobblemon:apricorn_leaves':set(HEIGHTS)-{'MOTION_BLOCKING_NO_LEAVES'}}
def exact_mod(q):
 n=q.get('Name');props=q.get('Properties')
 return set(q)=={'Name','Properties'} and ((n=='cobblemon:red_apricorn' and props in [dict(age='3',facing=f) for f in ('north','east','south','west')]) or (n=='cobblemon:apricorn_log' and props=={'axis':'y'}) or (n=='cobblemon:apricorn_leaves' and props in [dict(distance=str(d),persistent='true',waterlogged='false') for d in (1,2,3)]))
def compound_fields(raw):
 s=NBT(raw);out={}
 while True:
  a=s.s.tell();t=s.num('B')
  if not t:break
  key=s.string();b=s.s.tell();v=s.value(t);end=s.s.tell();need(key not in out,'duplicate exact raw field');out[key]=(t,raw[a:end],raw[b:end],v)
 need(s.s.tell()==len(raw),'trailing raw compound')
 return out
def root_fields(raw):
 s=NBT(raw);need(s.num('B')==10 and s.string()=='','noncanonical raw chunk header');return compound_fields(raw[s.s.tell():])
def compound_list(raw):
 s=NBT(raw);t=s.num('B');n=s.num('i');need(t==10 and 0<=n<=4096,'bounded raw compound list')
 result=[]
 for _ in range(n):
  a=s.s.tell();v=s.value(10);result.append((raw[a:s.s.tell()],v))
 need(s.s.tell()==len(raw),'trailing raw compound list');return result
def replace_fields(prior,changed):
 need(changed.keys()<=prior.keys(),'unexpected raw compound replacement')
 return compound([changed.get(n,x[1]) for n,x in prior.items()])
def entry(v):
 need(type(v)is dict and set(v) in ({'Name'},{'Name','Properties'}) and type(v['Name'])is str,'exact palette state')
 return compound([field(8,'Name',string(v['Name']))]+([field(10,'Properties',compound([field(8,k,string(x)) for k,x in sorted(v['Properties'].items())]))] if 'Properties' in v else []))
def section_states(b):
 f=compound_fields(b);need(set(f)=={'Y','block_states','biomes'} and f['biomes'][3]=={'palette':['minecraft:plains']},'unexpected native section scope')
 sy=f['Y'][3];states=compound_fields(f['block_states'][2]);pal=compound_list(states['palette'][2]);need(pal and len(pal)<=4096 and len({json.dumps(v,sort_keys=True) for _,v in pal})==len(pal),'exact old raw palette')
 if len(pal)==1:
  need(set(states)=={'palette'},'unexpected single-palette storage');values=[0]*4096
 else:
  need(set(states)=={'palette','data'},'unexpected block-state array extras');values=decode_words(states['data'][3],max(4,(len(pal)-1).bit_length()),4096)
 need(all(0<=i<len(pal) for i in values),'broken raw palette index')
 return sy,f,pal,values
def all_cells(sec):
 out={}
 for raw,value in sec:
  sy,f,pal,values=section_states(raw)
  for i,j in enumerate(values):
   v=pal[j][1]
   if v!=AIR:out[i&15,sy*16+(i>>8),(i>>4)&15]=v
 return out
def patch_section(raw,sy,delta):
 if raw is None:
  raw=compound([field(1,'Y',struct.pack('>b',sy)),field(10,'block_states',compound([field(9,'palette',tag_list(10,[entry(AIR)]))])),field(10,'biomes',compound([field(9,'palette',tag_list(8,[string('minecraft:plains')]))]))])
 oldsy,fields,palette,values=section_states(raw);need(oldsy==sy,'section Y drift')
 lookup={json.dumps(v,sort_keys=True):i for i,(_,v) in enumerate(palette)}
 for (x,y,z),v in sorted(delta.items()):
  need(y//16==sy and exact_mod(v),'outside exact future Cobblemon state plan')
  i=x+(z<<4)+((y%16)<<8);need(palette[values[i]][1]==AIR,'non-air native future crop cell')
  key=json.dumps(v,sort_keys=True)
  if key not in lookup:lookup[key]=len(palette);palette.append((entry(v),v))
  values[i]=lookup[key]
 states=compound([field(9,'palette',tag_list(10,[b for b,_ in palette]))]+([field(12,'data',tag_array(padded_words(values,max(4,(len(palette)-1).bit_length()))))] if len(palette)>1 else []))
 return replace_fields(fields,{'block_states':field(10,'block_states',states)})
def patch_chunk(raw,cx,cz,delta):
 f=root_fields(raw);need(tuple(f[k][3] for k in ('DataVersion','xPos','zPos','yPos','Status'))==(VERSION,cx,cz,-4,'minecraft:full'),'exact old chunk identity')
 need(all(not f[k][3] for k in ('block_entities','block_ticks','fluid_ticks')),'unexpected live data in source review')
 oldsec=compound_list(f['sections'][2]);by={v['Y']:b for b,v in oldsec};need(len(by)==len(oldsec),'duplicate old section')
 oldcells=all_cells(oldsec);need(not delta.keys()&oldcells.keys(),'old raw occupied state conflict')
 sections=defaultdict(dict)
 for q,v in delta.items():sections[q[1]//16][q]=v
 for sy,d in sections.items():by[sy]=patch_section(by.get(sy),sy,d)
 expected=oldcells|delta
 hmf=compound_fields(f['Heightmaps'][2]);need(set(hmf)==set(HEIGHTS),'wrong native heightmap roster')
 height={}
 changedcols={q[0]+q[2]*16 for q in delta}
 for n,x in hmf.items():
  old=decode_words(x[3],9,256);new=old.copy()
  for (xx,y,zz),v in delta.items():
   if n in MOD_HEIGHT[v['Name']]:col=xx+16*zz;new[col]=max(new[col],y-MIN_Y+1)
  need(all(new[i]==old[i] for i in range(256) if i not in changedcols),'unrelated native heightmap changed')
  height[n]=field(12,n,tag_array(padded_words(new,9)))
 out=b'\x0a\0\0'+replace_fields(f,{'sections':field(9,'sections',tag_list(10,[by[i] for i in sorted(by)])),'Heightmaps':field(10,'Heightmaps',replace_fields(hmf,height))})
 got=root_fields(out);need(all(f[k][1]==got[k][1] for k in f if k not in ('sections','Heightmaps')),'old raw metadata changed')
 newsec=compound_list(got['sections'][2]);need(all_cells(newsec)==expected,'raw exact old/new native cells readback failed')
 check={v['Y']:b for b,v in newsec};need(all(check[v['Y']]==b for b,v in oldsec if v['Y'] not in sections),'unrelated native section raw changed')
 return out,dict(oldOccupiedExact=len(oldcells),newModStates=len(delta),sectionsChanged=sorted(sections),newSections=len(newsec)-len(oldsec),changedHeightColumns=sorted(changedcols),baseChunkSha256=h(raw),candidateChunkSha256=h(out))
def region_name(cx,cz):return f'region/r.{cx//32}.{cz//32}.mca'
def rebuild(raw,pack):
 header=bytearray(SECTOR);sector=2;parts=[]
 for i,p in sorted(pack.items()):
  n=len(p)//SECTOR;need(0<n<256,'bounded native packet sector count');header[4*i:4*i+4]=sector.to_bytes(3,'big')+bytes([n]);sector+=n;parts.append(p)
 out=bytes(header)+raw[SECTOR:2*SECTOR]+b''.join(parts);need(records(out)==pack,'exact native region packet table mismatch');return out
def zip_item(z,n,v):z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
def route_readback(base,candidate):
 from capture_ball_economy_review import SURVEY,REALMS,PASSABLE
 data=json.loads(SURVEY.read_bytes());passable=set(PASSABLE)|{'minecraft:brown_mushroom','minecraft:air'}
 class Reader:
  def __init__(self,z):self.z=z;self.regions={};self.chunks={}
  def get(self,x,y,z):
   cx,cz=x//16,z//16;n=region_name(cx,cz)
   if n not in self.regions:self.regions[n]=records(self.z.read(n))
   if (cx,cz) not in self.chunks:
    f=root_fields(payload(self.regions[n][chunk_key(cx,cz)]));self.chunks[cx,cz]=all_cells(compound_list(f['sections'][2]))
   return self.chunks[cx,cz].get((x%16,y,z%16),AIR)
 with ZipFile(BytesIO(base)) as a,ZipFile(candidate) as b:
  old,new=Reader(a),Reader(b);count=0;rows={}
  for realm in REALMS:
   route=[tuple(q) for q in data['realms'][realm]['route']];need(len(route)==121,'wrong exact nursery route census')
   for x,y,z in route:
    for dy in (-1,0,1,2):
     need(old.get(x,y+dy,z)==new.get(x,y+dy,z),'candidate changed previously exact route envelope');count+=1
    need(new.get(x,y-1,z)['Name'] not in passable|{'minecraft:water'} and new.get(x,y,z)['Name'] in passable and new.get(x,y+1,z)['Name'] in passable,'candidate route obstructed')
   for q,z in zip(route,route[1:]):
    need(abs(q[0]-z[0])+abs(q[2]-z[2])==1 and abs(q[1]-z[1])<=1 and (q[1]>=z[1] or new.get(q[0],q[1]+2,q[2])['Name'] in passable) and (q[1]<=z[1] or new.get(z[0],z[1]+2,z[2])['Name'] in passable),'candidate route ascent or descent obstructed')
   rows[realm]=2*(len(route)-1)
  need(count==1452 and sum(rows.values())==720,'reopened candidate route census differs')
  return dict(exactRouteEnvelopeStates=count,actualReciprocalEdges=rows)
def build(base,jar,review_raw,game_receipt,xml,out,resources):
 need(h(base)==BASE and h(review_raw)==PAL and json.loads(review_raw)==review(base,jar,game_receipt,xml),'unreviewed exact placement basis')
 need(not out.exists() and not resources.exists(),'new OFF archive and exact test resource root required')
 plan=json.loads(review_raw);delta={}
 for n in plan['nodes']:
  for v in n['place']:
   at=tuple(v['at']);need(v['before']==AIR and exact_mod(v['after']) and at not in delta,'wrong reviewed exact AIR→mod state');delta[at]=v['after']
 need(len(delta)==61,'wrong exact scoped mod-state census')
 by=defaultdict(lambda:defaultdict(dict))
 for (x,y,z),v in delta.items():by[region_name(x//16,z//16)][x//16,z//16][x%16,y,z%16]=v
 manifest={'schema':'origins/capture-nursery-native-anvil-gametest-input/1','base':BASE,'review':PAL,'modifiedStates':61,'nativeHeightmapPredicateCandidate':{k:sorted(v) for k,v in MOD_HEIGHT.items()},'chunks':[]}
 resources.mkdir(mode=0o700);changed={};count=0
 with ZipFile(BytesIO(base)) as z:
  meta=json.loads(z.read('geometry-receipt.json'));regions=meta['regions'];need(all(h(z.read(n))==r['sha256'] for n,r in regions.items()),'old native archive region digest differs')
  for n,rows in sorted(by.items()):
   raw=z.read(n);before=records(raw);pack=dict(before);new=0
   for (cx,cz),d in sorted(rows.items()):
    k=chunk_key(cx,cz);need(k in before,'new native chunk outside scope')
    old=payload(before[k]);res,proof=patch_chunk(old,cx,cz,d);blob=zlib.compress(res,9);packet=(len(blob)+1).to_bytes(4,'big')+b'\2'+blob;pack[k]=packet+bytes(-len(packet)%SECTOR)
    a=f'c_{cx}_{cz}_old.nbt';b=f'c_{cx}_{cz}_new.nbt';(resources/a).write_bytes(old);(resources/b).write_bytes(res)
    manifest['chunks'].append(dict(cx=cx,cz=cz,old=a,new=b,states=[dict(at=[cx*16+x,y,cz*16+zz],state=v) for (x,y,zz),v in sorted(d.items())],**proof));new+=len(d)
   need(set(before)==set(pack) and all(pack[k]==v for k,v in before.items() if k not in {chunk_key(*q) for q in rows}),'unrelated packet altered')
   result=rebuild(raw,pack);changed[n]=result;regions[n].update(sha256=h(result),dry_blocks=regions[n]['dry_blocks']+new);count+=new
  need(count==61,'actual introduced states differ')
  meta['composition']['captureNurseryModStateOverlayOFF']={'parent':BASE,'review':PAL,'newModStates':61,'containsCobblemonPalette':True,'vanillaCodecApplicable':False,'oldOccupiedChanges':0,'nativeRuntimeActivated':False,'resourceCreditsAuthorized':False,'nativeHeightmapPredicateReviewPending':True}
  meta['dry_blocks']+=61
  with ZipFile(out,'x') as dest:
   for n,r in sorted(regions.items()):
    raw=changed.get(n,z.read(n));need(h(raw)==r['sha256'],'candidate region checksum mismatch');zip_item(dest,n,raw)
   zip_item(dest,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dest,'README.txt',b'OFF separate Woodland Mod palette review. Cobblemon required. Not active/unprotected. No extraction, automatic mount or production repin.\n')
 # Independent reopened candidate compare all region packets to exact source.
 with ZipFile(BytesIO(base)) as z,ZipFile(out) as dest:
  for n in regions:
   old=z.read(n);new=dest.read(n)
   if n not in changed:need(old==new,'unrelated region changed')
   else:
    a,b=records(old),records(new);need(a.keys()==b.keys(),'chunk roster changed')
    for (cx,cz),d in by[n].items():
     k=chunk_key(cx,cz);got=payload(b[k]);row=next(x for x in manifest['chunks'] if (x['cx'],x['cz'])==(cx,cz));need(h(got)==row['candidateChunkSha256'] and got==(resources/row['new']).read_bytes(),'reopened exact candidate packet drift')
    need(all(a[k]==b[k] for k in a if k not in {chunk_key(*q) for q in by[n]}),'reopened unrelated region packet changed')
 r=route_readback(base,out);need(r['exactRouteEnvelopeStates']==1452 and sum(r['actualReciprocalEdges'].values())==720,'actual post-write exact dry routes mismatch')
 result=h(out.read_bytes());manifest.update(candidateArchive=result,untouchedRegions=len(regions)-len(changed),changedRegions=len(changed),preservedDryRouteEdges=sum(x['dryRoundTripEdges'] for x in plan['dryRoutes'].values()),preservedRouteEnvelopeCells=plan['routeEnvelopeCells'],oldOccupiedChanged=0,activation=False,guardInstalled=False)
 (resources/'manifest.json').write_text(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n');return manifest
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for name in ('base','jar','review','game_receipt','xml','output','resources'):p.add_argument(name,type=Path)
 a=p.parse_args();m=build(a.base.read_bytes(),a.jar.read_bytes(),a.review.read_bytes(),a.game_receipt.read_bytes(),a.xml.read_bytes(),a.output,a.resources);print(json.dumps({k:v for k,v in m.items() if k!='chunks'},sort_keys=True,indent=2))
