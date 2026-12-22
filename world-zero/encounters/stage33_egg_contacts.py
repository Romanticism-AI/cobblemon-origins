"""Three distinct Stage33 capstone two-seat ritual contacts, source only.

These are existing architectural symbols on exact authored terrain: not
Pokémon eggs, actual boss proof, faction ownership, a grant or activation.
"""
import json
from hashlib import sha256
# site: (target contact, adjacent exact block witnesses, two personal feet/support)
CONTACTS={
 'whiteout':((-598,165,-2255,'packed_ice'),((-598,166,-2255,'calcite'),(-598,164,-2255,'air')),
             ((-600,162,-2256,'polished_andesite'),(-600,162,-2254,'polished_andesite'))),
 'thunderhead':((1917,141,-909,'copper_block'),((1917,140,-909,'basalt'),(1917,142,-909,'air')),
                ((1915,140,-910,'polished_tuff'),(1915,140,-908,'polished_tuff'))),
 'ashencrown':((204,162,2147,'calcite'),((204,161,2147,'polished_tuff'),(204,163,2147,'air')),
                ((201,161,2146,'obsidian'),(201,161,2148,'blackstone'))),
}
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')
CONTACTS_SHA=sha256(canonical(CONTACTS)).hexdigest()

CONTACT_GEOMETRY_SHA="a2e97224d0861abff06e3484732defa088ed88f5e6dcb815185d1ec9fbc1522c"
