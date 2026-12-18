"""Build the optional Cistern Fitting visual pack for Java 1.21.1 only."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from cistern_fitting import BASE, CMD, KEY, NS, REF, assets, identity

FORMAT = 34
ROOT = 'assets/minecraft/models/item/'+BASE+'.json'
PREFIX = 'assets/'+NS+'/'
BASE_REF = NS+':item/copper_ingot_fallback'
BASE_PATH = PREFIX+'models/item/copper_ingot_fallback.json'
VANILLA = {'parent':'minecraft:item/generated','textures':{'layer0':'minecraft:item/copper_ingot'}}
REF_PATTERN = re.compile(r'[a-z0-9_.-]+:[a-z0-9_./-]+')
NEIGHBORS = (None, 0, 423242, 423243, 423244, 423245, 423246)


def resource_path(ref, folder, extension):
    if not isinstance(ref,str) or not REF_PATTERN.fullmatch(ref):
        raise ValueError('Expected explicit model or texture resource location')
    ns,name = ref.split(':')
    if ns in ('.','..') or any(x in ('','.','..') for x in name.split('/')):
        raise ValueError('Unsafe resource location')
    return f'assets/{ns}/{folder}/{name}{extension}'


def select(model, value):
    """Java 1.21.1 integer CMD semantics: last matching threshold wins."""
    current = None
    for entry in model.get('overrides', ()):
        threshold = entry['predicate']['custom_model_data']
        if (value if value is not None else 0) >= threshold:
            current = entry['model']
    return current


def bind(original):
    # Copper uses only CMD; refuse unfamiliar functions rather than trying to
    # preserve arbitrary predicates or silently assuming their interaction.
    if original.get('parent') != 'minecraft:item/generated':
        raise ValueError('Unsupported copper base model; review its fallback manually')
    overrides = original.get('overrides', [])
    if not isinstance(overrides,list):
        raise ValueError('Invalid copper overrides')
    thresholds = []
    for entry in overrides:
        if (not isinstance(entry,dict) or set(entry)!={'predicate','model'}
                or not isinstance(entry['predicate'],dict)
                or set(entry['predicate'])!={'custom_model_data'}):
            raise ValueError('Unsupported copper override predicate')
        threshold = entry['predicate']['custom_model_data']
        if type(threshold) is not int or not 1<=threshold<=2**24:
            raise ValueError('Expected exact positive integral Java float thresholds')
        resource_path(entry['model'],'models','.json')
        if entry['model'] in (REF, BASE_REF, 'minecraft:item/copper_ingot'):
            raise ValueError('Conflicting or cyclic copper alias')
        thresholds.append(threshold)
    if len(thresholds)!=len(set(thresholds)) or thresholds!=sorted(thresholds):
        raise ValueError('Ambiguous copper threshold ordering')
    if CMD in thresholds:
        raise ValueError('Unreviewed copper alias already owns 423244')
    lower = [r for r,t in zip(overrides,thresholds) if t<CMD]
    upper = [r for r,t in zip(overrides,thresholds) if t>CMD]
    style = {k:v for k,v in original.items() if k!='overrides'}
    old_fallback = select(original,CMD+1)
    new = lower+[{'predicate':{'custom_model_data':CMD},'model':REF}]
    extra = {}
    if CMD+1 not in thresholds:
        new.append({'predicate':{'custom_model_data':CMD+1},'model':old_fallback or BASE_REF})
        if old_fallback is None:
            extra[BASE_PATH] = style
    target = dict(style,overrides=new+upper)
    # A piecewise-constant integral function can only change at a threshold.
    # Validate every breakpoint and immediate predecessor, including empty and
    # extreme bounds. Treat private fallback as continuation of the old style.
    def normalize(r): return None if r == BASE_REF else r
    probes = {*NEIGHBORS, -(2**31), 2**31-1}
    for threshold in {*thresholds, CMD, CMD+1}:
        probes.update((threshold-1, threshold))
    for value in probes:
        expected = REF if value==CMD else select(original,value)
        if normalize(select(target,value))!=expected:
            raise ValueError(f'Nonlocal copper routing changed at {value}')
    return target, extra


def underlay(path, expected_hash):
    if (path is None)!=(expected_hash is None):
        raise ValueError('An underlay must be paired with its reviewed SHA-256')
    if path is None:
        return {}
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=expected_hash:
        raise ValueError('Underlay SHA-256 mismatch')
    with ZipFile(BytesIO(raw)) as z:
        files = {}
        for member in z.infolist():
            n=member.filename
            if (not n or n.startswith('/') or '\\' in n or
                    any(part in ('','.','..') for part in n.rstrip('/').split('/'))
                    or PurePosixPath(n).is_absolute()):
                raise ValueError('Unsafe underlay member')
            if member.is_dir():
                continue
            if n in files or n.startswith((PREFIX,'data/')):
                raise ValueError('Duplicate, non-resource or conflicting underlay member')
            files[n]=z.read(member)
    meta=json.loads(files['pack.mcmeta'])
    if 'overlays' in meta or 'filter' in meta:
        raise ValueError('Underlays with overlays or filters need a separate asset stack review')
    if meta['pack']['pack_format'] != FORMAT:
        raise ValueError('Underlay must be a Java 1.21–1.21.1 format 34 resource pack')
    return files


def encode(content):
    return content if isinstance(content,bytes) else (json.dumps(content,sort_keys=True,indent=2)+'\n').encode()


def export(source, output, base_path=None, base_sha=None):
    proof=identity(source)
    files=underlay(base_path,base_sha)
    original=json.loads(files[ROOT]) if ROOT in files else VANILLA
    root,extra=bind(original)
    for entry in original.get('overrides',()):
        ref=entry['model']
        if not ref.startswith('minecraft:') and resource_path(ref,'models','.json') not in files:
            raise ValueError('Underlay contains an unresolved non-vanilla copper model: '+ref)
    payload={k:v for k,v in assets().items() if k.startswith(PREFIX)}
    payload.update(extra)
    if 'pack.mcmeta' not in files:
        files['pack.mcmeta']=encode({'pack':{'pack_format': FORMAT, 'description': 'ORIGINS | Cistern Fitting (optional private visual review)'}})
    payload[ROOT]=root
    # Both namespaced outputs keep their own atlas/icon, no duplicated editor
    # project in the mountable ZIP. Legacy overrides expose one model in all
    # contexts; the bound model is the voxel shape, not the separate flat icon.
    for ref in (REF, REF+'_icon'):
        model=payload[resource_path(ref,'models','.json')]
        for texture in model['textures'].values():
            if resource_path(texture,'textures','.png') not in payload:
                raise ValueError('Published Cistern model has an unresolved texture')
    if select(root,CMD)!=REF:
        raise ValueError('Published Cistern model not selected at its CMD')
    with ZipFile(output, 'x') as z:
        for path,content in sorted((files|payload).items()):
            z.writestr(ZipInfo(path,(2026,1,1,0,0,0)),encode(content),
                       compress_type=ZIP_DEFLATED,compresslevel=9)
    return {'schema':'origins/cistern-fitting-client-export/1',
            'pack_sha256':sha256(output.read_bytes()).hexdigest(),'underlay_sha256':base_sha,
            'contract':proof,'mounted':False,'minecraft_visual_review':False,
            'roots':{('plain' if n is None else str(n)):select(root,n) or 'root vanilla/underlay base'
                     for n in NEIGHBORS}}


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True,help='World-zero directory containing the identity contract')
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--reviewed-underlay',type=Path)
    parser.add_argument('--underlay-sha256')
    a=parser.parse_args()
    print(json.dumps(export(a.source,a.out,a.reviewed_underlay,a.underlay_sha256),indent=2))
