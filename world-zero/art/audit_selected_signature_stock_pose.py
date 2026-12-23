"""Audit every selected 3D signature model against actual native stock pose.

This intentionally does not select, replace, install or visually approve a
model. Uses the already verified official-client parser/PoseStack helper.
All currently selected rotations are Z-only with no rescale; refuse other
shapes rather than silently compute an inappropriate bounding box.
"""
from argparse import ArgumentParser
from pathlib import Path
import concurrent.futures,json,subprocess,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'nightwatch-longbow-identity-v3'))
from verify import h,need,corners,project

def audit(choices,sources,classpath,out):
 out.mkdir(parents=True,exist_ok=False);rows=[x for x in json.loads(choices.read_text())['items']if x['mode']=='model'];need(len(rows)==42,'expected exact 42 selected review models')
 def one(r):
  name=r['identity'].split('/')[-1];p=sources/r['candidate']/r['model']/'model.json';a=json.loads(p.read_text());need(h(p.read_bytes())==r['modelSHA256'],'exact selected model source');need(all(e.get('rotation',{}).get('axis','z')=='z'and not e.get('rotation',{}).get('rescale',False)for e in a['elements']),'supported exact no-rescale Z model subset')
  j=out/(name+'.json');proc=subprocess.run(['java','-Xmx512m','-cp',classpath,'origins.qa.NightwatchPoseAudit',str(p),str(j),'8','8','8'],capture_output=True,text=True);need(proc.returncode==0,proc.stdout+proc.stderr)
  b=json.loads(j.read_text());need(b['elements']==len(a['elements'])and b['faces']==sum(len(x['faces'])for x in a['elements'])and not b['nativeClientWindow']and not b['gpuRender'],'actual parser/stock pose receipt, not rendering')
  v={}
  for k in ('gui','fixed'):
   if k not in b['nativePoseMatricesColumnMajor']:continue
   pts=[project(b['nativePoseMatricesColumnMajor'][k],pt)for x in a['elements']for pt in corners(x)];xy=[[min(pt[i]for pt in pts),max(pt[i]for pt in pts)]for i in range(2)];margin=.5-max(abs(z)for ll in xy for z in ll);v[k]={'bounds':xy,'clip':margin<-.00001,'margin':margin,'width':xy[0][1]-xy[0][0],'height':xy[1][1]-xy[1][0],'center':[(ll[0]+ll[1])/2 for ll in xy]}
  return dict(identity=r['identity'],modelSHA256=r['modelSHA256'],nativePoseSHA256=h(j.read_bytes()),count=b['elements'],faces=b['faces'],bounds=v)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as ex:result=list(ex.map(one,rows))
 need(len({r['identity']for r in result})==42 and all('gui'in x['bounds']and 'fixed'in x['bounds']for x in result),'complete exact GUI/fixed pose roster')
 summary=dict(schema='origins/selected-signature-native-stock-pose-bounds/1',models=result,guiClip=[r['identity']for r in result if r['bounds']['gui']['clip']],fixedClip=[r['identity']for r in result if r['bounds']['fixed']['clip']],guiNarrowMargin=[r['identity']for r in result if 0<=r['bounds']['gui']['margin']<.04],posesAreStockMatrices=True,actualClientRender=False,selectedArtChanged=False)
 (out/'Audit.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n');return summary
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('choices',type=Path);p.add_argument('sources',type=Path);p.add_argument('classpath');p.add_argument('out',type=Path);a=p.parse_args();print(json.dumps(audit(a.choices,a.sources,a.classpath,a.out),sort_keys=True))
