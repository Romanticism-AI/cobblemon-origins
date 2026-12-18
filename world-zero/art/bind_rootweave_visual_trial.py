"""Explicit optional visual for the exact paid Rootweave identity; no issuance."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from bind_canonical_workshop_art import archive, carrier, model, select, tex
from pixel_studio_seed import glyph
from pixel_studio_tools_specimens import DAILY_STUDIES

BASE='c74b50c5bda2030141dd027f7d895622cfce231a8a7b61e2785d16f46225810b'
BASE_DARK_EDGE_REVIEW='1497c40d97fab639adcca1e9e6f328d26ffb0c74f2fcac06eac730c2bdd0af45'
# The canonical allowlisted receipt is compared by full file bytes below.
RECEIPT="be831fd6fc31d2514aec782ee11e64364d9105d1650f9e1c0b932da00726be81"
CMD=423274
REF='origins_rootweave_art:item/rootweave_shears'
FALLBACK='origins_regional:item/base_shears'


def checked(path,expected,reason):
    b=path.read_bytes()
    if sha256(b).hexdigest()!=expected:raise ValueError(reason)
    return b


def build(base,evidence,output):
    raw=base.read_bytes()
    previous=sha256(raw).hexdigest()
    if previous not in (BASE,BASE_DARK_EDGE_REVIEW):
        raise ValueError('previous tested native-pixel components pack required')
    report=json.loads(checked(evidence,RECEIPT,'exact prior private issued-tool receipt required'))
    required=('privateTierTwoIssued','boundToSameIssuedProfile','exactlyOneQ2Spent',
              'exactlyOneToolIssuedAndRecoveredOnRejoin','sameSessionAndRejoinDuplicateDenied')
    if (report['rootweaveCMD']!=CMD or not all(report[k] is True for k in required)
            or report['authenticatedPlayerVerified'] or report['gatheringWithIssuedToolProven']):
        raise ValueError('not the scoped native issued-tool identity')
    with ZipFile(BytesIO(raw)) as z:
        files={n:z.read(n) for n in z.namelist()}
        if len(files)!=len(z.namelist()) or z.testzip() is not None:
            raise ValueError('malformed previous art pack')
    before=dict(files)
    path=carrier('shears'); prior=json.loads(files[path])
    if prior.get('overrides')!=[
         {'predicate':{'custom_model_data':423230},'model':'origins_regional:item/stormkeeper_shears'},
         {'predicate':{'custom_model_data':423231},'model':FALLBACK}]:
        raise ValueError('vanilla shears neighbor contract changed')
    if model(REF) in before or tex(REF) in before:
        raise ValueError('rootweave namespace already used')
    updated={**prior,'overrides':prior['overrides']+[
        {'predicate':{'custom_model_data':CMD},'model':REF},
        {'predicate':{'custom_model_data':CMD+1},'model':FALLBACK}]}
    for k in (None,0,1,423229,423230,423231,423260,CMD-1,CMD,CMD+1,500000):
        if select(updated,k)!=(REF if k==CMD else select(prior,k)):
            raise ValueError('unsafe shader or adjacent selector')
    files[path]=(json.dumps(updated,indent=2,sort_keys=True)+'\n').encode()
    files[model(REF)]=(json.dumps({'parent':'minecraft:item/generated','textures':{'layer0':REF}},
                                 indent=2,sort_keys=True)+'\n').encode()
    _,_,rows,palette,_=next(s for s in DAILY_STUDIES if s[0]=='rootweave_shears')
    im=glyph(rows,palette);f=BytesIO();im.save(f,format='PNG');files[tex(REF)]=f.getvalue()
    if before.keys()-files.keys() or files.keys()-before.keys()!={model(REF),tex(REF)} or {
       n for n in before if before[n]!=files[n]}!={path}:
        raise ValueError('unrelated visual bytes changed')
    final=archive(files)
    output.mkdir()
    (output/'ORIGINS-Rootweave-Optional-Workshop-1.21.1.zip').write_bytes(final)
    witness={'schema':'origins/rootweave-offline-visual-1.21.1/1','inputPackSHA256':previous,
             'issuedIdentityEvidenceSHA256':RECEIPT,'packSHA256':sha256(final).hexdigest(),
             'carrier':'minecraft:shears','cmd':CMD,'state':'one static inventory/held sprite, not a custom held mesh',
             'neighborPreserved':True,'previousVanillaSelectorsPreserved':True,'mounted':False,
             'clientRendered':False,'runtimeBehaviorEnabled':False}
    (output/'Rootweave-Pixel-Visual-Proof.json').write_text(json.dumps(witness,indent=2)+'\n')
    return witness


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','evidence','output'):p.add_argument(n,type=Path)
    a=p.parse_args();print(json.dumps(build(a.base,a.evidence,a.output),indent=2))
