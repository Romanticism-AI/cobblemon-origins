"""Publish one source of authored planning data to voxel JSON and optional atlas consumers."""
from pathlib import Path
import json

MANIFEST = Path(__file__).with_name('content') / 'Quebrada-Ciega.json'

def load_for_world():
    content = json.loads(MANIFEST.read_text(encoding='utf-8'))
    pins = []
    for items, layer in (('pois','landmarks'),('hunts','hunts'),('resource_patches','resources')):
        for item in content[items]:
            x, z, y = item['anchor']
            pins.append(dict(id=item['id'], name=item['name'], x=x, z=z, y=y, layer=layer,
                             status=item['status'], desc=item['description']))
    return dict(content=content, atlasPins=pins)
