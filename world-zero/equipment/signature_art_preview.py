#!/usr/bin/env python3
"""Build seven byte-pinned review-only visual overrides for Minecraft Java 1.21.1."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile

REGISTRY_SHA = '2cb2f2a9a68bfff1778dcfa88f92edcf531468af7d0a03c0f9ec68f584f32fc9'
CLIENT_SHA = '499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
STOCK = 'assets/minecraft/models/item/heart_of_the_sea.json'
FALLBACK = 'origins_signature_preview:item/vanilla_fallback'
CARRIER = 'minecraft:heart_of_the_sea'
PIN = Path(__file__).with_name('signature_art_review_inputs.json')


def require(ok, why):
    if not ok:
        raise ValueError(why)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + '\n').encode()


def asset_path(model):
    namespace, path = model.split(':')
    return f'assets/{namespace}/models/{path}.json'


def build(registry, client, reviews):
    manifest = Path(registry).read_bytes()
    require(digest(manifest) == REGISTRY_SHA, 'exact OFF registry required')
    registry = json.loads(manifest)
    client = Path(client).read_bytes()
    require(digest(client) == CLIENT_SHA, 'exact official Java 1.21.1 client jar required')
    with zipfile.ZipFile(io.BytesIO(client)) as source:
        vanilla_bytes = source.read(STOCK)
        vanilla = json.loads(vanilla_bytes)
    require(vanilla == {'parent': 'minecraft:item/generated', 'textures': {'layer0': CARRIER.replace(':', ':item/')}}, 'unexpected vanilla selector')
    pins = json.loads(PIN.read_bytes())
    require(len(pins) == 7 and registry['resolvedDesignSlots'] == 102
            and registry['noEquipActivation'] is True and registry['noNativeGrant'] is True, 'unexpected review scope')
    assets = {asset_path(FALLBACK): vanilla_bytes}
    entries, receipt = [], []
    for name, pin in sorted(pins.items(), key=lambda kv: kv[1]['model']):
        rows = [d for d in registry['descriptors'] if d['label'] == name]
        require(len(rows) == 1, f'ambiguous review label: {name}')
        row = rows[0]
        require(all(row[key] == pin[key] for key in ('identity', 'role', 'slot', 'species', 'model'))
                and row['canEquip'] is False and row['custodyVerified'] is False and row['recipeIssued'] is False,
                f'identity or approval mismatch: {name}')
        cmd = row['model']
        require(type(cmd) is int and 0 < cmd < 2**24 - 1 and row['fallbackModelId'] == cmd + 1
                and row['proposedStack']['id'] == CARRIER
                and row['proposedStack']['components']['minecraft:custom_model_data'] == cmd, 'unexpected carrier authorization')
        slug = name.lower().replace(' ', '_')
        base = Path(reviews) / (slug.replace('_', '-') + '-java-review')
        model_source = model_id = None
        for path, sha in sorted(pin['paths'].items()):
            payload = (base / path).read_bytes()
            require(digest(payload) == sha, f'art bytes differ: {path}')
            require(path not in assets, f'asset collision: {path}')
            assets[path] = payload
            if '/models/' in path:
                require(model_source is None, f'multiple source models: {name}')
                model_source = json.loads(payload)
                model_id = f'origins_{slug}_review:item/{slug}'
        require(model_source and model_source.get('elements') and not {'parent','overrides'} & model_source.keys(), 'non-independent review model')
        for tex in model_source['textures'].values():
            ns, path = tex.split(':')
            require(f'assets/{ns}/textures/{path}.png' in assets, f'missing model texture: {tex}')
        alias = row['prospectiveModel']
        require(asset_path(alias) not in assets and asset_path(model_id) in assets, 'model alias collision')
        assets[asset_path(alias)] = encode({'parent': model_id})
        entries += [{'predicate': {'custom_model_data': cmd}, 'model': alias},
                    {'predicate': {'custom_model_data': cmd+1}, 'model': FALLBACK}]
        receipt.append({'label': name, 'family': row['family'], 'identity':row['identity'],
                        'role':row['role'], 'slot':row['slot'], 'species':row['species'],
                        'modelId':cmd, 'model':alias, 'exactArt': pin['paths']})
    occupied = set()
    for r in registry['descriptors']:
        if r['model'] is not None:
            require(r['model'] not in occupied and r['fallbackModelId'] not in occupied, 'registry thresholds overlap')
            occupied.update((r['model'], r['fallbackModelId']))
    thresholds = [r['predicate']['custom_model_data'] for r in entries]
    require(thresholds == sorted(set(thresholds)), 'review thresholds overlap')
    assets[STOCK] = encode({**vanilla, 'overrides': entries})
    assets['pack.mcmeta'] = encode({'pack': {'pack_format': 34, 'description':'ORIGINS / Seven Signature Models / OFF proof only'}})
    assets['Proof.json'] = encode({'schema':'origins/seven-signature-art-preview/1', 'registrySha256':REGISTRY_SHA,
                                   'vanillaClientSha256':CLIENT_SHA, 'selector':STOCK, 'bindings':receipt,
                                   'nativeClientLaunched':False, 'gameIssued':False, 'canEquip':False,
                                   'coverage':{'boundDesigns':7,'unboundResolvedDesigns':95,'unresolvedNamedDesigns':4}})
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for key, value in sorted(assets.items()):
            entry = zipfile.ZipInfo(key, (1980,1,1,0,0,0))
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, value, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return out.getvalue()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for flag in ('registry','client','reviews','out'):
        p.add_argument('--'+flag, type=Path, required=True)
    a = p.parse_args()
    payload = build(a.registry, a.client, a.reviews)
    with a.out.open('xb') as write:
        write.write(payload)
    print(f'{digest(payload)}  {a.out}')


if __name__ == '__main__':
    main()
