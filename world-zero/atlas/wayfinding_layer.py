"""The approved offline atlas can preview exact redraws without touching Minecraft."""
from base64 import b64encode
from hashlib import sha256
from io import BytesIO
import json
from zipfile import ZipFile

PIN='7ceed53cb13bf405c1c764919e5cf490d99be3318a61c9b162a84298c8435059'
REALMS=('articuno','zapdos','moltres')
COMMON=('common_dungeon','common_resource','common_route','common_sanctuary','common_station')
CAPSTONES=('iceglass_relay','fulgar_runworks','blackglass_hoist','whiteout_roost','thunderhead_array','ashen_crown')
GLYPHS=set(COMMON)|set(CAPSTONES)|{realm+'_'+x for realm in REALMS for x in ('dungeon','route','station')}


def read(raw):
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError('Expected the exact final reviewed wayfinding bundle')
    atlas={}
    with ZipFile(BytesIO(raw)) as z:
        manifest=json.loads(z.read('Indice.json'))
        if manifest['reviewed']!=23 or manifest['runtime_mounted'] is not False:
            raise ValueError('Unsafe or wrong scope wayfinding source')
        for name in sorted(GLYPHS):
            info=z.getinfo(f'Iconos/{name}/16px.png')
            if info.file_size>8192 or name not in manifest['items']:
                raise ValueError('Wayfinding marker provenance does not match')
            art=z.read(info)
            atlas[name]='data:image/png;base64,'+b64encode(art).decode('ascii')
    return atlas
