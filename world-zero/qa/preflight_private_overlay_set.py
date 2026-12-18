"""Validate the five private OFF overlays together without installing or arming them."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import tempfile
from zipfile import ZipFile

from build_reviewed_terrain_pair import CHANGED_RECEIPTS, GUIDE, GUIDE_DIGESTS, HOSTED, WORLD, chunks, digest, need
from build_reviewed_terrain_triple import PIN
from check_pack_set import inspect
from verify_with_minecraft import SERVER_SHA256, audit
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"wildlife"))
from wildlife.canonical_field_signs import export, parser_fixture

CORE = "53d5c67a42b0f5bb7178b3a43f6c917e099f108d49a041cb49551e497260174f"
SIGNS = "ORIGINS-Field-Signs-OFF.zip"

OVERLAYS = {
    'Reedglass-Gangboard-OFF-v2.zip': 'aa72090cb80c44a2397259f355454c2e58f8d9c64b1f6db215c0d41ab191b0ad',
    'Stormcut-Handline-OFF-v2.zip': '5177e4044b4760da96c1ccfc6cb9908d5dfae2b23f29476ad772f6d8704be3a0',
    'ORIGINS-Fulgar-Grounding-OFF.zip': '6a19d3faa03e324073908077f8e3585ba1c17b4265cd3aca3df09e4691c667b9',
    'Whiteout-Paired-Crosswind-OFF.zip': '41f32f247feb482877b7dd0334b6f943be85d4d66f95cf188996e4cf7b2a1f42',
    'Cinderline-Lost-Return-OFF-v2.zip': '51a3d6297d2e6d683d6b6446c861f76bed835aad4586323797ac2fecf6dc2f71',
}
PACK_DIR = WORLD + '/datapacks/'
REGION_DIR = WORLD + '/region/'
TRIPLE_DIFF = {'r.-3.-4.mca': 3, 'r.0.4.mca': 2, 'r.4.-2.mca': 1}
ABSOLUTE = re.compile(
    r'(?<![\w.~^,+-])(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+'
    r'(-?\d+(?:\.\d+)?)(?![\w.~^,+-])'
)
SELECTOR = re.compile(r'\bx=(-?\d+(?:\.\d+)?),y=-?\d+(?:\.\d+)?,z=(-?\d+(?:\.\d+)?)')
OBJECTIVE = re.compile(r'^scoreboard objectives add (\S+)\s')
WORLD_WITNESSES = {
    'Stormcut-Handline-OFF-v2.zip': (
        'origins-stormcut-evidence.json',
        ('ordinary_slope_route', 'upper_dry_route', 'two_reserved_air_cells', 'array_contact'),
    ),
    'Cinderline-Lost-Return-OFF-v2.zip': (
        'origins-cinderline-survey-evidence.json',
        ('high_return_witnesses', 'low_mouth', 'old_road_join', 'guardian', 'reads'),
    ),
    'Whiteout-Paired-Crosswind-OFF.zip': (
        'origins-whiteout-pair-evidence.json',
        ('compare_pads', 'controls', 'eye_hits', 'hall', 'rear'),
    ),
}


def coordinates(data):
    """Read coordinate values from the exact embedded route witnesses."""
    if isinstance(data, dict):
        for value in data.values():
            yield from coordinates(value)
    elif isinstance(data, (list, tuple)):
        if len(data) == 3 and all(type(n) in (int, float) for n in data):
            yield data[0], data[2]
        else:
            for value in data:
                yield from coordinates(value)


def chunk_footprint(points):
    # Include the neighboring two chunks for footing and ordinary detours.
    return {(int(x//16)+dx, int(z//16)+dz) for x, z in points
            for dx in range(-2, 3) for dz in range(-2, 3)}


def pack_summary(base_packs, overlays):
    owners = {}
    footprints = {}
    for pack in (*base_packs, *overlays):
        overlay = pack in overlays
        with ZipFile(pack) as archive:
            points = []
            for name in archive.namelist():
                if not name.endswith('.mcfunction'):
                    continue
                for text in archive.read(name).decode().splitlines():
                    if match := OBJECTIVE.match(text):
                        objective = match[1]
                        other = owners.setdefault(objective, pack.name)
                        need(not overlay or other == pack.name,
                             f'{pack.name} re-declares scoreboard objective {objective} from {other}')
                    if overlay and not text.lstrip().startswith('#'):
                        points.extend((float(x), float(z)) for x, _, z in ABSOLUTE.findall(text))
                        points.extend((float(x), float(z)) for x, z in SELECTOR.findall(text))
            if pack.name in WORLD_WITNESSES and overlay:
                member, keys = WORLD_WITNESSES[pack.name]
                evidence = json.loads(archive.read(member))
                for key in keys:
                    points.extend(coordinates(evidence[key]))
            if overlay:
                need(bool(points), f'{pack.name}: no coordinate witnesses found')
                footprints[pack.name] = chunk_footprint(points)
    return owners, footprints


def verify_rehearsals(hosted, candidate):
    need(digest(hosted)==HOSTED, 'exact hosted source required (865e), not latest CI')
    base_sha = digest(candidate)
    triple = json.loads(PIN.read_bytes())['rehearsalSha256']
    need(base_sha in (HOSTED, triple), 'only the exact hosted or reviewed terrain triple is supported')
    with ZipFile(hosted) as original, ZipFile(candidate) as trial:
        a, b = original.namelist(), trial.namelist()
        need(len(a)==len(set(a))==len(b)==len(set(b)) and set(a)==set(b),
             'unexpected rehearsal member changes')
        expected = set() if base_sha==HOSTED else CHANGED_RECEIPTS | {GUIDE} | {
            REGION_DIR+name for name in TRIPLE_DIFF
        }
        need({n for n in a if original.read(n)!=trial.read(n)}==expected,
             'unexpected rehearsal member changes')
        packs = {n[len(PACK_DIR):]: trial.read(n) for n in b if n.startswith(PACK_DIR)}
        need(len(packs)==18 and all(re.fullmatch(r'[\w.-]+\.zip', n) for n in packs),
             'unexpected base pack family')
        need(sum(n.startswith(REGION_DIR) and n.endswith('.mca') for n in b)==42,
             'expected all 42 canonical regions')
        changed = {}
        if base_sha==triple:
            need(tuple(sha256(z.read(GUIDE)).hexdigest() for z in (original, trial))==GUIDE_DIGESTS,
                 "unexpected private documentation change")
        for name in (TRIPLE_DIFF if base_sha==triple else ()):
            x, y = (chunks(name, file.read(REGION_DIR+name)) for file in (original, trial))
            delta = sorted(p for p in x.keys() | y.keys() if x.get(p)!=y.get(p))
            need(len(delta)==TRIPLE_DIFF[name], f'{name}: unexpected terrain delta')
            changed[name] = delta
        if changed:
            need(changed['r.4.-2.mca']==[(145, -40)], 'wrong Galespine change')
        proof = json.loads(trial.read('Trial-Verification.json'))
        need(proof['all_default_gates_unarmed'] is True, 'base default gates are not OFF')
    return base_sha, packs, changed


def verify_terrain_witnesses(changed, footprints):
    dirty = {p for coords in changed.values() for p in coords}
    for name, footprint in footprints.items():
        need(not dirty & footprint, f'{name}: terrain differs at reviewed position or two-chunk buffer '
             f'{sorted(dirty & footprint)}')


def preflight(hosted, candidate, overlays_dir, jar, java, reference_core):
    need(digest(jar)==SERVER_SHA256, 'exact Mojang Java 1.21.1 JAR required')
    base_sha, base_packs, changed = verify_rehearsals(hosted, candidate)
    need(digest(reference_core)==CORE, "exact hosted reference core ZIP required")
    overlays = [overlays_dir/name for name in OVERLAYS]
    need(not base_packs.keys() & OVERLAYS.keys(), 'overlay unexpectedly installed already')
    for path in overlays:
        need(path.is_file() and digest(path)==OVERLAYS[path.name], f'{path.name}: missing or unreviewed SHA-256')
    with tempfile.TemporaryDirectory(prefix='origins-private-overlay-preflight-') as directory:
        packs = []
        for name, raw in sorted(base_packs.items()):
            p = Path(directory)/name
            p.write_bytes(raw)
            packs.append(p)
        objectives, footprints = pack_summary(packs, overlays)
        verify_terrain_witnesses(changed, footprints)
        static = inspect((*packs, *overlays))
        # Keep the real Field Signs ZIP in the above compatibility check. For
        # the Vanilla-only parser, use the compiler's existing exact selector
        # substitution rather than pretending Vanilla registers Cobblemon.
        fixture = Path(directory)/'Field-Signs-PARSER-DO-NOT-INSTALL.zip'
        with ZipFile(Path(directory)/SIGNS) as z:
            export(parser_fixture({n: z.read(n).decode() for n in z.namelist()}), fixture)
        audit(reference_core, java, jar,
              tuple(fixture if p.name==SIGNS else p for p in packs)+tuple(overlays))
    return {
        'schema': 'origins/private-five-overlay-preflight/1',
        'hostedSha256': HOSTED, 'candidateSha256': base_sha,
        'canonicalPackCount': len(base_packs), 'overlaySha256': OVERLAYS,
        'changedAnvilChunks': changed,
        'staticWitnessChunksByOverlay': {k: len(v) for k, v in footprints.items()},
        'declaredScoreboardObjectives': len(objectives),
        'staticFunctions': static[0], 'staticFunctionTags': static[1], 'staticReferences': static[2],
        'parserReferenceCoreSha256': CORE, 'parserSyntaxOnlySubstitutions': [SIGNS],
        'officialMinecraftParserPassed': True,
        'staticWitnessTerrainUnchanged': True,
        'installed': False, 'armed': False, 'startedServer': False,
        'playedTogether': False, 'authenticatedClientTested': False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('hosted', 'candidate', 'overlay-dir', 'server-jar', 'reference-core', 'report'):
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--java', default='java')
    args = parser.parse_args()
    if args.report.exists():
        parser.error('report must be a new path')
    result = preflight(args.hosted, args.candidate, args.overlay_dir, args.server_jar, args.java, args.reference_core)
    with args.report.open('x', encoding='utf-8') as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write('\n')


if __name__ == '__main__':
    main()
