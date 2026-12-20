"""Current compiler-to-candidate regression, independent of the historical ZIP."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
import json

import canonical_frostpine as frostpine
import canonical_stormfern as stormfern
from build_private_runtime_trial import build
from gathering_practice_candidate import LANES, fenced
from gathering_wear_candidate import use_fresh_stock
from test_gathering_denial_conservation import check_denials


def stage(root):
    # Synthetic bind inputs for checking the actual compilers' emitted commands.
    # No native site, player or save is represented by this fixture.
    pine=[{'id':f'p{i}','host':(10+i*4,70,5),'feet':(9+i*4,70,5),
           'root_support':'tuff','foot_support':'tuff'} for i in range(3)]
    fern=[{'id':n,'host':h,'feet':f,'soil':'tuff','floor':'tuff'}
          for n,h,f in stormfern.ANCHORS]
    court={'code':2,'anchor':(672,79,290),
           'pad':[(x,78,z,'tuff') for x in (671,672,673) for z in (289,290,291)]}
    leafs=[frostpine.build(pine),stormfern.build(fern,court)]
    metadata=['origins-canonical-frostpine-evidence.json','origins-canonical-stormfern-proof.json']
    paths=[]
    for lane,files,proof in zip(LANES,leafs,metadata):
        path=root/lane.filename
        with ZipFile(path,'x') as z:
            z.writestr('pack.mcmeta','{"pack":{"pack_format":48,"description":"Synthetic parser fixture"}}')
            z.writestr(proof,'{}')
            if lane.realm==2:
                z.writestr('data/origins_canonical_stormfern/item_modifier/consume_one.json',
                           json.dumps(stormfern.CONSUME_ONE))
            for tag in ('load','tick'):
                z.writestr(f'data/minecraft/tags/function/{tag}.json',
                           json.dumps({'values':[f'origins_canonical_{lane.provider}:{tag}']}))
            for name,body in sorted(files.items()):
                z.writestr(f'data/origins_canonical_{lane.provider}/function/{name}.mcfunction',body)
        paths.append(path)
    return paths


class FreshDeferredGathering(TestCase):
    def test_current_pair_retains_only_the_same_providers_and_all_six_denials(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            paths=stage(root)
            before=[fenced(p.read_bytes()) for p in paths]
            unchanged=root/LANES[2].filename
            unchanged.write_bytes(b'Moltres is not a transformation target')
            use_fresh_stock([*paths,unchanged])
            self.assertEqual(unchanged.read_bytes(), b'Moltres is not a transformation target')
            self.assertEqual(sorted(p.name for p in root.iterdir()),sorted(p.name for p in [*paths,unchanged]))
            for lane,path,stock in zip(LANES,paths,before):
                files=fenced(path.read_bytes())
                stamp=json.loads(files['origins-deferred-gathering-wear-candidate.json'])
                self.assertNotIn('baseline_source',stamp)
                self.assertEqual(stamp['scope'],'fresh_private_compiler_not_historical_native_replay')
                prefix=f'data/origins_canonical_{lane.provider}/function/'
                self.assertEqual(stock[prefix+'load.mcfunction'],files[prefix+'load.mcfunction'])
                self.assertEqual(stock[prefix+'tick.mcfunction'],files[prefix+'tick.mcfunction'])
                nodes=[k.removeprefix(prefix+'hit/').removesuffix('.mcfunction')
                       for k in stock if k.startswith(prefix+'hit/')]
                self.assertEqual(len(nodes),3)
                for node in nodes:
                    check_denials(files,stock,lane,node)
                    end=files[prefix+'finish/'+node+'.mcfunction'].decode()
                    self.assertEqual(sum(line.endswith(' '+str(3)) and line.startswith('scoreboard players remove')
                                         for line in end.splitlines()),1)
                self.assertNotIn(b'players remove',files[prefix+'wear.mcfunction'])

    def test_refusal_does_not_rewrite_other_provider_or_create_archive(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            pine,fern=stage(root)
            original=pine.read_bytes()
            fern.unlink()
            with self.assertRaises(ValueError):
                use_fresh_stock([pine])
            with ZipFile(fern,'x') as z:
                z.writestr('pack.mcmeta','unbound provider')
            with self.assertRaises(ValueError):
                use_fresh_stock([pine,fern])
            self.assertEqual(pine.read_bytes(),original)
            output=root/'no-bundle'
            with self.assertRaisesRegex(ValueError,'physical harvest'):
                build(None,None,None,None,output,deferred_gathering_wear=True)
            self.assertFalse(output.exists())

    def test_refuse_variant_stacking_even_if_one_of_the_pair_was_changed(self):
        with TemporaryDirectory() as tmp:
            paths=stage(Path(tmp))
            use_fresh_stock(paths)
            before=[p.read_bytes() for p in paths]
            with self.assertRaises(ValueError):
                use_fresh_stock(paths)
            self.assertEqual(before,[p.read_bytes() for p in paths])
