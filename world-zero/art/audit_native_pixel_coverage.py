"""Tag stock issuance, native-pixel study, and safe flat routing separately."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

from pixel_studio_actions import ACTION_STUDIES
from pixel_studio_archival_gear import ARCHIVAL_GEAR
from pixel_studio_components import COMPONENT_STUDIES
from pixel_studio_consumables import CONSUMABLE_STUDIES
from pixel_studio_drops import DROP_STUDIES
from pixel_studio_equipment import STUDIES as EQUIPMENT_STUDIES
from pixel_studio_materials import MATERIAL_STUDIES
from pixel_studio_prep import PREP_STUDIES
from pixel_studio_seed import STUDIES, glyph
from pixel_studio_tools_specimens import DAILY_STUDIES,TOOL_STUDIES
from swap_native_inventory_studies import ROUTES,EXTRA_ROUTES

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'qa'/'visual'))
from audit_inventory_sprites import runtime_issuers

ISSUER_SNAPSHOT='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
ISSUED={
 ('wooden_axe',423210):'stillwing_hand_axe',
 ('stick',423211):'frostpine_timber',
 ('paper',423212):'stillwing_repair_kit',
 ('iron_ingot',423214):'frostiron_ingot',
 ('shears',423230):'stormkeeper_shears',
 ('string',423231):'stormfern_fiber',
 ('wooden_pickaxe',423232):'ashford_pick',
 ('raw_copper',423233):'blackglass_copper',
 ('iron_ingot',423240):'frostiron_brace',
 ('paper',423241):'stormfern_wrap',
 ('paper',423242):'reedlock_poultice',
 ('copper_ingot',423243):'blackglass_rivet',
 ('copper_ingot',423244):'cistern_fitting',
}


def audit(snapshot):
    if sha256(snapshot.read_bytes()).hexdigest()!=ISSUER_SNAPSHOT:
        raise ValueError('exact historical named rehearsal required for this issuance audit')
    exact=runtime_issuers(snapshot)
    if set(exact)!=set(ISSUED):raise ValueError('literal issuer set drifted; do not guess coverage')
    all_studies=(*STUDIES,*MATERIAL_STUDIES,*EQUIPMENT_STUDIES,*COMPONENT_STUDIES,
                 *DROP_STUDIES,*TOOL_STUDIES,*DAILY_STUDIES,*ACTION_STUDIES,*CONSUMABLE_STUDIES,*PREP_STUDIES,
                 *ARCHIVAL_GEAR)
    by_name={id:(rows,palette) for id,_,rows,palette,_ in all_studies}
    if len(by_name)!=len(all_studies) or not set(ISSUED.values())<=set(by_name):
        raise ValueError('missing or reused study identity')
    routed={(base,cmd):id for id,base,cmd,_ in ROUTES+EXTRA_ROUTES}
    if len(routed)!=len(ROUTES+EXTRA_ROUTES) or any(ISSUED.get(pair)!=id and pair!=('bread',423245)
                                                  for pair,id in routed.items()):
        raise ValueError('optional flat art unexpectedly overlaps another item contract')
    checks=[]
    for (base,cmd),ident in ISSUED.items():
        img=glyph(*by_name[ident])
        checks.append({'item':ident,'carrier':base,'cmd':cmd,
                       'nativeStudyRGBA256':sha256(img.tobytes()).hexdigest(),
                       'optionalFlatSpriteRoute':(base,cmd) in routed,'clientTested':False})
    return {'schema':'origins/native-pixel-literal-issuer-coverage/1','snapshotSha256':ISSUER_SNAPSHOT,
            'literalHistoricalIssuerSubset':len(checks),'draftsForAllLiteralIssuers':True,
            'allNativeStudies':len(all_studies),'issuedFlatOptionalSubset':sum(x['optionalFlatSpriteRoute'] for x in checks),
            'separatePrivateRecipeOption':{'name':'Trail Cake','carrier':'bread','cmd':423245},
            'notACompleteRuntimeRegistry':True,'productionOrClientVerified':False,'items':checks}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('snapshot',type=Path);a=p.parse_args()
    print(json.dumps(audit(a.snapshot),indent=2))
