"""Independent F075 inventory concept. Every pixel manually laid by row.
No vector rasterizer, resampling, blur, or procedural pattern creation.
"""
from PIL import Image
from pathlib import Path
PAL={
 'd':'29262d','D':'342e3b','e':'4a414e','s':'5c505c','m':'72606a','h':'88717b','l':'a48b91',
 'o':'49343a','p':'69484a','q':'8d5b54','r':'ac775e','t':'cca282','a':'e4c6a0','w':'f1dfbc',
 'x':'1e1b22','y':'2a232a','z':'39303a','g':'4c3b3b','b':'74554d','c':'a47868','v':'c3a397'
}
# Dusk Soot: a low pile of charcoal flakes and dusk-colored dust. Broad
# low silhouette, broken layered facets, three clustered values instead
# of a uniform purple mound.
SOOT=[
 (11,16,'dd'),
 (12,14,'ddmmed'),
 (13,12,'ddehmmedd'),
 (14,11,'dehhmmssedd'),
 (15,10,'dhhmmsseeedd...dd'),
 (16,9,'dhmmssseeeddd.ddsed'),
 (17,7,'ddehmseeeddddddhmsdd'),
 (18,6,'dehmsseeddhmsseeedddd'),
 (19,5,'dmmmseeddhmmssseeeddsedd'),
 (20,4,'dhesseeedmmsseeedhmsesedd'),
 (21,3,'deeeeddeeeseeedmmssseeedd'),
 (22,3,'deddmmseeeeddhmmseeeddded'),
 (23,2,'ddeemmmsseedeeedddseeeeddd'),
 (24,3,'deeeddddddddeddddsedddddd'),
 (25,4,'ddeddeeeeeedddddeedddddd'),
 (26,7,'ddddddddddddddddddd'),
]
# Actual tapered, angled, mineralized open horn. Facing upper left, deep
# aperture is charcoal shaded, inner rim light sandstone; below the rim
# broad dark basalt folds and chipped mineral ridge, not a copy of
# the stock goat horn. The tip is cut, not a circle or isolated shard.
HORN=[
 (3,7,'dddddddd'),
 (4,5,'ddttaaaattdd'),
 (5,4,'dtawwwwaaattdd'),
 (6,3,'dtwwtaootawaartdd'),
 (7,3,'dwwtoxxyyprwaartdd'),
 (8,3,'dtwoxxxyyyprtaqrqdd'),
 (9,3,'dttoxxyyyyygctaqqpd'),
 (10,4,'dtaoyyyyyygqtqqppd'),
 (11,4,'dtatozzyygbtqqpppd'),
 (12,5,'dttaotzgbqrqqppogd'),
 (13,6,'drrtacbcrqqpppogdd'),
 (14,7,'drrcrrqqqpppogddd'),
 (15,8,'dqqqccqqpppogded'),
 (16,9,'dqqrrqpppogdeed'),
 (17,10,'dqqqpppogdeehd'),
 (18,11,'dqqqppgdeehmd'),
 (19,12,'dqqppgdeehmmed'),
 (20,13,'dqqpgdehmmssed'),
 (21,14,'drqpgdehmsseed'),
 (22,15,'drrpgdemsseed'),
 (23,16,'drqpgdmsseedd'),
 (24,17,'drqpgdeeeddd'),
 (25,18,'dqqpgdeddd'),
 (26,19,'dqpgdeddd'),
 (27,20,'dpgddddd'),
 (28,21,'dddddd'),
]

def paint(rows):
 im=Image.new('RGBA',(32,32))
 for y,x,row in rows:
  for j,k in enumerate(row):
   assert 0<=x+j<32 and 0<=y<32
   if k!='.':im.putpixel((x+j,y),(*bytes.fromhex(PAL[k]),255))
 return im
if __name__=='__main__':
 out=Path(__file__).parent
 for name,art in [('drop_f075_dusk_soot',SOOT),('drop_f075_hollow_hornstone',HORN)]:
  paint(art).save(out/(name+'.png'))
