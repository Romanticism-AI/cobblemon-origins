"""Optional Java 1.21.1 overlay for four proven workshop outputs; no install."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile

from cistern_fitting_client import resource_path, select
from inventory_material_sprites import json_bytes, safe_add
from issued_material_sprite_batch import DRAW, ITEMS, NS, audit, png

ART_PIN = 'b314a1e868bb13d4ad3dd004154dde9fc39a758f2b24153d5a4cdc3bae79b394'
ISSUER_PIN = 'aa667cb87629d17807f09ea460958f5e2d5eea213a35f1bd91bbd7dea41fb562'
CARRIERS = sorted(set(i.carrier for i in ITEMS.values()))
EXPECTED_COUNTS = {'frostiron_ingot': 2, 'stormfern_wrap': 3,
                   'reedlock_poultice': 3, 'blackglass_rivet': 3}


def digest(raw):
    return sha256(raw).hexdigest()


def pinned(path, sha):
    if path.stat().st_size > 32_000_000:
        raise ValueError('unexpected archive size')
    raw = path.read_bytes()
    if digest(raw) != sha:
        raise ValueError(f'reviewed archive digest mismatch: {path.name}')
    return raw


def model_path(carrier):
    return f'assets/minecraft/models/item/{carrier}.json'


def vanilla(carrier):
    return {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'minecraft:item/{carrier}'}}


def row(code, ref):
    return {'predicate': {'custom_model_data': code}, 'model': ref}


def bind(carrier, base, targets):
    style = {k: v for k, v in base.items() if k != 'overrides'}
    if style != vanilla(carrier):
        raise ValueError('carrier base is not the known flat Java model')
    original = base.get('overrides', [])
    if not isinstance(original, list):
        raise ValueError('invalid override list')
    by_id = {}
    reset = f'{NS}:item/vanilla_{carrier}'
    for item in original:
        if not isinstance(item, dict) or set(item) != {'predicate', 'model'}:
            raise ValueError('unsupported carrier override row')
        pred = item['predicate']
        if not isinstance(pred, dict) or set(pred) != {'custom_model_data'}:
            raise ValueError('unsupported legacy override predicates')
        cmd, ref = pred['custom_model_data'], item['model']
        resource_path(ref, 'models', '.json')
        if type(cmd) is not int or not 1 <= cmd < 2**24 or cmd in by_id:
            raise ValueError('unordered, duplicate or imprecise CMD')
        if by_id and cmd <= max(by_id):
            raise ValueError('unordered override thresholds')
        if ref.startswith(NS + ':') or ref == f'minecraft:item/{carrier}':
            raise ValueError('unsafe or already installed workshop alias')
        by_id[cmd] = ref
    if by_id.keys() & targets.keys():
        raise ValueError('another model already owns a workshop slot')
    if not targets or any(type(n) is not int or not 1 <= n < 2**24 - 1 for n in targets):
        raise ValueError('invalid workshop targets')
    changed = dict(by_id)
    changed.update(targets)
    for n in targets:
        if n + 1 not in changed:
            changed[n + 1] = select(base, n + 1) or reset
    merged = {**style, 'overrides': [row(n, v) for n, v in sorted(changed.items())]}
    probes = {None, -(2**31), 0, 2**31 - 1} | {n + d for n in changed for d in (-1, 0, 1)}
    for n in probes:
        actual = select(merged, n)
        expected = targets.get(n, select(base, n))
        if (None if actual == reset else actual) != expected:
            raise ValueError(f'unrelated model selection differs at {n}')
    needed = {resource_path(reset, 'models', '.json'): style} if reset in changed.values() else {}
    return merged, needed, len(probes)


def check_issuer(path):
    with ZipFile(BytesIO(pinned(path, ISSUER_PIN))) as sources:
        for key, i in ITEMS.items():
            f = 'sort' if key == 'frostiron_ingot' else 'craft'
            names = [p for p in sources.namelist()
                     if p.startswith(f'data/origins_professions/function/{f}/{key}/') and p.endswith('.mcfunction')]
            token = rf' give @s minecraft:{i.carrier}\[custom_model_data={i.cmd},'
            matches = [p for p in names if re.search(token, sources.read(p).decode())]
            if len(matches) != EXPECTED_COUNTS[key]:
                raise ValueError(f'failed to match canonical issue functions for {key}')


def pack_members(data, *, source=False):
    z = ZipFile(BytesIO(data))
    members = z.namelist()
    if len(set(members)) != len(members):
        z.close()
        raise ValueError('duplicate archive members')
    if any(m.startswith('/') or '\\' in m or '..' in m.rstrip('/').split('/') for m in members):
        z.close()
        raise ValueError('unsafe archive member')
    if not source:
        meta = json.loads(z.read('pack.mcmeta'))
        if meta.get('pack', {}).get('pack_format') != 34 or 'filter' in meta or 'overlays' in meta:
            z.close()
            raise ValueError('unreviewed format or dynamic asset loading')
    return z


def export(art, issuer, lower, output):
    check_issuer(issuer)
    providers = {}
    known = set()
    pins = []
    payload = {}
    for path, sha in lower:
        pins.append(sha)
        with pack_members(pinned(path, sha)) as z:
            if any(x.startswith((f'assets/{NS}/', 'data/')) for x in z.namelist()):
                raise ValueError('workshop namespace or datapack cannot be a lower pack')
            names = set(z.namelist())
            known.update(names)
            for c in CARRIERS:
                p = model_path(c)
                if p in names:
                    providers[c] = json.loads(z.read(p))
    with pack_members(pinned(art, ART_PIN), source=True) as z:
        evidence = json.loads(z.read('Identity.json'))
        for key, i in ITEMS.items():
            ref = f'{NS}:item/{key}'
            imgpath = resource_path(ref, 'textures', '.png')
            model = resource_path(ref, 'models', '.json')
            expected = {'parent': 'minecraft:item/generated', 'textures': {'layer0': ref}}
            current = evidence['items'][key]
            if ((i.carrier, i.cmd, imgpath, model) !=
                    (current['carrier'], current['cmd'], current['native16'], current['model'])):
                raise ValueError('the drawing belongs to another item')
            native = DRAW[key][0]()
            audit(native)
            tex = z.read(imgpath)
            if tex != png(native) or current['native16_sha256'] != digest(tex):
                raise ValueError('unexpected native workshop pixels')
            if json.loads(z.read(model)) != expected:
                raise ValueError('unexpected workshop model')
            payload[imgpath] = tex
            payload[model] = json_bytes(expected)
    checks = {}
    for c in CARRIERS:
        original = providers.get(c, vanilla(c))
        targets = {v.cmd: f'{NS}:item/{k}' for k, v in ITEMS.items() if v.carrier == c}
        bound, extra, probes = bind(c, original, targets)
        for item in original.get('overrides', []):
            root = item['model']
            if not root.startswith('minecraft:') and resource_path(root, 'models', '.json') not in known:
                raise ValueError(f'existing resource-pack model not in exact lower stack: {root}')
        payload[model_path(c)] = json_bytes(bound)
        payload.update({path: json_bytes(data) for path, data in extra.items()})
        checks[c] = {'targets': targets, 'checked_boundary_samples': probes}
    payload['pack.mcmeta'] = json_bytes({'pack': {'pack_format': 34,
        'description': 'ORIGINS | Optional workshop material art (exact 1.21.1 stack)'}})
    with ZipFile(output, 'x') as z:
        for k, raw in sorted(payload.items()):
            safe_add(z, k, raw)
    return {'schema': 'origins/issued-workshop-material-binding/1', 'source_art': ART_PIN, 'issuer': ISSUER_PIN,
            'lower_packs': pins, 'pack_sha256': digest(output.read_bytes()), 'carriers': checks,
            'runtime_write': False, 'mounted': False, 'real_client_verified': False}


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--art', type=Path, required=True)
    p.add_argument('--issuer', type=Path, required=True)
    p.add_argument('--lower', nargs=2, action='append', default=[], metavar=('ZIP', 'SHA256'))
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(export(a.art, a.issuer, [(Path(path), sha) for path, sha in a.lower], a.output),
                     indent=2, sort_keys=True))
