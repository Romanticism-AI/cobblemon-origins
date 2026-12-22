"""Read-only vanilla shield model baseline; no selector or native render claim."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha1,sha256
import json,sys
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
def witness(path):
 if sha1(path.read_bytes()).hexdigest()!=CLIENT:raise ValueError('exact stock client')
 out={}
 with ZipFile(path) as z:
  for name in ('shield','shield_blocking'):
   raw=z.read('assets/minecraft/models/item/'+name+'.json');d=json.loads(raw)
   if d['parent']!='builtin/entity':raise ValueError('vanilla shield custom renderer path changed')
   out[name]={'sha256':sha256(raw).hexdigest(),'parent':d['parent'],'overrides':d.get('overrides',[])}
 if out['shield']['overrides']!=[{'predicate':{'blocking':1},'model':'item/shield_blocking'}]:raise ValueError('vanilla blocking selector changed')
 return {'clientSHA1':CLIENT,'stockModels':out,'note':'Standalone generated block meshes do not establish native builtin/entity shield rendering, blocking pose, dynamic pattern or actual equip.'}
if __name__=='__main__':print(json.dumps(witness(Path(sys.argv[1])),indent=2))
