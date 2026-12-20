"""Verify deterministic artwork archive and reject shape/provenance mutations."""
import sys
from export_guide import Image,ZipFile,BytesIO,Path,IDS,build,json,sha256

import base64,copy
src=json.loads(Path(sys.argv[1]).read_text())
pic,raw=build(src)
assert (pic,raw)==build(src)
with ZipFile(BytesIO(raw)) as z:
 assert len(z.namelist())==8 and z.testzip() is None
 assert z.read('ORIGINS-Nodos-Guia.png')==pic
 assert not any(k.startswith(('data/','assets/')) or k.endswith('pack.mcmeta') for k in z.namelist())
 m=json.loads(z.read('manifest.json'))
 assert m['mountable'] is m['usesVanillaTextureFiles'] is m['newRuntimeSelectors'] is False
 assert len(m['assets'])==6 and set(m['entries'])==set(IDS)
 assert m['guideSheetSha256']==sha256(pic).hexdigest()
 for path,digest in m['assets'].items():
  q=Image.open(BytesIO(z.read(path))).convert('RGBA')
  assert q.size==(16,16) and sha256(z.read(path)).hexdigest()==digest
 for mutate in ('rgba','extra','semantics','margin'):
  x=copy.deepcopy(src)
  if mutate=='rgba':x['entries']['frostpine_timber']['states']['available']['rawRGBA']='0'
  if mutate=='extra':x['entries']['blackglass_copper']['states']['leased']={}
  if mutate=='semantics':del x['semantics']['unknown']
  if mutate=='margin':x['entries']['stormfern_fiber']['states']['available']['rows'][0]='D'+'.'*15
  try:build(x)
  except ValueError:pass
  else:raise AssertionError('Accepted '+mutate)
print(json.dumps({'proof':{'size':len(raw),'archiveSha256':sha256(raw).hexdigest(),'guideSheetSha256':sha256(pic).hexdigest(),'members':len(z.namelist()),'mutations':4}}))
