"""Reject missing references and accidental resource overrides across World Zero packs."""
import argparse
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile

FUNC_PATH = re.compile(r'data/([a-z0-9_.-]+)/function/([a-z0-9_./-]+)\.mcfunction\Z')
ADV_PATH = re.compile(r'data/([a-z0-9_.-]+)/advancement/([a-z0-9_./-]+)[.]json\Z')
FUNC_TAG = re.compile(r'data/([a-z0-9_.-]+)/tags/function/([a-z0-9_./-]+)\.json\Z')
FUNC_CALL = re.compile(
    r'(?:^function|\s(?:run|if|unless) function|^schedule (?:function|clear)|\srun schedule (?:function|clear))'
    r'\s+(#?[a-z0-9_.-]+:[a-z0-9_./-]+)(?=\s|$)'
)
PACK_FORMAT = 48


def inspect(packs):
    resources, functions, tags = {}, {}, {}
    references = []
    for pack in packs:
        with ZipFile(pack) as archive:
            if archive.testzip() is not None:
                raise ValueError(f'{pack.name}: malformed ZIP')
            names = archive.namelist()
            if len(names) != len(set(names)):
                raise ValueError(f'{pack.name}: duplicate ZIP entries')
            if json.loads(archive.read('pack.mcmeta'))['pack']['pack_format'] != PACK_FORMAT:
                raise ValueError(f'{pack.name}: expected pack format {PACK_FORMAT}')
            for name in sorted(names):
                if not name.startswith('data/') or name.endswith('/'):
                    continue
                if '..' in PurePosixPath(name).parts or '\\' in name:
                    raise ValueError(f'{pack.name}: unsafe member {name}')
                body = archive.read(name)
                if match := FUNC_TAG.fullmatch(name):
                    tag_id = '#'+':'.join(match.groups())
                    tag = json.loads(body)
                    if tag.get('replace', False):
                        raise ValueError(f'{pack.name}: replacing function tag {tag_id} is prohibited for addons')
                    if not isinstance(tag.get('values'), list):
                        raise ValueError(f'{pack.name}: missing values in {tag_id}')
                    tags.setdefault(tag_id, []).append(pack.name)
                    for item in tag['values']:
                        if isinstance(item, dict) and item.get('required') is False:
                            continue
                        target = item if isinstance(item, str) else item['id']
                        references.append((target, f'{pack.name}:{name}'))
                    continue
                if name in resources:
                    raise ValueError(f'{pack.name} overrides {name} from {resources[name]}')
                resources[name] = pack.name
                if ADV_PATH.fullmatch(name):
                    rewards = json.loads(body).get('rewards', {})
                    if reward := rewards.get('function'):
                        references.append((reward, f'{pack.name}:{name}:rewards.function'))
                if match := FUNC_PATH.fullmatch(name):
                    func_id = ':'.join(match.groups())
                    functions[func_id] = pack.name
                    for n, line in enumerate(body.decode('utf-8').splitlines(), 1):
                        if not line.lstrip().startswith('#'):
                            # Do not treat JSON UI dialogue ("run function foo:bar")
                            # as an actual command reference.
                            if 'tellraw' in line or 'title ' in line:
                                continue
                            references.extend((ref, f'{pack.name}:{name}:{n}') for ref in FUNC_CALL.findall(line))
    for ref, source in references:
        key = ref if ':' in ref else ('#minecraft:'+ref[1:] if ref.startswith('#') else 'minecraft:'+ref)
        if key not in functions and key not in tags:
            raise ValueError(f'{source}: required function or tag not found: {key}')
    return len(functions), len(tags), len(references)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pack', type=Path, nargs='+', help='core pack followed by all enabled addons')
    args = parser.parse_args()
    counts = inspect(args.pack)
    print('Pack-set audit: %d functions, %d function tags, %d checked references.' % counts)
