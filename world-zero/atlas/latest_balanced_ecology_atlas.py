"""Read-only separate ecology allocation overlays, never mutate signed 72-bed policy."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
BASE='6877ee5feca5497ce20e3e5c3b4ff35496cdd3bacd51bbb5a91ebac0d8e43737'
REVIEW='7354185a4cc5a0763997e0c83178dd694e91f0de0d9e27bc26b2c3ddebe4a886'
GEO='f25c35e3a352ef0ad64f97a2e0e7c4703b06da8f0d2e56dd562efa2349ed9fcb'
def h(b):return sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def exact(s,a,b):
 need(s.count(a)==1,'unexpected atlas template '+a[:40]);return s.replace(a,b)
def build(base,review,coverage,out):
 need(h(base.read_bytes())==BASE and h(review.read_bytes())==REVIEW,'wrong exact source/independent ecology review')
 raw=base.read_text();head,tail=raw.split('const DATA=',1);body,js=tail.split(';\nconst Q=',1);data=json.loads(body);doc=json.loads(review.read_text());root=json.loads(coverage.read_text())['roots']
 need(doc['descendantArchive']==GEO==data['sources']['new'] and not doc['nativeActivation'] and not doc['signedPopulationPolicyChanged'] and doc['nativeActiveBeds']==0,'review cannot repin physical/natural population')
 rows={r['slot']:r for r in doc['rows']};later={(r['physicalSeat'],r['family'],r['canonical']['realm']):r for r in doc['laterHabitatReview']}
 def make(items,kind):
  out=[]
  for row in items:
   family=row['family'];realm=row['realm'];slot=row.get('slot',row.get('physicalSeat'));new=slot not in rows
   native=later[slot,family,realm] if new else rows[slot]
   feet=native['observer'];bed=native['bed']
   species=root[family][0]['species'].split(':')[-1].replace('_',' ').title()
   label=row['site'].replace('/',' ').replace('-',' ').title()
   if new:label=row['canonicalDistrict']+' · '+species+' habitat'
   status='review_conditional' if new else 'review_ground'
   steps=row.get('reviewedRouteHomeSteps',row.get('baselineHomeSteps'))
   detail=f"{species} ({family}) · {row['role']} · Lv {row['level']} · {row['canonicalDistrict']}. Independent physical review; "+('conditional new habitat, separate admission required.' if new else 'ground-compatible original physical bed, independent admission required.')
   if steps is not None:detail+=f" {steps} retained dry home steps."
   detail+=' Not active; no new spawn/rates.'
   out.append(dict(name=label,species=species,realm=realm.lower(),category='hunt_candidate',reviewKind=kind,candidateStatus=status,level=row['level'],slot=slot,feet=feet,bed=bed,milestone=row['milestoneFloor'],detail=detail,newOnly=True,role=row['role'],steps=steps))
  need(len(out)==51 and len({(r['realm'],r['slot']) for r in out})==51 and Counter((r['realm']) for r in out)=={'articuno':17,'zapdos':17,'moltres':17},'review capacity is not exact')
  need(all(not r.get('nativeActivation',False) for r in out),'not activated')
  return out
 data['balancedEcologyReview']={'geometry':GEO,'sourceSha256':REVIEW,'nativeActivation':False,'budgetPerRealm':17,'budgetByBand':[6,6,5],'ground':make(doc['balancedReviewCapacity']['selectedSites'],'ground'),'conditional':make(doc['futureConditionalBalancedReview']['selectedSeats'],'conditional')}
 head=exact(head,'<div class="bar" id="huntstatus" style="margin-top:6px"></div>','<div class="bar" id="huntstatus" style="margin-top:6px"></div><label class="small">Distribución de fauna (review)</label><div class="bar" id="ecologyMode" style="margin-top:6px"></div>')
 js=exact(js,"huntStatus=null,query=''","huntStatus=null,ecologyMode='original',query=''")
 js=exact(js,"const allPoints=DATA.waypoints.concat(DATA.access.map(x=>({...x,category:x.category||'access',newOnly:true})));","const allPoints=DATA.waypoints.concat(DATA.access.map(x=>({...x,category:x.category||'access',newOnly:true})),DATA.balancedEcologyReview.ground,DATA.balancedEcologyReview.conditional);")
 js=exact(js,"function eligible(p){return (!filter||filter===p.realm)","function eligible(p){if(p.category==='hunt_candidate'&&(p.reviewKind||'original')!==ecologyMode)return false;return (!filter||filter===p.realm)")
 js=exact(js,"(!huntStatus||(p.slot&&p.candidateStatus===huntStatus))","(ecologyMode!=='original'||!huntStatus||(p.slot&&p.candidateStatus===huntStatus))")
 js=exact(js,"function pointColor(p){return p.category===","function pointColor(p){if(p.candidateStatus==='review_conditional')return '#bda6fa';if(p.candidateStatus==='review_ground')return '#70d9e6';return p.category===")
 js=exact(js,"sub.textContent=p.slot?(number(p.steps)+' dry steps · '", "sub.textContent=p.reviewKind?((p.steps!=null?number(p.steps)+' dry steps · ':'')+(p.candidateStatus==='review_conditional'?'CONDITIONAL OFF':'GROUND REVIEW OFF')+' · '+p.role):p.slot?(number(p.steps)+' dry steps · '")

 a="Q('#visible').textContent=pts.length+' lugares visibles · '+pts.filter(p=>p.slot).length+' hunt beds · '+pts.filter(p=>p.candidateStatus==='static').length+' static / '+pts.filter(p=>p.candidateStatus==='held').length+' held';"
 js=exact(js,a,"Q('#visible').textContent=ecologyMode==='original'?("+a.split('=',1)[1][:-1]+"):pts.length+' lugares visibles · '+pts.filter(p=>p.reviewKind).length+' reviewed seats · 0 active';")
 a="Q('#distribution').textContent=mode==='new'&&filter==='neutral'?"
 js=exact(js,a,"Q('#distribution').textContent=mode==='new'&&ecologyMode!=='original'?(filter==='neutral'?'Archive: no balanced hunt seats':realms.map(r=>r+': 6 early / 6 mid / 5 late').join(' | ')+' · OFF; not runtime'):"+a.split('=',1)[1])
 js=exact(js,"band=null;huntStatus=null;for(const b of Q('#huntstatus')","band=null;huntStatus=null;ecologyMode='original';for(const b of Q('#ecologyMode').children)b.setAttribute('aria-pressed',b.dataset.ecology==='original');for(const b of Q('#huntstatus')")
 a="for(const [key,value,label] of [['all',null,'All physical sites'],['static','static','Static candidates'],['held','held','Held sites']])"
 js=exact(js,a,"for(const mode of [['original','Original 72'],['ground','Balanced ground'],['conditional','Conditional roles']]){const b=button(mode[1],()=>{ecologyMode=mode[0];huntStatus=null;selected=null;Q('#focus').textContent='Explore the world';Q('#selectedDetail').textContent='Review only: no active spawns.';for(const v of Q('#ecologyMode').children)v.setAttribute('aria-pressed',v===b);for(const v of Q('#huntstatus').children)v.setAttribute('aria-pressed',v.dataset.status==='all');update();});b.dataset.ecology=mode[0];b.setAttribute('aria-pressed',mode[0]==='original');Q('#ecologyMode').append(b);}\n"+a)
 out.write_text(head+'const DATA='+json.dumps(data,separators=(',',':')).replace('</','<\\/')+';\nconst Q='+js)
 return {'geometry':GEO,'originalPhysicalBeds':72,'groundReviewSeats':51,'conditionalReviewSeats':51,'seatsPerRealm':17,'activeBeds':0,'htmlSha256':h(out.read_bytes()),'sourceReviewSha256':REVIEW}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('review',type=Path);p.add_argument('coverage',type=Path);p.add_argument('out',type=Path);print(json.dumps(build(**vars(p.parse_args())),indent=2))
