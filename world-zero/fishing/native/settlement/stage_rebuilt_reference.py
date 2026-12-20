"""Prepare public pinned compile-only inputs; writes no world or server configuration."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from urllib.request import urlopen
from zipfile import ZipFile

from compile_rebuilt_reference import PINS, sha

SOURCES={
    'mojang':'https://piston-data.mojang.com/v1/objects/59353fb40c36d304f2035d51e7d6e6baa98dc05c/server.jar',
    'loader':'https://maven.fabricmc.net/net/fabricmc/fabric-loader/0.20.1/fabric-loader-0.20.1.jar',
    'intermediary':'https://maven.fabricmc.net/net/fabricmc/intermediary/1.21.1/intermediary-1.21.1-v2.jar',
    'fabric':'https://cdn.modrinth.com/data/P7dR8mSH/versions/xAFIszFy/fabric-api-0.116.19%2B1.21.1.jar',
    'cobblemon':'https://cdn.modrinth.com/data/MdwFAVRL/versions/PdOzYHKU/Cobblemon-fabric-1.8.4%2B1.21.1.jar',
}
HOSTS={urlsplit(x).hostname for x in SOURCES.values()}
LIMIT=160*1024*1024


def fetch(url,digest,out,expected_size=None):
    with urlopen(url,timeout=60) as response:
        final=urlsplit(response.geturl())
        if final.scheme!='https' or final.hostname not in HOSTS:
            raise ValueError('Unexpected dependency redirect')
        raw=response.read(LIMIT+1)
    if len(raw)>LIMIT or (expected_size is not None and len(raw)!=expected_size) or sha(raw)!=digest:
        raise ValueError('Unreviewed dependency: '+out.name)
    with out.open('xb') as f:
        f.write(raw)


def stage(root):
    root.mkdir(mode=0o700)
    libs=root/'loader-libs'
    libs.mkdir()
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(fetch,url,PINS[k],root/(k+'.jar')) for k,url in SOURCES.items()]
        for j in jobs:j.result()
    with ZipFile(root/'loader.jar') as z:
        coordinates=json.loads(z.read('fabric-installer.json'))['libraries']['common']
    with ThreadPoolExecutor(4) as pool:
        todo=[]
        for d in coordinates:
            group,artifact,version=d['name'].split(':')
            if d['url']!='https://maven.fabricmc.net/' or not all(re.fullmatch(r'[a-zA-Z0-9_.+\-]+',part)
                                                                   for part in (group,artifact,version)):
                raise ValueError('Unexpected loader dependency')
            name=artifact+'-'+version+'.jar'
            url=d['url']+'/'.join((group.replace('.','/'),artifact,version,name))
            todo.append(pool.submit(fetch,url,d['sha256'],libs/name,d['size']))
        for j in todo:j.result()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('new_directory',type=Path)
    stage(parser.parse_args().new_directory)
