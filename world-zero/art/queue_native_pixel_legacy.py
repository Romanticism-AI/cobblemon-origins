"""Editorial work queue for the pinned 0.12 archive. Not an issuer list."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from export_native_pixel_studio import GROUPS
from pixel_studio_consumables import ARCHIVED_IDENTITIES
from pixel_studio_prep import PREP_ARCHIVE

LEGACY='9f4efb71eee187c6d3c4e51e256f48434ee4fd1cdc73fac57f07f704cea19d4e'
ARCHIVED_WITH_NATIVE_STUDY={
    **ARCHIVED_IDENTITIES,**PREP_ARCHIVE,'basalt_knuckle':430011,'rat_tail':430021,
    'squirtle_hull':430061,'hot_fur':430751,'snowroot_tusk':430311,
    'spectral_wick':430461,'ice_filament':430491,'raven_down':430701,'pond_leaf':430871,
    'pico_de_psyduck':430041,'chime_tongue':430481,'escama_de_magikarp':430251,'rust_quill':430131,
    'piel_en_espiral_de_poliwag':430241,'coal_ember':430841,'seedling_bark':430741,'rose_dew':430671,
    'wind_crest':430401,'snake_tail':430171,'flotador_cervical':430411,'ice_splinter':430331,'iron_scute':430521,
}
PRIORITIES=('base-family-drop','entry-craft-consumable-node','secondary-drop',
            'evolved-family-drop','later-craft-consumable-node')


def editorial_group(entry):
    kind,stage=entry['kind'],entry['stage']
    if kind=='drop':return PRIORITIES[0 if stage==1 else 3]
    if kind=='secondary':return PRIORITIES[2]
    if kind in ('component','node','consumable'):return PRIORITIES[1 if stage==1 else 4]
    raise ValueError('unexpected archived category')


def report(legacy_path):
    raw=legacy_path.read_bytes()
    if sha256(raw).hexdigest()!=LEGACY:raise ValueError('exact legacy catalog required')
    dl=json.loads(raw)
    if len(dl['items'])!=283 or len(dl['gear'])!=12:raise ValueError('archive scale changed')
    all_studies={name for group in GROUPS.values() for name,*_ in group}
    if not set(ARCHIVED_WITH_NATIVE_STUDY)<=all_studies:raise ValueError('declared missing native study')
    by_cmd={v:k for k,v in ARCHIVED_WITH_NATIVE_STUDY.items()}
    if len(by_cmd)!=len(ARCHIVED_WITH_NATIVE_STUDY):raise ValueError('duplicate archival artwork claim')
    items=sorted(dl['items'].values(),key=lambda p:(PRIORITIES.index(editorial_group(p)),p['cmd']))
    source_ids={p['cmd'] for p in items}
    if not set(by_cmd)<=source_ids:raise ValueError('archived art proof did not resolve to a real ID')
    grouped={}
    for cat in PRIORITIES:
        rows=[e for e in items if editorial_group(e)==cat]
        done=[e for e in rows if e['cmd'] in by_cmd]
        grouped[cat]={'candidateCount':len(rows),'newStudyCount':len(done),
                      'remainingForNewStudy':len(rows)-len(done)}
    return {'schema':'origins/native-legacy-sprite-editorial-queue/1','exactCatalogSha256':LEGACY,
            'semanticItemCount':len(items),'gearRecordsExcluded':len(dl['gear']),
            'statesExcluded':'gear actions, wayfinding, current/offline optional producers',
            'approvedForAnyUseCount':None,'automaticArtPromotion':False,'studiesWithExactArchivedIdentity':len(by_cmd),
            'groupCounts':grouped,'items':[{'identity':e['cmd'],'sourceName':e['name'],'sourceKind':e['kind'],
                    'sourceStage':e['stage'],'species':e.get('species'),'group':editorial_group(e),
                    'newNativeStudy':by_cmd.get(e['cmd']),'newStudyApproved':False,'installed':False}
                   for e in items]}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('legacy_catalog',type=Path)
    p.add_argument('--summary-only',action='store_true')
    a=p.parse_args()
    out=report(a.legacy_catalog)
    if a.summary_only:out.pop('items')
    print(json.dumps(out,ensure_ascii=False,indent=2))
