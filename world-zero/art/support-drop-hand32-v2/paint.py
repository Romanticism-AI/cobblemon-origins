"""Original hand-keyed 32px F061 and F074 material icons."""
from PIL import Image
from pathlib import Path
PAL={
 'd':'34312c','D':'4a3b34','o':'665045','p':'886748','q':'a78257','r':'c2a274','t':'e0c196',
 'v':'3e4e38','j':'557447','k':'759055','K':'9eb76e','L':'c6cf91',
 'x':'542f23','b':'764127','c':'a85b2b','a':'cc8034','A':'e6a34a','w':'f5c573','W':'ffe4a1',
 'e':'463d4a','s':'625363','m':'827187','h':'a499b0','i':'c8c4d0','I':'eee5e5',
 'g':'5b5156','n':'8f7e83','N':'bea6ac','P':'d9bfc2','f':'fbe3dc','F':'fff4da'
}
# Paired terracotta/loam plates. Fresh top lichen and dark exposed layers
# communicate soil: broad beveled slab, no potato/coin silhouette.
LOAM=[
 (5,10,'dddddddd'),
 (6,8,'ddvvjjKjjvvddd'),
 (7,6,'ddvjKKLKKkjjvvoddd'),
 (8,5,'dvjKKKKjkvjjKKjjvoOdd'),
 (9,5,'dvjKkKjvjjKKkjjvqppod'),
 (10,4,'dvjkkjvjjKKkjjvqppqrod'),
 (11,4,'dvjkjvjjkjjvoqqrrqppod'),
 (12,4,'dvjvjjjvvvoqqrqqpppoOd'),
 (13,5,'dvvoooqqrqqqqppppoodd'),
 (14,5,'dqqqqrrqqqqpppooooood'),
 (15,5,'dqqqpqqqqpppppoooDood'),
 (16,5,'drqrrrrrqqqqpppooDodd'),
 (17,6,'dpppqqqqppppppoooDodd'),
 (18,6,'dppppppppppooodDoodd'),
 (19,7,'dqqrrrrqqqqppooDoodd'),
 (20,7,'drqqqppppppppooDodd'),
 (21,8,'dpppppppoooodDodd'),
 (22,8,'dqrrrrqqqqpoDodd'),
 (23,9,'dqqppppppooDodd'),
 (24,10,'dppppooodDodd'),
 (25,11,'ddddddddddd'),
]
# Amber: a faceted asymmetric resin shard, two broad value bands, dark
# seed and a small fork of green emerging inside transparent honey.
AMBER=[
 (3,14,'xxx'),
 (4,12,'xxAwAxx'),
 (5,10,'xxAWWwAcxx'),
 (6,9,'xAWWwwwAacx'),
 (7,8,'xAWwwAAaaacx'),
 (8,7,'xAWwwAAAaaccx'),
 (9,6,'xAWwwwAAaAccbx'),
 (10,6,'xAwwAAkAAaAccbx'),
 (11,6,'xAwwAKkjAAAccbx'),
 (12,5,'xAwAAKkjaaAAaccbx'),
 (13,5,'xAwAAjkKjkAAAaccbx'),
 (14,5,'xAwwAajKkjAAaAccbx'),
 (15,5,'xAwwAAajKAAaaAccbx'),
 (16,5,'xAwAAAAjjAaaAaccbx'),
 (17,6,'xAwAAvvjvAaaAccbx'),
 (18,6,'xAWAAvvxjAaaAccbx'),
 (19,7,'xAwAAAAxAAaAccbx'),
 (20,7,'xAAwAAAAAAaAccbx'),
 (21,8,'xAAAwAAAAaAccbx'),
 (22,9,'xAAwAAAaAccbx'),
 (23,10,'xAwAAaaAccbx'),
 (24,11,'xAaaAAaccbx'),
 (25,12,'xaAAaccbx'),
 (26,13,'xaaaccbx'),
 (27,14,'xbbbbxx'),
 (28,15,'xxxxxx'),
]
# Felt tuft: overlapping short rounded fiber lobes gather around a
# pinched central lower knot, warm ivory lit off a dusty rose underside.
TUFT=[
 (5,13,'ggg'),
 (6,11,'ggFfg....ggg'),
 (7,10,'gFFFfPg..gFfg'),
 (8,9,'gFFFFffPg.gFFfg'),
 (9,8,'gFFffFfPPggFFFfg'),
 (10,6,'ggFFfFFFffPgFFfPg'),
 (11,5,'gFFFffFfFFffggFFfg'),
 (12,4,'gFFFffPffFffPgFFFfPg'),
 (13,4,'gFFffPPfFFFffPgFFfPg'),
 (14,3,'gFFFFfPPfFFffPggFfPPg'),
 (15,3,'gFFFffPPfFFffPPgFfPPPg'),
 (16,4,'gFFffPPNfFFFffPPgFPnPg'),
 (17,4,'gFFfPPNNfFFFffPPNffPPg'),
 (18,5,'gFfPPNNPfFffPPNNfPPg'),
 (19,6,'gffPPNNNfFffPNNPPPg'),
 (20,7,'gPPNNNfFfPPNNPPPg'),
 (21,8,'gPPNNPPffPNNPPg'),
 (22,9,'gnPPNNPffPNNPg'),
 (23,10,'gnnPPNPfPNNg'),
 (24,11,'gnnPNPPNNg'),
 (25,12,'gnnPNNng'),
 (26,13,'gnnnngg'),
 (27,14,'ggggg'),
]
# Thumb-worn concern stone. A smooth rounded lavender river pebble has a
# deliberate large concavity with its highlight inside, not a literal hole.
PEBBLE=[
 (6,11,'eeeeeeee'),
 (7,9,'eehhhiiihheee'),
 (8,7,'eehiiiiiiihhhhhee'),
 (9,6,'ehiiIIiiiiihhhhhme'),
 (10,5,'ehiiIIiihhhhhmhhhhhme'),
 (11,4,'ehiiIiiihhhhhmmmhhhmmse'),
 (12,4,'ehiiIiiihhhhmssshhhmmse'),
 (13,4,'ehiiiiiihhhhmsssshhmmse'),
 (14,4,'ehhiiiiihhhhmsssshhmmse'),
 (15,4,'ehhiiiihhhhhhmsshhmmmsse'),
 (16,4,'ehhiiihhhhhhmmmhhmmmmsse'),
 (17,5,'ehhhhihhhhmmmmmhmmmse'),
 (18,5,'ehhhihhhhhhmmmmmmmsse'),
 (19,6,'ehhhhhhhhhhmmmmmmsse'),
 (20,6,'ehhhhhhhmmmmmmmmssse'),
 (21,7,'ehhhhhhmmmmmmmmssse'),
 (22,8,'ehhhhhmmmmmmmssse'),
 (23,9,'ehhhhmmmmmmssse'),
 (24,10,'ehhmmmsssssse'),
 (25,11,'eeeeeeeeeee'),
]
# Use only manually keyed dark terracotta symbols; capitals here are dark.
PAL.update({'O':'503c34'})
ART={
 'drop_f061_loam_plate':LOAM,'drop_f061_sprout_amber':AMBER,
 'drop_f074_softfelt_tuft':TUFT,'drop_f074_worry_pebble':PEBBLE
}
def paint(rows):
 im=Image.new('RGBA',(32,32))
 for y,x,row in rows:
  for i,k in enumerate(row):
   assert 0<=x+i<32 and 0<=y<32
   if k!='.':im.putpixel((x+i,y),(*bytes.fromhex(PAL[k]),255))
 return im
if __name__=='__main__':
 for k,v in ART.items():paint(v).save(Path(__file__).with_name(k+'.png'))
