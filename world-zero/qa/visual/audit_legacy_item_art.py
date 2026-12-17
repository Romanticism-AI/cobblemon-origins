"""Javap-only check of the offline Mojang Java 1.21.1 assets/legacy model dispatcher."""
from argparse import ArgumentParser
from hashlib import sha1
import json
from pathlib import Path
from subprocess import check_output
from zipfile import ZipFile
from item_art_pack import PACK_FORMAT, PAPER

CLIENT_SHA1 = '30c73b1c5da787909b2f73340419fdf13b9def88'
MAPPINGS_SHA1 = '2244b6f072256667bcd9a73df124d6c58de77992'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def audit(jar, mappings, javap):
    require(sha1(jar.read_bytes()).hexdigest()==CLIENT_SHA1,'Unknown Mojang Java client')
    require(sha1(mappings.read_bytes()).hexdigest()==MAPPINGS_SHA1,'Unknown Mojang Java client mappings')
    with ZipFile(jar) as z:
        version=json.loads(z.read('version.json'))
        require(version['id']=='1.21.1' and version['pack_version']['resource']==PACK_FORMAT,'Wrong pack format')
        require(json.loads(z.read('assets/minecraft/models/item/paper.json'))==PAPER,'Vanilla paper changed')
    names=dict(row.removesuffix(':').split(' -> ') for row in mappings.read_text().splitlines()
               if row.startswith('net.minecraft.') and row.endswith(':') and ' -> ' in row)
    def disasm(name):
        return check_output([str(javap),'-p','-c','-classpath',str(jar),names[name]],text=True,timeout=15)
    base='net.minecraft.client.renderer.block.model.ItemOverrides'
    constructor=disasm(base)
    matcher=disasm(base+'$BakedOverride')
    props=disasm('net.minecraft.client.renderer.item.ItemProperties')
    data=names['net.minecraft.world.item.component.CustomModelData']
    require('iinc          6, -1' in constructor and 'List.size:()I' in constructor,
            'Native override ordering changed')
    require('fcmpg' in matcher and 'ifge' in matcher,'Native threshold comparison changed')
    require('String custom_model_data' in props and f'Method {data}.a:()I' in props
            and 'i2f' in props.split(f'Method {data}.a:()I',1)[1].split('freturn',1)[0],
            'Native custom data integer projection changed')
    entity_type=disasm('net.minecraft.world.entity.EntityType')
    ctx=disasm('net.minecraft.world.item.ItemDisplayContext')
    display=disasm('net.minecraft.world.entity.Display$ItemDisplay')
    stand=disasm('net.minecraft.client.renderer.entity.ArmorStandRenderer')
    head=disasm('net.minecraft.client.renderer.entity.layers.CustomHeadLayer')
    head_name=names['net.minecraft.client.renderer.entity.layers.CustomHeadLayer']
    context_name=names['net.minecraft.world.item.ItemDisplayContext']
    require('String armor_stand' in entity_type and 'String mannequin' not in entity_type,
            'Unexpected technical mannequin entity registry')
    require('String head' in ctx and 'String item_display' in display and f'Field {context_name}.j:' in display,
            'Standalone item-display HEAD context changed')
    require(f'class {head_name}' in stand and f'Field {context_name}.f:' in head,
            'ArmorStand HEAD rendering path changed')
    return {'schema':'origins/legacy-visual-carrier-abi/1','version':'1.21.1','packFormat':PACK_FORMAT,
            'clientSha1':CLIENT_SHA1,'mappingsSha1':MAPPINGS_SHA1,'vanillaPaperBaseExact':True,
            'legacyUsesReverseThreshold':True,'minecraftMannequinRegistered':False,
            'itemDisplayHeadTransformParsed':True,'armorStandRendersHeadItems':True,'nativeClientLaunched':False,'visualVerificationPerformed':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--client',type=Path,required=True)
    p.add_argument('--client-mappings',type=Path,required=True)
    p.add_argument('--javap',required=True)
    args=p.parse_args()
    print(json.dumps(audit(args.client,args.client_mappings,args.javap),indent=2))
