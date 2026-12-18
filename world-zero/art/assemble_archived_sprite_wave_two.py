"""Collect reviewed pixels into a flat archival handoff, not a Minecraft pack."""
from argparse import ArgumentParser
from contextlib import ExitStack
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from assemble_archived_sprite_wave import args, pin
from inventory_material_sprites import safe_add

FIRST = 'e9e401953d4d847bb56c26377d4733825e5662fc55add9bb9ea1d2459e450d24'
SETS = {
    'warm': ('2c0ae22a6aaffcb5c633be2151c9d20cfbf7d0abf0ca4d439396bf44158b56a6',
             (161, 162, 272, 291, 841, 842)),
    'cool': ('5c5f65d2ed0027e7d6fe93819fd915083154606c3a99097e8c4c8f9773a3a8f1',
             (81, 82, 241, 242, 243, 311, 391, 392)),
    'water': ('7ebc311604cd61c115b9cb6ec97b2ef0311c2100168840e33d249c66a9c454d0',
              (41, 42, 251, 252, 501, 502, 871, 873)),
    'secondary': ('7e645fc3ee5367dbdbdba1c3b4a71ef1073fc4fdf3ec46662cc9fa4520586ca1',
                  (4020, 4021, 4022, 4025, 4026, 4027)),
    'tailor': ('9c7cb78a5ca346add6e91829c2403f6aa1af0ec0637821e42f85413666c01e77',
               (4120, 4121, 4122, 4130, 4131, 4132)),
}
EXTERNAL_PLATES = {
    'water': '969fdef33b628076030cb8c4cc6e867179ef941a112e273152cff740de76fba7',
    'cool': 'f1d8e3dc6fff15b127e63555d0f78b385aa330064180188d132043ffa7fd1e6e',
    'secondary': 'b05ee4651b3e1e8aa51561abacba8858f5f4205c128d625785a1458a016974ba',
}
COMPANIONS = {
    'warm': ('61ef4e8cfc1707c29c3e3c2e1ea66ba3801dac9278a57eb8481ff5a62e766a7d', 'Warm'),
    'tailor': ('d9b474372cab903be9f7d3ac9aa805088c5867a4b3b4602ae4e3ae95810d35bc', 'Tailor'),
}
LIST_ARCHIVE = {'warm': 'Warm-Drops', 'tailor': 'Tailor-Components'}


def digest(b):
    return sha256(b).hexdigest()


def verify_img(raw, *, size=None):
    with Image.open(BytesIO(raw)) as im:
        if im.format != 'PNG':
            raise ValueError('non-PNG artwork')
        if size is None:
            if not (0 < im.width <= 2200 and 0 < im.height <= 2400):
                raise ValueError('not a review plate')
            im.load()
        elif im.size != (size, size) or im.mode != 'RGBA':
            raise ValueError('not a native transparent PNG')
        else:
            alpha = im.getchannel('A')
            if set(alpha.tobytes()) != {0, 255} or not all(1 <= v <= size - 1 for v in alpha.getbbox()):
                raise ValueError('not a clean fully contained sprite')


def _read(z, group, code):
    if group in LIST_ARCHIVE:
        root = LIST_ARCHIVE[group]
        entries = {v['historic']['code']: v for v in json.loads(z.read(root + '-Witness.json'))}
        row = entries[code]
        if not row['review_only'] or row['historic']['cmd'] != 430000 + code:
            raise ValueError('unproven historical identity')
        paths = {32: f'loose-textures/{code}.png'}
        checks = {32: row['new_png_sha256']}
        label = row['historic']['name']
    elif group in {'cool', 'water'}:
        witness = json.loads(z.read('Identity.json'))
        if witness['changes_active_pack'] or witness['current_issuance_attested']:
            raise ValueError('unexpected runtime changes')
        row = witness['items'][str(code)]
        if row['cmd'] != 430000 + code:
            raise ValueError('unproven historical identity')
        paths = {16: row['native16'], 32: row['editable32']}
        checks = {}
        label = row['english_review_label']
    else:
        witness = json.loads(z.read('Proof.json'))
        if witness['mountable'] or witness['live_issuance_or_gameplay_attested']:
            raise ValueError('unexpected runtime changes')
        row = witness['items'][str(code)]
        if row['cmd'] != 430000 + code:
            raise ValueError('unproven historical identity')
        paths = {n: f'Sprites{n}/{code}.png' for n in (16, 32)}
        checks = {n: row['original_redraw_pngs'][name] for n, name in paths.items()}
        label = row['review_label_en']
    images = {n: z.read(path) for n, path in paths.items()}
    for n, raw in images.items():
        verify_img(raw, size=n)
        if n in checks and checks[n] != digest(raw):
            raise ValueError('review and source pixels disagree')
    return label, images


