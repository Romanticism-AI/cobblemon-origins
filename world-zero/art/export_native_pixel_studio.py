"""Deterministic sprite source pack; it contains no Minecraft routing."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from audit_native_pixel_coverage import ISSUED
from bind_canonical_workshop_art import archive
from pixel_studio_actions import ACTION_STUDIES, ACTION_SOURCE
from pixel_studio_archival_gear import ARCHIVAL_GEAR,ARCHIVAL_GEAR_CODES
from pixel_studio_components import COMPONENT_STUDIES
from pixel_studio_consumables import CONSUMABLE_STUDIES, ARCHIVED_IDENTITIES
from pixel_studio_drops import DROP_STUDIES, DROP_PROVENANCE
from pixel_studio_equipment import EQUIPMENT_PROVENANCE, STUDIES as EQUIPMENT_STUDIES
from pixel_studio_materials import MATERIAL_STUDIES
from pixel_studio_prep import PREP_STUDIES,PREP_ARCHIVE
from pixel_studio_seed import STUDIES,glyph
from pixel_studio_tools_specimens import TOOL_STUDIES,DAILY_STUDIES,PROVENANCE
from pixel_studio_workshop_revision import ALTERNATIVES

GROUPS={
    'starter-and-workshop':STUDIES,'materials':MATERIAL_STUDIES,'equipment':EQUIPMENT_STUDIES,
    'components':COMPONENT_STUDIES,'species-drops':DROP_STUDIES,'tools':TOOL_STUDIES,
    'gathering':DAILY_STUDIES,'action-states':ACTION_STUDIES,'archived-consumables':CONSUMABLE_STUDIES,
    'archived-prep':PREP_STUDIES,
    'archived-idle-gear':ARCHIVAL_GEAR,
}
EXPLICIT={**EQUIPMENT_PROVENANCE,**DROP_PROVENANCE,**ACTION_SOURCE,**PROVENANCE,**
          {i:f'Historical identity {n}; no live item assignment.' for i,n in
           (ARCHIVED_IDENTITIES|PREP_ARCHIVE).items()},
          **{i:f'Historical default/idle equipment {n}; not a current skin.' for i,n in ARCHIVAL_GEAR_CODES.items()}}
SOURCES=(
    'pixel_studio_seed.py','pixel_studio_materials.py','pixel_studio_components.py','pixel_studio_equipment.py',
    'pixel_studio_drops.py','pixel_studio_tools_specimens.py','pixel_studio_actions.py','pixel_studio_consumables.py',
    'pixel_studio_prep.py','pixel_studio_archival_gear.py','pixel_studio_workshop_revision.py','NATIVE-PIXEL-ART-DIRECTION.md','NATIVE-PIXEL-ISSUER-COVERAGE.json',
)


# Only review observations for these exact pixels, not transferable to a new
# drawing that happens to have the same item name. Unknown is not approved.
READBACKS={
    'blackglass_rivet':('b792a2c2dbf126294cb7521250166949d156f662e9429cf9613a609b1f134870',
                        'split-recognition', 'Recognized as a copper tack or nail in two slots. Exact fastener not identified.'),
    'thermal_mantle':('1907f57e2b60d87506490f2b664bb4b5b15ebd0d2b779f8607bab64ecfa26e5d',
                     'split-recognition', 'One independent read saw a hooded garment, possibly a robed figure.'),
    'nightglass_visor':('7c9a9b33056f4eb211b6a3a9af8635fb791db72c1083a0f6360ab68a5f6aa166',
                       'recognized-in-sampled-slots', 'Independent first-read saw purple goggles in both slots, not an equipped client check.'),
    'harmony_ribbon':('25773a54528cf9df6c0eb0be3af77b904ea6c0197076264199aeaf6c60f22a6c',
                      'category-confusion', 'The exported original read as a crab or insect. Other detached drafts have no install approval.'),
    'rift_ring':('e46e3fcadeaa734ae280cb658d0185c9959280b4e920daa9aaf656b28a411cef',
                     'recognized-in-sampled-slots', 'One blind read gave round copper ring or bracelet. Fracture clarity not validated.'),
    'rift_scepter':('a29083348d84aae96b506a13aa0759eb6cb409720a2e8ddccde396ddebe6874f',
                    'split-recognition', 'Read as a hooked twig or staff; the focus is not yet unmistakable.'),
    'lullaby_microphone':('af3f6adc441f22b0bb4a171fc38f2c87661e96f079fc372bcfc7d2e730d2e271',
                          'split-recognition', 'Upright microphone in one blind check, hand mirror in another. No client rendering.'),
    'stormfern_wrap':('64d3f0357891d788c040512d6b246f20403c2eb5c6dca9a7a3fb5449ac9e2bfc',
                      'split-recognition', 'A blunt green bundle, but rolled leaves were a stronger read than cloth.'),
    'reedlock_poultice':('c23aa2643058ddceca35639d3ec837565994aff380c25d26b7bec92b81c4d300',
                        'split-recognition', 'One blind reader saw folded cloth; the dark slot still suggested food wrap.'),
    'stormkeeper_shears':('0f3888d2180d6184d94b02c4e3acc4cd6fc052af1b0565095448b9cc95f836e4',
                        'recognized-in-sampled-slots', 'One independent first-read identified open shears on both backgrounds. No client rendering.'),
    'ashford_pick':('760d37a923d7a39e3b97357c9c0e5ea7b7025d971d50bf56a2d544b1c819f108',
                    'recognized-in-sampled-slots', 'One independent first-read identified a pick on both backgrounds. No client rendering.'),
    'wickglass_lantern':('9c286ed592f41f6f0ac7cdec7b96d83c52988116190a663991fd3c6fa31690ac',
                         'split-recognition', 'Cage lantern in two reviews; a hooded portrait in another.'),
    'stonefist_gauntlets':('0540d46e1f3e17ab855440a4d1a4c9ecdb944f1a988a9de811724d98d97d1018',
                           'split-recognition', 'Glove, shield or pack; not accepted as item art.'),
    'loom_bow_pull2':('e49360f6ef86eb265c52caedc0d975408fe910b7b354a8c61953648e3bec9761',
                     'recognized-in-sampled-slots', 'Nocked bow on both backgrounds; no client pose or animation approval.'),
}


def editorial_readback(ident, im):
    record=READBACKS.get(ident)
    if record is None or record[0]!=sha256(im.tobytes()).hexdigest():
        return {'state':'unkeyed-in-this-bundle','reason':'No first-read conclusion tied to these exact pixels.'}
    return {'state':record[1],'reason':record[2],'exactRGBA256':record[0]}


def build(output):
    mix={}
    records={}
    live={ident:{'historicLiteralCarrier':base,'historicLiteralCMD':code} for (base,code),ident in ISSUED.items()}
    alternates={n:(g,p) for n,_,g,p in ALTERNATIVES}
    chosen={n:alternates[alt] for n,alt in {
        'frostpine_timber':'frostpine_timber','wickglass_lantern':'wickglass_lantern_clear_loop',
        'loom_bow_pull2':'loom_bow_pull2','reedlock_poultice':'reedlock_poultice_folded_compress',
        'stormfern_wrap':'stormfern_wrap_short_roll','lullaby_microphone':'lullaby_microphone_frontal_mesh',
        'blackglass_rivet':'blackglass_rivet',
        'rift_ring':'rift_ring_oval',
        'thermal_mantle':'thermal_mantle_shoulderfall',
    }.items()}
    for section,group in GROUPS.items():
        for ident,title,rows,colors,_ in group:
            if ident in records:raise ValueError('study identifier duplicated '+ident)
            if ident in chosen:
                grid,colors=chosen[ident]
                rows=tuple((0,y,r) for y,r in enumerate(grid) if r!='.'*16)
            im=glyph(rows,colors)
            io=BytesIO();im.save(io,format='PNG')
            key=f'sprites/{section}/{ident}_16.png'
            data=io.getvalue();mix[key]=data
            records[ident]={'label':title,'file':key,'sha256':sha256(data).hexdigest(),
                            'nativeSize':[16,16],'firstRead':editorial_readback(ident,im),**live.get(ident,{})}
            if ident in EXPLICIT:records[ident]['identityNote']=EXPLICIT[ident]
    source=Path(__file__).resolve().parent
    for name in SOURCES:mix['fuente/'+name]=(source/name).read_bytes()
    mix['Study-Index.json']=(json.dumps({'nativeStudyCount':len(records),'clientRendered':False,
        'installablePack':False,'automatedVisualApproval':False,'items':records},ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
    mix['LEEME.txt']=('PNG originales de inventario: estudios de arte de 16 x 16.\n'
                      'Este ZIP no se instala como pack. No contiene modelos, texturas vanilla,\n'
                      'recetas, cambios de equipo, recompensas o permisos de servidor.\n').encode()
    raw=archive(mix)
    with output.open('xb') as f:f.write(raw)
    with ZipFile(output) as z:
        if z.testzip() is not None or any(n.startswith(('assets/','data/')) or n=='pack.mcmeta'
                                           for n in z.namelist()):
            raise ValueError('unexpected router or corrupt study payload')
    return {'studyCount':len(records),'archiveSHA256':sha256(raw).hexdigest(),'pack':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    print(json.dumps(build(p.parse_args().output),indent=2))
