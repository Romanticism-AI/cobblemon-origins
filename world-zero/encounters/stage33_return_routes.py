"""Exact historical return checkpoints bound to Stage33 review only.

Positions are distinct from a full authored route. Four lower-tier routes require the controller exit followed by
the independent exterior dry contact. Reedglass and Fulgar use their
interior combine/guardian witness before the controller exit. Capstones require all original ordered egress checkpoints.
No live movement, map repin or approval is expressed by this catalog.
"""
from hashlib import sha256
from math import hypot
import json

# site: (original guardian/egg qualification, ordered pads)
ROUTES = {
    'moraine': ('guardian', ((-1785,81,-1110,'andesite'),(-1786,81,-1110,'tuff'))),
    'reedglass': ('guardian', ((1509,69,672,'stone_bricks'),(1503,69,681,'polished_tuff'))),
    'cinderline': ('guardian', ((-1788,99,1269,'tuff'),(-1789,99,1269,'basalt'))),
    'iceglass': ('guardian', ((-1445,122,-1919,'cyan_terracotta'),(-1446,122,-1919,'andesite'))),
    'fulgar': ('guardian', ((2426,113,227,'tuff_bricks'),(2425,113,238,'tuff_bricks'))),
    'blackglass': ('guardian', ((-1175,101,2071,'tuff'),(-1175,101,2072,'blackstone'))),
    'whiteout': ('egg', ((-605,162,-2253,'polished_andesite'),(-605,162,-2243,'polished_andesite'),(-639,156,-2246,'andesite'),(-675,156,-2325,'andesite'),(-675,156,-2326,'andesite'),(-675,156,-2327,'polished_tuff'))),
    'thunderhead': ('egg', ((1918,138,-905,'polished_tuff'),(1935,138,-899,'polished_tuff'),(1956,137,-918,'polished_tuff'),(1962,137,-918,'polished_andesite'),(1963,137,-918,'tuff'))),
    'ashencrown': ('egg', ((195,161,2141,'smooth_basalt'),(195,163,2175,'tuff'),(171,164,2173,'tuff'),(147,164,2174,'tuff'),(126,164,2170,'tuff'),(105,165,2160,'tuff'),(104,165,2160,'obsidian'))),
}
def catalog_bytes():
    return json.dumps(ROUTES,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')
CATALOG_SHA=sha256(catalog_bytes()).hexdigest()
GEOMETRY_PROOF_SHA="0fd512cc052e3d2961a01a84dd9c51080e6cb60d4319b3739157c1d6c28b45ed"
def valid_marks(site,marks,qualification,observed):
    """Strict increasing native saved tick checkpoints with conservative
    displacement lower bound, not a proof of actual native movement."""
    if site not in ROUTES or type(qualification) is not int or type(observed) is not int:return False
    pads=ROUTES[site][1]
    if not isinstance(marks,list) or len(marks)!=len(pads) or any(type(t) is not int for t in marks):return False
    if not (qualification<=marks[0]<marks[-1]==observed and observed-qualification<12000):return False
    for a,b,t,u in zip(pads,pads[1:],marks,marks[1:]):
        if t>=u:return False
        # Both native samples may be 0.34 from their block centres.
        if hypot(max(0,abs(a[0]-b[0])-.68),max(0,abs(a[2]-b[2])-.68))>1.2*(u-t)+1e-8:return False
        if max(0,abs(a[1]-b[1])-.15)>1.25*(u-t)+1e-8:return False
    return True