def companion(archive, root, old_archive_pin, code, large):
    header = json.loads(archive.read(root + '-Native16-Pins.json'))
    row = {v['historic']['code']: v for v in header['items']}[code]
    small = archive.read(row['native16'])
    verify_img(small, size=16)
    if (header['original_winner_archive_sha256'] != old_archive_pin
        or row['historic']['cmd'] != 430000 + code or not row['review_only']
        or row['editable32_unchanged_sha256'] != digest(large)
        or row['native16_sha256'] != digest(small)):
        raise ValueError('companion deviates from reviewed pair')
    with Image.open(BytesIO(small)) as a, Image.open(BytesIO(large)) as b:
        if a.tobytes() == b.resize((16,16),Image.Resampling.NEAREST).tobytes():
            raise ValueError('companion is a resized master')
    return small


def assemble(first, inputs, plates, mates, dest):
    if set(inputs) != SETS.keys() or set(plates) != EXTERNAL_PLATES.keys() or set(mates) != COMPANIONS.keys():
        raise ValueError('missing or extra batch input')
    with ZipFile(BytesIO(pin(first, FIRST))) as z:
        previous = json.loads(z.read('Indice.json'))
    seen = {int(row['historical_cmd']) for row in previous['items']}
    additions = []
    files = {}
    for group, (sha, codes) in SETS.items():
        with ExitStack() as scope:
            z = scope.enter_context(ZipFile(BytesIO(pin(inputs[group], sha))))
            other = None
            if group in COMPANIONS:
                pin16, root = COMPANIONS[group]
                other = scope.enter_context(ZipFile(BytesIO(pin(mates[group], pin16))))
            for code in codes:
                cmd = 430000 + code
                if cmd in seen:
                    raise ValueError('overlapping archive identities')
                seen.add(cmd)
                label, images = _read(z, group, code)
                if other is not None:
                    images[16] = companion(other, root, sha, code, images[32])
                row = {'historical_cmd': cmd, 'label': label, 'native_sizes': sorted(images), 'files': {}}
                for n, raw in images.items():
                    filename = f'Sprites/{cmd}/{n}px.png'
                    row['files'][filename] = digest(raw)
                    files[filename] = raw
                additions.append(row)
            if group in LIST_ARCHIVE:
                for mode in ('Dark', 'Light'):
                    raw = z.read(f'{LIST_ARCHIVE[group]}-Before-After-{mode}.png')
                    verify_img(raw)
                    files[f'Laminas/{group}-{mode.lower()}.png'] = raw
                    if other is not None:
                        raw = other.read(f'{root}-Native16-Before-After-{mode}.png')
                        verify_img(raw)
                        files[f'Laminas/{group}-16px-{mode.lower()}.png'] = raw
            else:
                raw = pin(plates[group], EXTERNAL_PLATES[group])
                verify_img(raw)
                files[f'Laminas/{group}.png'] = raw
    total = previous['states'] + len(additions)
    pending = previous['total_archived_states'] - total
    manifest = {'scope': 'archived visual review only', 'second_wave_states': len(additions),
                'total_archived_states': previous['total_archived_states'],
                'cumulative_reviewed_states': total, 'remaining_archived_states': pending,
                'first_archive_sha256': FIRST, 'runtime_mounted': False,
                'items': sorted(additions, key=lambda row: row['historical_cmd'])}
    files['Indice.json'] = json.dumps(manifest, ensure_ascii=False, indent=2).encode() + b'\n'
    files['LEEME-es.txt'] = (
        f'ORIGINS / Segunda tanda del archivo histórico\n\n'
        f'{len(additions)} identidades redibujadas en esta tanda. Con las {previous["states"]} '
        f'anteriores, el total es {total} de {previous["total_archived_states"]}. Quedan {pending}.\n'
        f'Las láminas comparan los originales con sus reemplazos a tamaño de inventario. '
        f'El índice indica qué dibujos tienen un original separado en cada resolución. '
        f'Este ZIP no se instala ni modifica objetos, modelos o recompensas.\n').encode()
    with ZipFile(dest, 'x') as out:
        for name, raw in sorted(files.items()):
            safe_add(out, name, raw)


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path)
    p.add_argument('--first', type=Path, required=True)
    p.add_argument('--archive', action='append', required=True)
    p.add_argument('--sheet', action='append', required=True)
    p.add_argument('--companion', action='append', required=True)
    a = p.parse_args()
    assemble(a.first, args(a.archive), args(a.sheet), args(a.companion), a.output)
