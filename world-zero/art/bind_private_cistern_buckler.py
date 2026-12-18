"""Create a local 1.21.1 review binding from pristine shield dispatch, never from a custom pack."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

from cistern_buckler import NAME,REF,NS,KEY,CMD,data

PREFIX='assets/'+NS+'/models/item/'
STOCK_BLOCK='minecraft:item/shield_blocking'
STOCK_SHA256='619a4d34e2ebea521f300ead8b961aa4a275a291949823af8371da1d92eed13e'
FALLBACK=NS+':item/pristine_shield_fallback'
VANILLA={'predicate':{'blocking':1},'model':'item/shield_blocking'}


def binding(pristine):
    """Reject user pack overrides; exact stock-only fencing for Java CMD thresholds."""
    if (not isinstance(pristine,dict) or pristine.get('parent')!='builtin/entity'
        or pristine.get('overrides') not in ([VANILLA],[{'predicate':{'blocking':1},'model':STOCK_BLOCK}])):
        raise ValueError('Require the pristine Java 1.21.1 shield root with its single blocking predicate')
    stock=pristine['overrides'][0]['model']
    if ':' not in stock:stock='minecraft:'+stock
    base={k:v for k,v in pristine.items() if k!='overrides'}
    root={**base,'overrides':[
        pristine['overrides'][0],
        {'predicate':{'custom_model_data':CMD},'model':REF},
        {'predicate':{'custom_model_data':CMD,'blocking':1},'model':REF+'_blocking'},
        {'predicate':{'custom_model_data':CMD+1},'model':FALLBACK},
        {'predicate':{'custom_model_data':CMD+1,'blocking':1},'model':stock},
    ]}
    return root,base


def export(stock,out):
    raw=stock.read_bytes()
    if sha256(raw).hexdigest()!=STOCK_SHA256:
        raise ValueError('This binder requires the byte-exact 1.21.1 official pristine shield model')
    root,fallback=binding(json.loads(raw))
    _,assets=data()
    proof=dict(schema='origins/cistern-buckler-preview-binding/1',item=NAME,resourcePackFormat=34,
               stockShieldModelSha256=sha256(raw).hexdigest(),candidateCmd=CMD,
               carrier='minecraft:shield',defaultInstall=False,nativeClientRenderVerified=False)
    files={**assets, 'assets/minecraft/models/item/shield.json':root,
           PREFIX+'pristine_shield_fallback.json':fallback,'Asset-Binding-Proof.json':proof,
           'pack.mcmeta':dict(pack=dict(pack_format=34,description='ORIGINS: isolated Cistern Buckler preview'))}
    with ZipFile(out,'x') as z:
        for n,v in sorted(files.items()):
            payload=v if isinstance(v,bytes) else (json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
            z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),payload,ZIP_DEFLATED,compresslevel=9)
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--pristine-shield-json',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();print(json.dumps(export(a.pristine_shield_json,a.out),indent=2))
