"""Validate the three independent end-to-end native travel receipts."""
from argparse import ArgumentParser
from pathlib import Path
import json

HOSTED='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
EXPECTED={
    'articuno':{'goal':'Stillwing Sanctuary','edges':1539,'border':259,'ups':43,'downs':3,'profile':[1,1,3,1,0]},
    'zapdos':{'goal':'Stormlee Sanctuary','edges':1337,'border':394,'ups':26,'downs':23,'profile':[2,2,2,1,0]},
    'moltres':{'goal':'Emberwell Sanctuary','edges':1616,'border':484,'ups':39,'downs':11,'profile':[3,3,4,1,0]},
}


def validate(realm,d):
    expected=EXPECTED[realm]
    def need(k,msg):
        if not k:raise ValueError(f'{realm}: {msg}')
    need(isinstance(d,dict) and d.get('schema')=='origins/vanilla-bot-gameplay/1'
         and d.get('sourceZipSha256')==HOSTED and d.get('scope')==f'archive-walk-to-{realm}-home-only'
         and d.get('runtime')=='vanilla-java-1.21.1' and d.get('transport')=='loopback-disposable-offline'
         and d.get('microsoftAuthenticated') is False and d.get('cobblemonLoaded') is False,
         'wrong exact source, mode, or recorded transport')
    proof=d['checks']['archiveBorderHike']
    need(d.get('passes') is True and d.get('cleanStop') is True
         and proof.get('fullArchiveToSanctuaryVerified') is True
         and proof.get('scope')==f'Threshold Archive to {expected["goal"]} and back'
         and proof.get('realm',realm)==realm and proof.get('forcedCorrections')==0
         and proof.get('setupTeleport')==[-89.5,76,-100.5], 'did not pass the full native walk')
    need(proof.get('profileBefore')==expected['profile']==proof.get('profileAfter'),
         'real class/realm/XP record mismatch')
    edges=expected['edges']
    witnesses=0
    for label,jumps,edge in (('outward',expected['ups'],expected['border']),
                             ('returned',expected['downs'],edges-expected['border']+1)):
        segment=proof[label]
        marks=segment['serverMarkers']
        need(segment['walkedEdges']==edges and segment['walkedCells']==edges+1 and segment['jumps']==jumps,
             f'{label} coverage mismatch')
        need(isinstance(marks,list) and len(marks)>=20 and all(type(i) is int and 0<i<=edges for i in marks)
             and marks==sorted(set(marks)) and marks[-1]==edges and edge in marks and edge-1 in marks,
             f'{label} lacks exact ordered border and endpoint witnesses')
        witnesses+=len(marks)
    return {'sanctuary':expected['goal'],'walked_per_direction':edges,'jumps_outward':expected['ups'],
            'jumps_on_return':expected['downs'],'native_stance_witnesses':witnesses}


def summarize(inputs):
    if set(inputs)!=set(EXPECTED):raise ValueError('Exactly one distinct receipt per realm')
    results={realm:validate(realm, inputs[realm]) for realm in EXPECTED}
    return {'schema':'origins/verified-native-full-realm-hikes/1','source_archive_sha256':HOSTED,'realms':results,
            'total_grounded_route_edges':2*sum(v['walked_per_direction'] for v in results.values()),
            'total_native_stance_witnesses':sum(v['native_stance_witnesses'] for v in results.values()),
            'authentic_microsoft_sessions_tested':False,'cobblemon_combat_tested':False,'client_rendered':False,
            'only_certifies':'Actual Adventure protocol movement: one initial declared placement then each entire dry route both directions.'}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in EXPECTED:p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args()
    print(json.dumps(summarize({r:json.loads(getattr(a,r).read_text()) for r in EXPECTED}),indent=2))
