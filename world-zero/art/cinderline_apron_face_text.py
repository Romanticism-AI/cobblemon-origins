"""Do not install: deterministic manually invoked private display candidate."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import sys
import uuid
import zipfile

from PIL import Image

WORLD_ZERO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(WORLD_ZERO / p) for p in ('platform', 'continental', 'qa')]
from driftbreak_cornice import first_hit, read

GEOMETRY = '83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'
REGION = 'ad84c2540e9aced5d3260215b0e9c6701087b9e8961056693e921799a2bad1db'
SIGNED_ROUTE = 'da8f40c41946cf4eef8b6d54f1bd61d7b8211fa243e23da11c11dd78c2f72dd8'
QUARRY_APRON = '6f80195530750fe494e68da13ac5580737aa9def1f2db10a651e1a966e440359'
BLOCK = (-1786, 91, 1254)
EXPECTED_PACK = '62c44cc12bc7c1e2ef5add0cd20523eaa034c2b98846b494e17c1fab403f91ac'

def require(value, explanation):
    if not value:
        raise ValueError(explanation)

def pin(path, digest, name, algorithm='sha256'):
    raw = Path(path).read_bytes()
    require(hashlib.new(algorithm, raw).hexdigest() == digest, 'wrong exact '+name)
    return raw

N='origins_cinderline_apron_private'
TAG='origins.cinderline.apron.v1.91bc'
ID=uuid.UUID('91bc21d5-bcdf-4af1-8adc-729b92b1b35a')
WORDS=('CINDERLINE','QUARRY','< UPHILL')
SHA1='30c73b1c5da787909b2f73340419fdf13b9def88'
SCALE=.55
UNIT=.025*SCALE
X,Y,Z=-1786.002,91.27,1254.5
IDENTITY='[0f,0f,0f,1f]'
PAYLOAD=json.dumps({'text':'\n'.join(WORDS),'color':'#272521','italic':False},separators=(',',':'))
I=','.join(map(str,struct.unpack('>4i',ID.bytes)))
UUID=f'[I;{I}]'
PREFIX=f'execute in minecraft:overworld positioned {X} {Y} {Z} if loaded -1786 91 1254'
SELECT=f'@e[type=minecraft:text_display,tag={TAG},distance=..0.012,nbt={{UUID:{UUID}}}]'
FUNCTIONS={
 'place':(f'{PREFIX} if block -1786 91 1254 minecraft:calcite if block -1787 91 1254 minecraft:air unless entity @e[tag={TAG},distance=..8] run summon minecraft:text_display ~ ~ ~ '
          f"""{{UUID:{UUID},Tags:["{TAG}"],Rotation:[90f,0f],billboard:"fixed",transformation:{{translation:[0f,0f,0f],left_rotation:{IDENTITY},scale:[{SCALE}f,{SCALE}f,{SCALE}f],right_rotation:{IDENTITY}}},text:{json.dumps(PAYLOAD)},line_width:150,alignment:"center",text_opacity:-1b,background:0,default_background:0b,shadow:0b,see_through:0b,view_range:0.25f,shadow_radius:0f,shadow_strength:0f,Invulnerable:1b,NoGravity:1b}}"""),
 'remove':f'{PREFIX} run kill {SELECT}',
}
def glyphs(client):
 with zipfile.ZipFile(io.BytesIO(pin(client, SHA1, 'official texture client', 'sha1'))) as zf:
  im=Image.open(io.BytesIO(zf.read('assets/minecraft/textures/font/ascii.png'))).convert('RGBA')
 p=im.load(); w,h=im.width//16,im.height//16; result=[]
 require((w,h)==(8,8), 'wrong original glyph dimensions')
 for li, line in enumerate(WORDS):
  bits=[]; advance=0
  for char in line:
   if char==' ': advance+=4;continue
   base=((ord(char)%16)*w,(ord(char)//16)*h)
   points=[(x,y) for x in range(w) for y in range(h) if p[base[0]+x,base[1]+y][3]]
   require(points, 'missing original glyph')
   bits.extend((advance+x,y) for x,y in points)
   advance+=max(x for x,y in points)+2
  result.extend((u-advance/2,28-10*li-v) for u,v in bits)
 return result

def proofs(terrain, client, route_proof, quarry_apron):
 with zipfile.ZipFile(io.BytesIO(pin(terrain, GEOMETRY, 'Twelve Fields terrain'))) as world:
  raw = world.read('region/r.-4.2.mca')
 require(hashlib.sha256(raw).hexdigest() == REGION, 'wrong exact Cinderline region')
 _, blocks = read(raw, (-4, 2))
 route_data = json.loads(pin(route_proof, SIGNED_ROUTE, 'Cinderline signed route'))
 authored = json.loads(pin(quarry_apron, QUARRY_APRON, 'authored Quarry Apron'))
 route = [tuple(point) for point in route_data['main_route']]
 require(blocks.get(BLOCK) == 'calcite' and (-1787, 91, 1254) not in blocks, 'original face or west air changed')
 require(any((16*c['cx']+x, 16*c['cz']+z)==BLOCK[::2] and lo<=BLOCK[1]<=hi and mat=='calcite'
             for c in authored['chunks'] for x,z,lo,hi,mat in c['columns']), 'not an authored quarry face')
 require(all(tuple(q[::2]) != BLOCK[::2] for q in route_data['main_route']+route_data['return_route']),
         'face intersects a signed route')
 require(len(route) >= 8 and all(tuple(b-a for a,b in zip(f,g))[::2] == (1,0)
                                 for f,g in zip(route[:5],route[1:6])), 'not five east-facing signed eyes')
 turn = route[5:8]
 require(all(f[0] == g[0] and g[2] == f[2]-1 and 0 <= g[1]-f[1] <= 1
             for f,g in zip(turn,turn[1:])) and turn[-1][1] > turn[0][1], 'not a signed northward ascent')
 require(all((x,y-1,z) in blocks and all((x,y+dy,z) not in blocks for dy in range(3))
             for x,y,z in route[:8]), 'old route headroom or support changed')
 pts=glyphs(client)
 extent=(min(Z+u*UNIT for u,v in pts),max(Z+(u+1)*UNIT for u,v in pts),min(Y+v*UNIT for u,v in pts),max(Y+(v+1)*UNIT for u,v in pts))
 require(1254.06<extent[0]<extent[1]<1254.94 and 91.10<extent[2]<extent[3]<91.90, 'display extends off the face')
 eyes=[]
 for st in route[:5]:
  e=(st[0]+.5,st[1]+1.62,st[2]+.5)
  require(all(first_hit(blocks,e,(X,Y+(v+.5)*UNIT,Z+(u+.5)*UNIT)) is None for u,v in pts), 'display is occluded')
  require(all(first_hit(blocks,e,(-1785.99,Y+(v+.5)*UNIT,Z+(u+.5)*UNIT))==BLOCK for u,v in pts), 'display lacks exact backing')
  vertical_pixel_focal=1080/(2*math.tan(math.radians(70/2)))
  projected_stroke=round(UNIT*vertical_pixel_focal/(X-e[0]),2)
  eyes.append(dict(foot=st,horizontalEastFacingEye=e,visibleGlyphPixelCenters=len(pts),pixelsPerHorizontalStrokeAt1920x1080Fov70=projected_stroke))
 # Model policy: same dimension, exact unique UUID/tag/type/mount; remove rejects every independent mismatch.
 def remove(e):
  return e==('overworld','minecraft:text_display',ID,TAG,True)
 good=('overworld','minecraft:text_display',ID,TAG,True)
 require(remove(good), 'owner model did not accept exact owner')
 for i,value in enumerate(('the_nether','minecraft:interaction',uuid.UUID(int=1),'other',False)):
  e=list(good);e[i]=value
  require(not remove(tuple(e)), 'owner model accepted a mismatch')
 require(FUNCTIONS['place'].count('run summon minecraft:text_display ')==1, 'wrong summon count')
 require(FUNCTIONS['remove'].endswith('kill '+SELECT) and len(FUNCTIONS)==2, 'wrong removal scope')
 return dict(terrain=GEOMETRY,nativeRegion=REGION,signedRoute=SIGNED_ROUTE,authoredQuarryApron=QUARRY_APRON,mount=BLOCK,mountOffsetFromOriginalFace=.002,
  entity=ID.hex,tag=TAG,mountBoundsZY=extent,rotationYawPitch=[90,0],stockGlyphPixels=len(pts),eyes=eyes,signedUphillLeftTurn=turn,
  policyNegativeCases=5,autoscheduledFunctions=0,terrainBlocksChanged=0,gameLaunched=False,nativeClientVisualAcceptance=False)

def package():
 members={'pack.mcmeta':json.dumps({'pack':{'pack_format':48,'description':'PRIVATE / manual only: Cinderline Quarry face text'}})+'\n'}
 members.update({f'data/{N}/function/{k}.mcfunction':v+'\n' for k,v in FUNCTIONS.items()})
 require(not any('/tags/' in x or 'tick.' in x or 'load.' in x for x in members), 'scheduled function')
 def encode():
  f=io.BytesIO()
  with zipfile.ZipFile(f,'w') as z:
   for n,v in sorted(members.items()):
    m=zipfile.ZipInfo(n,(2026,1,1,0,0,0)); z.writestr(m,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
  return f.getvalue()
 packed=encode()
 require(packed == encode(), 'non-deterministic pack')
 require(hashlib.sha256(packed).hexdigest() == EXPECTED_PACK, 'candidate recipe drift')
 return packed

def build(terrain, client, route_proof, quarry_apron, out):
 proof=proofs(terrain, client, route_proof, quarry_apron)
 packed=package()
 proof['candidatePack']=EXPECTED_PACK
 out.mkdir()
 (out/'Cinderline-Apron-Manual-OFF.zip').write_bytes(packed)
 (out/'Face-Mount-Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 for arg in ('terrain', 'client', 'route-proof', 'quarry-apron', 'out'):
  parser.add_argument('--'+arg,required=True,type=Path)
 build(**vars(parser.parse_args()))
