"""Build/stage the exact authored art, optionally for a fresh private Java 1.21.1 review."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo

from run_native_capture import prepare_project
from stage_visual_save import stage

ART = Path(__file__).resolve().parents[2] / 'art'
sys.path.insert(0, str(ART))
import boulder_mace
import nightglass_visor
import wraithsilk_mantle

NAMESPACE = 'origins_art_qa'
PACK_NAME = 'ORIGINS-Local-Item-Art-QA-1.21.1.zip'
PAPER = {'parent':'minecraft:item/generated','textures':{'layer0':'minecraft:item/paper'}}
FALLBACK = f'{NAMESPACE}:item/plain_paper'
PACK_FORMAT = 34
ASSETS = (
    (12012001, boulder_mace, 'model'), (12012003, boulder_mace, 'sprite'),
    (12012005, nightglass_visor, 'model'), (12012007, nightglass_visor, 'sprite'),
    (12012009, wraithsilk_mantle, 'model'), (12012011, wraithsilk_mantle, 'sprite'),
)


def json_bytes(value):
    return (json.dumps(value, indent=2)+'\n').encode()


def override(number, target):
    return {'predicate': {'custom_model_data': number}, 'model': target}


def files():
    result = {'pack.mcmeta':json_bytes({'pack':{'pack_format':PACK_FORMAT,
        'description':'ORIGINS local item art QA only • Java 1.21.1'}})}
    stack_models = []
    authored = {module: module.build() for module in dict.fromkeys(row[1] for row in ASSETS)}
    for number,module,kind in ASSETS:
        base = f'assets/{module.NS}'
        model_ref = f'{module.NS}:item/{module.ID}'
        if kind == 'model':
            _,model,atlas,_ = authored[module]
            result[f'{base}/models/item/{module.ID}.json'] = json_bytes(model)
            result[f'{base}/textures/item/{module.ID}.png'] = atlas
            target = model_ref
        else:
            _,_,_,sprite = authored[module]
            sprite_id = f'{module.ID}_sprite'
            result[f'assets/{NAMESPACE}/textures/item/{sprite_id}.png'] = sprite
            result[f'assets/{NAMESPACE}/models/item/{sprite_id}.json'] = json_bytes({
                'parent':'minecraft:item/generated','textures':{'layer0':f'{NAMESPACE}:item/{sprite_id}'}})
            target = f'{NAMESPACE}:item/{sprite_id}'
        # Legacy thresholds are >=, evaluated from the last entry. The next
        # integer resets to unchanged paper so no unassigned ID displays our art.
        stack_models.extend((override(number,target),override(number+1,FALLBACK)))
    result['assets/minecraft/models/item/paper.json'] = json_bytes({**PAPER,'overrides':stack_models})
    result[f'assets/{NAMESPACE}/models/item/plain_paper.json'] = json_bytes(PAPER)
    return result


def package():
    stream = BytesIO()
    with ZipFile(stream,'w') as out:
        for name,data in sorted(files().items()):
            entry = ZipInfo(name,(2026,1,1,0,0,0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            # Stored entries give deterministic bytes even between zlib versions.
            out.writestr(entry,data)
    return stream.getvalue()


def build(out):
    with out.open('xb') as target:
        target.write(package())
    return out


def stage_review(archive, root, revision, terrain_sha):
    """New private workspace only. No options write, install, launch, or activation."""
    project = prepare_project(root)
    run = project/'run'
    stage(archive,run,revision,terrain_sha)
    packs = run/'resourcepacks'
    packs.mkdir(mode=0o700)
    pack = build(packs/PACK_NAME)
    receipt = {'schema':'origins/item-art-qa-prepared/1','project':project.name,'version':'1.21.1',
               'packSha256':sha256(pack.read_bytes()).hexdigest(),'revision':revision,'terrainSha256':terrain_sha,
               'resourcePackEnabled':False,'nativeClientLaunched':False,'visualVerificationPerformed':False}
    with (run/'item-art-qa-prepared.json').open('xb') as out:
        out.write(json_bytes(receipt))
    return pack


def main():
    p = ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--out',type=Path,help='Create a new standalone ZIP (no installation)')
    mode.add_argument('--stage-review',type=Path,help='Prepare a new offline review workspace; do not enable or launch')
    p.add_argument('--creative-archive',type=Path)
    p.add_argument('--revision')
    p.add_argument('--terrain-sha256')
    a=p.parse_args()
    ancestry=(a.creative_archive,a.revision,a.terrain_sha256)
    if a.out and not any(ancestry):
        print(build(a.out))
    elif a.stage_review and all(ancestry):
        print(stage_review(a.creative_archive,a.stage_review,a.revision,a.terrain_sha256))
    else:
        p.error('Provide --out alone or a complete, independently pinned --stage-review source')


if __name__ == '__main__':
    main()
