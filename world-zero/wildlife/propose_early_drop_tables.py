"""Draft exactly 13 missing Stage II drop tables, never extend the runtime catalog."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re

from audit_rare_drop_cadence import cadence
from canonical_drop_tables import compile_tables


# family, species, common, chance, source, rare, chance, source, economy notes.
# A source confirms a name only. Every quantity, rarity assignment and use here is proposed.
ROWS = (
    ('F001','geodude','Rock Fragment',75,'catalog shared','Basalt Knuckle',5,'archived art',
     'Loose mineral is familiar shared salvage; knuckle supports an optional shield ornament.'),
    ('F002','igglybuff','Soft Down',66,'new proposal','Harmonic Filament',6,'new proposal',
     'Light common filler; a distinct filament for a microphone trim, never the approved microphone itself.'),
    ('F003','magikarp','Magikarp Scale',70,'archived art','Currentbright Scale',5,'new proposal',
     'Ordinary scale goes to side crafting; the polished variant is a cosmetic trophy, not a fishing unlock.'),
    ('F004','pidgey','Amber Plumage',75,'approved name and catalog shared','Colored Feather',6,'approved name',
     'Keep Amber Plumage common as in the exact catalog; this rare assignment does not revive Dawn Quill.'),
    ('F005','psyduck','Water Essence',75,'catalog shared','Psyduck Bill',5,'archived art',
     'Keep useful Water Essence interchangeable; archive bill is only a historical label, not an issued ID.'),
    ('F006','rattata','Rat Tail',70,'archived art','Escape Fang',5,'new proposal',
     'Tail is a modest common reward; leave the rare separate from Run Away, Focus Energy and Super Fang.'),
    ('F007','abra','Dream Dust',70,'catalog shared','Rift Splinter',6,'new proposal',
     'Reuse existing shared dream stock; the rare is separate from Rift Ring, Rift Scepter and Blink.'),
    ('F008','bergmite','Glacial Shard',75,'approved name and catalog shared','Permafrost Core',5,'archived design reference',
     'Preserve the corrected shared Glacial Shard; do not alias Ice Splinter or use the core to unlock survival.'),
    ('F009','buizel','Water Essence',75,'catalog shared','Float Sac',5,'archived design reference',
     'Remain compatible with elemental crafting decisions later; the item is not the archived Neck Float or boots.'),
    ('F010','chingling','Chime Tongue',65,'archived art','Resonant Orb',6,'historical drop note',
     'Separate old clapper label from the resonant keepsake; no required sacrifice to unlock party support.'),
    ('F011','cleffa','Meadow Fiber',70,'catalog shared','Fallen Star',6,'historical drop note',
     'Common side crafting is independent of the star; an optional journal specimen is enough of a sink.'),
    ('F012','frillish','Water Essence',75,'catalog shared','Abyssal Spool',5,'new proposal',
     'Use a common aquatic reagent and optional spectral trim, not the Wraithsilk Mantle itself.'),
    ('F013','hoothoot','Silent Plumage',70,'catalog shared','Nocturne Lens',6,'new proposal',
     'The lens can represent a collection goal without being Nightglass Visor or gating targeting or any skill.'),
)
SOURCES = {'catalog shared', 'archived art', 'new proposal', 'approved name and catalog shared',
           'approved name', 'archived design reference', 'historical drop note'}


def proposal(raw):
    profiles=compile_tables(raw)  # validates immutable v0.22 bytes; no catalog mutation
    missing={p.family for p in profiles.values() if not p.drops}
    if missing!={f'F{i:03}' for i in range(1,14)} or missing!={r[0] for r in ROWS} or len(ROWS)!=13:
        raise ValueError('Unexpected reviewed coverage; refuse to substitute or duplicate a row')
    old={d.name.casefold(): (d.name,d.category) for p in profiles.values() for d in p.drops}
    draft={}
    output=[]
    for family,species,common,cp,cs,rare,rp,rs,note in ROWS:
        profile=profiles.get('cobblemon:'+species)
        if profile is None or profile.family!=family or cp not in (65,66,70,75) or rp not in (5,6):
            raise ValueError('Unexpected species or proposal cadence')
        rows=[]
        for label,rate,source,category in (
            (common,cp,cs,'common_shared' if 'catalog shared' in cs else 'common_specific'),
            (rare,rp,rs,'rare_signature')):
            ident=label.casefold()
            if source not in SOURCES or not re.fullmatch(r"[A-Za-z][A-Za-z -]{1,50}",label):
                raise ValueError('Invalid proposal label or source')
            memo=(label,category)
            if category=='common_shared':
                if old.get(ident)!=memo:
                    raise ValueError('Shared reagent must match its exact catalog category and spelling')
            elif ident in old or ident in draft:
                raise ValueError('Proposed distinct item collides with existing catalog or proposals')
            draft[ident]=memo
            rows.append({'name':label,'chance_pct':rate,'units':1,'category':category,'name_basis':source})
        output.append({'family':family,'species':profile.native_id,'catalog_realms':list(profile.realms),
                       'drops':rows,'first_rare_by_eligible_victories':cadence(rp),'optional_use_rationale':note})
    return {'schema':'origins/early-drop-proposals/1','catalog_sha256':sha256(raw).hexdigest(),
            'canonical_tables_unchanged':len(profiles)-len(missing),'new_proposed_rows':len(output),
            'names_and_rates_distinct_from_catalog_approval':True,'progression_requires_rare':False,
            'native_ids_assigned':False,'native_grants_enabled':False,'native_eligibility_measured':False,
            'scope':'Sources support names only. Percentages are illustrative independent rolls per eligible victory, not telemetry.',
            'balancing_rationale':'5% matches most reviewed signatures; 6% is a small optional collection concession, not evidence of encounter scarcity. Commons share existing names when useful; proposed sinks are unlocked cosmetics or side crafting only.',
            'rows':output}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--catalog',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    a=p.parse_args()
    with a.catalog.open('rb') as f:
        report=proposal(f.read(2_000_001))
    with a.out.open('x') as out:
        json.dump(report,out,indent=2,ensure_ascii=False,allow_nan=False)
        out.write('\n')
