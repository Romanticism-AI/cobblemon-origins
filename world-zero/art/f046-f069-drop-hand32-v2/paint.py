"""Original manually keyed 32px item material studies."""
from PIL import Image
from pathlib import Path
PAL={
 'd':'3d2d32','e':'59404a','s':'815058','m':'9e6564','h':'c68b7c','a':'e2ad90','A':'f5c9a0',
 'x':'3b362c','b':'60503a','c':'8e744a','g':'b69a65','G':'dac187','W':'f3dfac',
 'o':'342e36','p':'534b4b','q':'766861','r':'a0927c','t':'c7bba2','w':'e0d3b5','v':'867954','V':'ad925f',
}
# Dense Sinew: a cut thick fleshy paired tendon, compact braided bands where
# two load-bearing muscle fascicles overlap. Dry ends, restrained reds.
SINEW=[
 (4,19,'dddd'),
 (5,17,'ddhadd'),
 (6,16,'dhaaamsd'),
 (7,15,'dhaammsed.ddd'),
 (8,14,'dhammmsseddhadd'),
 (9,13,'dhammmssedhaamsd'),
 (10,12,'dhammmssdhaammsd'),
 (11,11,'dhammmmshaammsed'),
 (12,10,'dhammmshammmssed'),
 (13,9,'dhammmshammmssed'),
 (14,9,'dhaamshammmssed'),
 (15,8,'dhammsdhaammsed'),
 (16,8,'dhammmsdhaamsed'),
 (17,7,'dhaammsshammsed'),
 (18,7,'dhammmshammsed'),
 (19,6,'dhammsdhaamsed'),
 (20,6,'dhammsdhaamsed'),
 (21,6,'dhammsdhaamsed'),
 (22,6,'dhaaamshammsed'),
 (23,6,'dhaaamshammsed'),
 (24,7,'dAaaamshamsed'),
 (25,7,'dhaammsamsed'),
 (26,8,'ddmmsmsseed'),
 (27,10,'ddddddddd'),
]
# Tension Fiber: long golden double-strand cable curled back on itself.
# Negative loop distinguishes it from the fleshy Sinew bundle.
FIBER=[
 (3,20,'xxx'),
 (4,17,'xxxGGxxx'),
 (5,15,'xxGWWGGcxx'),
 (6,14,'xGWWGgcgcxx'),
 (7,13,'xGWGgcxxcgx'),
 (8,12,'xGWGcx...cgx'),
 (9,11,'xGWGcx....cgx'),
 (10,10,'xGWGcx.....cgx'),
 (11,9,'xGWGcx......cgx'),
 (12,8,'xGWGcx......cgx'),
 (13,8,'xGWGcx......Gcx'),
 (14,7,'xGWGcx......Gcx'),
 (15,7,'xGWGcx.....Ggcx'),
 (16,7,'xGWGcx....Ggcx'),
 (17,7,'xGWGcx...Ggcx'),
 (18,7,'xGWGcx..Ggcx'),
 (19,7,'xGWGcx.Ggcx'),
 (20,7,'xGWGcxGgcx'),
 (21,7,'xGWWGgGcx'),
 (22,7,'xGGWWGgcx'),
 (23,8,'xGGWWgcx'),
 (24,9,'xGWGGcx'),
 (25,8,'xGWcxGgcx'),
 (26,7,'xGGcx.xGgcx'),
 (27,7,'xGcx...xGgcx'),
 (28,8,'xxx.....xxxx'),
]
# Scree Chip: a thin angular fractured slate with uneven fresh split edge,
# cool stone planes, sharp taper; NOT a rounded pebble.
SCREE=[
 (4,20,'ooo'),
 (5,18,'ootto'),
 (6,16,'oowtto'),
 (7,14,'oowttrpo'),
 (8,12,'oowttrrpo'),
 (9,10,'oowtttrrppo'),
 (10,8,'oowtttrrrppqo'),
 (11,7,'owtttrrrppqqqo'),
 (12,6,'owtttrrrppqqqpo'),
 (13,5,'owtttrrrppqqqqpo'),
 (14,4,'owttrrrppqppqqpo'),
 (15,4,'owttrrrppqppppo'),
 (16,5,'ottrrrpppqqppo'),
 (17,6,'otrrrppqqqppo'),
 (18,7,'orrrppqqqppo'),
 (19,8,'orrppqqqppo'),
 (20,9,'orppqqqppo'),
 (21,10,'opqqqqppo'),
 (22,11,'opqqqqpo'),
 (23,12,'opqqqpo'),
 (24,13,'oppqpo'),
 (25,14,'oppo'),
 (26,15,'ooo'),
]
# Keystone Nodule: rough keystone wedge embedded in metamorphic shell,
# broad pale central load-bearing seam, brown iron stain on lower facet.
KEYSTONE=[
 (5,11,'ooooooooo'),
 (6,9,'oootttttrrroo'),
 (7,8,'oowwwttttrrrpoo'),
 (8,7,'owwwttttrrrqpppo'),
 (9,6,'owwtttttrrrqqpppo'),
 (10,5,'owwtttttrrrrqqpppo'),
 (11,4,'owwtttrrrrqqqqppppo'),
 (12,4,'ottttqtrrrrrqqppppo'),
 (13,3,'otttqowwwtttrqpppppo'),
 (14,3,'ottrqowwwtttrqpppppo'),
 (15,3,'ottrqowwttttrqpppppo'),
 (16,4,'otrrqowwtttrqppppoo'),
 (17,4,'otrrqowtttrqqppppoo'),
 (18,4,'otrrqowtttrqqppppoo'),
 (19,5,'orrqowtttrqqpppoo'),
 (20,5,'orqqottrrqqpppoo'),
 (21,6,'oqrqotrrqqpppoo'),
 (22,7,'orqqoqrqqpppoo'),
 (23,8,'orqqqqqqpppoo'),
 (24,9,'oqrVVvvqppoo'),
 (25,10,'oqVVvvppoo'),
 (26,11,'oqvvppoo'),
 (27,12,'ooooooo'),
]
ART={'drop_f046_dense_sinew':SINEW,'drop_f046_tension_fiber':FIBER,'drop_f069_scree_chip':SCREE,'drop_f069_keystone_nodule':KEYSTONE}
def paint(rows):
 im=Image.new('RGBA',(32,32))
 for y,x,row in rows:
  for i,k in enumerate(row):
   assert 0<=x+i<32 and 0<=y<32
   if k!='.':im.putpixel((x+i,y),(*bytes.fromhex(PAL[k]),255))
 return im
if __name__=='__main__':
 for k,v in ART.items():paint(v).save(Path(__file__).with_name(k+'.png'))
