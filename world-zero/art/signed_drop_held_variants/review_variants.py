"""Verify thirty-four alternative rasters, explicitly retain existing preview art and holds."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
ART=HERE.parent
sys.path.insert(0,str(ART/'signed_drop_native16_candidates'))
from audit_coverage import audit,render,require

ASSOCIATIONS={
 'Fault Eyelet':('F089','Faultline Chain','square link vs generic ring; still hardware'),
 'Boreweight':('F090','Plumbhook','short dark plumb weight with brass suspension; may read pendant'),
 'Keystone Nodule':('F069','Hewn Shelter','squared wedge-stone; could be a tooth'),
 'Scentglass Lens':('F073','Scentglass Visor','horizontal glass face; could be an amber chip'),
 'Magnetite Scale':('F033','Riveted Oreguard','ferrous stacked lamellae; may be confused with flint'),
 'Hollow Hornstone':('F075','Pursuit Horn','curved tip and hollow base; fossil horn silhouette is better but hollow small'),
 'Scentstone Nodule':('F028','Trackplate Greaves','porous matte nodule; still ordinary rock'),
 'Shear Serration':('F054','Mantid Sickles','saw-edge chitin segment; pointed leaf ambiguity persists'),
 'Serrate Barb':('F059','Scree Fletch Bow','slim rigid spine; still close to enlarged serration'),
 'Crimson Barb':('F060','Forktail Knives','single hooked red spur; may read claw'),
 'Scree Quill':('F059','Scree Fletch Bow','broad natural feather vane; avoid confusion with rigid barb'),
 'Fork Quill':('F060','Forktail Knives','deep split paired vanes; may read a fork'),
 'Canopy Barb':('F053','Canopy Recurve','hooked green spur; may read a curled leaf'),
 'Spore Fiber':('F087','Pilgrim Spore Tin','capped green clusters; plant-root ambiguity persists'),
 'Dune Fiber':('F082','Duneglass Goggles','dry strands with open forks; may read straw'),
 'Dewspun Cord':('F055','Foldleaf Buckler','loop and dew-drop; may read jewelry'),
 'Cloudglass Needle':('F030','Rimeglass Nozzle','long glass taper; may read ice shard'),
 'Magma Nodule':('F078','Basalt Bellows','open molten core; may read coal or ore'),
 'Tension Fiber':('F046','Quarry Knuckles','paired taut diagonal strands; may still read thread'),
 'Frost Silk':('F023','Reed Loom Focus','folded oval turns; may read a loop of cord'),
 'Tacking Silk':('F044','Spool Talons','three sticky tack pads; still curved thread'),
 'Chitin Shaving':('F054','Mantid Sickles','open curved translucent ribbon; still resembles curved plant'),
 'Gill Pulp':('F057','Silt Gill Censer','ribbed soft gill fan; may read scallop'),
 'Night Pollen':('F049','Spore Mortar','loose multi-lobed granules; dust specificity remains uncertain'),
 'Coiled Fleece':('F048','Fleece Grounder','rounded spiral locks; still wool'),
 'Conductive Tuft':('F056','Forkflash Claws','tall stiff gold ridges; may read spark or brush'),
 'Scree Chip':('F069','Hewn Shelter','flat light angled chip; generic mineral ambiguity'),
 'Rock Fragment':('F081','Quarry Gorget','two-lobed dark gray block; generic stone ambiguity'),
 'Grainstone':('F085',"Surveyor's Jaw",'sediment layering; may read sandstone block'),
 'Scree Meal':('F076','Strata Ram','low coarse powder mound; may resemble dust'),
 'Warm Fur':('F073','Scentglass Visor','long russet ragged hairs; generic fur ambiguity'),
 'Softfelt Tuft':('F074','Pebblekeeper Satchel','pale folded pad; generic soft fabric ambiguity'),
 'Heat-Treated Fiber':('F080','Cinder Cleats','darkened tips and scorch bands; forked fiber ambiguity'),
 'Counterglow Wick':('F086','Saffron Shutter','braided cloth with scorched heel; can resemble glowing fork'),
}

def review(source,catalog):
    baseline=audit(catalog)
    exact={r['name']:r for r in baseline['items']}
    holds=json.loads((ART/'signed_drop_native16_candidates/quality_holds.json').read_text())['holds']
    b={x['id']:x for x in json.loads(catalog.read_bytes())['batch']}
    v=json.loads(source.read_text())
    require(v['schema']=='origins/signed-drop-held-variants/1' and v['unbound'] is True
            and v['catalogSHA256']==baseline['catalogSHA256'],'exact variant source')
    seen=set();items=[]
    for row in v['studies']:
        m=row['manual'];name=m['name'];slug=row['study']
        require(name in ASSOCIATIONS and name in holds and name not in seen,'unexpected variant or removed hold')
        f,equipment,note=ASSOCIATIONS[name]
        require(m['family']==f and m['category']==exact[name]['category'] and f in exact[name]['families']
                and any(i['item']==equipment for i in b[f]['equipment'])
                and name in b[f]['recipe']['components'],'canonical material association mismatch')
        require(slug==name.lower().replace(' ','_').replace('-','_')+'_alt','invalid variant slug')
        im=render(row)
        require(im.size==(16,16) and min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<16,'exact margin/grid')
        digest=sha256(im.tobytes()).hexdigest()
        require(digest!=exact[name]['rgbaSha256'],'variant not changed')
        seen.add(name);items.append((slug,im,{'name':name,'family':f,'equipmentAssociation':equipment,
                    'priorRGBA':exact[name]['rgbaSha256'],'alternativeRGBA':digest,'heldAmbiguity':note}))
    require(seen==set(ASSOCIATIONS)==set(holds),'incomplete variant batch or held baseline changed')
    return items,{'schema':'origins/signed-drop-held-variants-review/1','catalogSHA256':baseline['catalogSHA256'],
                  'baselineCoverageRetained':baseline['candidateSourceLabels'],'baselineHoldsRetained':len(holds),
                  'alternativeCount':len(items),'reviewOnly':True,'mountAuthorized':False,'nativeClientObserved':False,
                  'items':[x[2] for x in items]}

def export(source,catalog,out):
    items,proof=review(source,catalog);out.mkdir()
    for slug,im,_ in items:im.save(out/(slug+'.png'))
    (out/'Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('source','catalog','out'):p.add_argument(name,type=Path)
    a=p.parse_args();export(a.source,a.catalog,a.out)
