"""Review two Scoria work faces on existing terrain, without emitting hosts/runtime."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile
from zlib import decompress

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/'platform'))

from offline_anvil import parse_chunk
from blackglass_copper_hosts import (FIELD_JOB_SHA, FIELD_PROOF_SHA, NODES, ORE,
                                    evaluate, load_field)
from canonical_blackglass import COOLDOWN, HITS, LEASE, WEAR, build as runtime
from ashford_ember_scrape import navigate
from scoria_foothills import ASH_GATE, EMBER_GATE

# Surveyed off the published route spine on existing source columns. The pool
# annotations are candidates for future shared authority; this audit installs
# no host, issues nothing, and does not decide a rotation or add a stock slot.
CANDIDATES = (
    ('ember_fan_apron',(-994,88,655),(-995,88,655),'minecraft:tuff'),
    ('calcite_tail',(-1019,95,726),(-1018,95,726),'minecraft:calcite'),
)
SUGGESTED_POOLS = {'ember_fan_apron':'dry_fan','calcite_tail':'calcite_rib'}
AIR = 'minecraft:air'
REVIEWED_REHEARSAL_SHAS = frozenset((
    'edf83174c81ecc372ed3e0a6c9a34b5420af8883395c769edaf7422c8fac02cf',
    '865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6',
))



def xy(p):
    return p[0],p[2]


def reader(zipfile):
    regions = {}
    chunks = {}
    def block(point):
        x,y,z=point
        cx,cz=x//16,z//16
        if (cx,cz) not in chunks:
            region=(cx//32,cz//32)
            if region not in regions:
                regions[region]=zipfile.read(f'ORIGINS-Private-Rehearsal/region/r.{region[0]}.{region[1]}.mca')
            raw=regions[region]
            i=4*((cx%32)+32*(cz%32))
            sector=int.from_bytes(raw[i:i+3],'big')
            off=sector*4096
            size=int.from_bytes(raw[off:off+4],'big')
            if sector<2 or size<2 or raw[off+4]!=2 or size>raw[i+3]*4096-4:
                raise ValueError('Missing or invalid reviewed Anvil chunk')
            chunks[cx,cz]=parse_chunk(decompress(raw[off+5:off+4+size]),cx,cz)
        return chunks[cx,cz].get((x%16,y,z%16),AIR)
    return block


def compare_block(source,world,point):
    expected=source.get(point,AIR)
    if world(point)!=expected:
        raise ValueError(f'Exported Anvil differs from authored Scoria at {point}: {world(point)} vs {expected}')
    return expected


def audit(root,rehearsal):
    rehearsal_sha=sha256(rehearsal.read_bytes()).hexdigest()
    if rehearsal_sha not in REVIEWED_REHEARSAL_SHAS:
        raise ValueError('Expected an exact reviewed rehearsal for this Blackglass survey')
    fields=root/'fields-six' if (root/'fields-six').is_dir() else root/'fields'
    source,spine,mask=load_field(fields/'Scoria-Foothills-Sparse-Job.json',
                                 fields/'Scoria-Foothills-Proof.json',
                                 root/'continent/Continental-Masks.json.gz')
    old,baseline=evaluate(source,spine)
    all_sites,with_hosts=evaluate(source,spine,NODES+CANDIDATES)
    if with_hosts!=baseline or all_sites[:len(old)]!=old:
        raise ValueError('Candidate placement changes the existing access metrics')
    try:
        runtime(all_sites)
    except ValueError as error:
        if str(error)!='Require the three reviewed Scoria nodes':
            raise
    else:
        raise ValueError('Current exact private runtime unexpectedly accepted independent productive slots')
    candidates=all_sites[len(old):]
    labels={EMBER_GATE:'Ember Scrape',ASH_GATE:'Ashford',**{p['standing_feet']:p['id'] for p in candidates}}
    placed=source|{p['host']:ORE for p in all_sites}
    blocked=frozenset(xy(p) for _,host,stance,_ in NODES for p in (host,stance))
    blocked|=frozenset(xy(p['host']) for p in candidates)
    routes=[]
    with ZipFile(rehearsal) as archive:
        world=reader(archive)
        for p in candidates:
            p['proposal_shares_existing_slot']=SUGGESTED_POOLS[p['id']]
            for prefix,cell in (('host',p['host']),('stance',p['standing_feet'])):
                x,y,z=cell
                if xy(cell) in spine:
                    raise ValueError('Alternate face or stance overlaps the promoted route spine')
                base=p['host_base' if prefix=='host' else 'standing_floor']
                if compare_block(source,world,(x,y-1,z))!=base:
                    raise ValueError('No exact exported candidate floor')
                if any(compare_block(source,world,(x,y+i,z))!=AIR for i in range(3)):
                    raise ValueError('Candidate requires terrain clearance or replacement')
            p['actual_export_air_before_placement']=True
        apron,tail=(p['standing_feet'] for p in candidates)
        for a,b in ((EMBER_GATE,apron),(apron,tail),(tail,EMBER_GATE),(tail,ASH_GATE)):
            outbound=navigate(placed,a,b,blocked)
            inbound=navigate(placed,b,a,blocked)
            for x,y,z in set(outbound+inbound):
                for dy in (-1,0,1):
                    compare_block(source,world,(x,y+dy,z))
                if source.get((x,y-1,z),AIR)==AIR or (x,y,z) in source or (x,y+1,z) in source:
                    raise ValueError('Walking witness relied on an unplaced host or overlapped terrain')
            routes.append(dict(start=labels[a],end=labels[b],outbound_steps=len(outbound)-1,
                               inbound_steps=len(inbound)-1,exported_outbound=outbound,exported_inbound=inbound))
    return dict(status='offline alternate work faces only; no runtime or stock slots added',
                region='Moltres / Scoria Foothills', rehearsal_sha256=rehearsal_sha,
                source_pins=dict(scoria_job=FIELD_JOB_SHA,scoria_proof=FIELD_PROOF_SHA,territorial_mask=mask),
                original_approved_slots_unchanged=len(old), original_cross_field_steps=baseline,
                counterfactual_cross_field_steps_all_faces_present=with_hosts,
                sites=candidates, routes_avoiding_all_existing_work_stances_and_hosts=routes,
                stock_comparison=dict(current=3,independent_five_candidate=5,shared_pool_option=3,
                    stack_per_harvest=1,hits=HITS,uses=WEAR,shared_lease_ticks=LEASE,cooldown_ticks=COOLDOWN,
                    ore_for_two_basic_fittings=6,successful_harvests_for_two_initial_repairs=8,
                    new_independent_nodes_would_still_require_renewals=3),
                server_tested=False, player_tested=False, terrain_changed=False, host_placed=False)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--evidence-root',type=Path,required=True)
    p.add_argument('--rehearsal',type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(audit(a.evidence_root,a.rehearsal),ensure_ascii=False,indent=2))
