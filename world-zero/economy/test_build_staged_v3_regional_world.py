import gzip,json,os,subprocess,unittest
from pathlib import Path
from build_exploration_save import make_level
import build_staged_v3_regional_world as m
from stormfern_usable_repair_reserve import read,bundle

class StagedMetadata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        names=('COMPACT','EXPANDED','CANONICAL','SERVER','STAGED')
        if not all(os.getenv('ORIGINS_STAGED_'+n) for n in names):raise unittest.SkipTest('exact staged sources and native JAR required')
        cls.paths=tuple(Path(os.environ['ORIGINS_STAGED_'+n]) for n in names)
        cls.args=tuple(p.read_bytes() for p in cls.paths[:3]);cls.result=cls.paths[4].read_bytes();cls.files=read(cls.result,m.source.current.c.sha(cls.result));cls.proof=json.loads(cls.files['STAGED-Review-Proof.json'])
        cls.packs={k:cls.files[m.STAGED_WORLD+'datapacks/'+k] for k in m.ORDERED_PACKS};cls.level=cls.files[m.STAGED_WORLD+'level.dat']
        cls.old=read(cls.args[1],m.source.EXPANDED)[m.source.WORLD+'level.dat'];cls.spawn=tuple(cls.proof['spawn'])

    def test_exact_staged_archive_rebuild_and_no_install_state(self):
        raw,proof=m.assemble(*self.args,'/usr/bin/java',self.paths[3]);self.assertEqual(raw,self.result)
        self.assertEqual(m.source.current.c.sha(raw),'fccea2643b53c4c2be0152dec519600763b4737713800992bf18af681073b67c')
        self.assertEqual(len([k for k in self.files if '/region/' in k]),55);self.assertEqual(len([k for k in self.files if '/datapacks/' in k]),29)
        self.assertFalse(any('/playerdata/' in k or '/data/' in k or k.endswith(('session.lock','eula.txt','server.properties')) for k in self.files))
        self.assertEqual(proof['enabled'],['vanilla']);self.assertEqual(proof['orderedDisabled'],['file/'+k for k in m.ORDERED_PACKS]);self.assertFalse(proof['serverStarted'])
        self.assertEqual(proof['nativeMetadata']['actualStagedFunctionReferences'],2201);self.assertEqual(len(proof['loadAudit']['armedWrites']),34)

    def test_metadata_only_two_fields_changed_raw_and_old_guard_still_closed(self):
        old,prior=m.parse_level(self.old);new,now=m.parse_level(self.level)
        self.assertEqual({k for k in prior if prior[k]!=now[k]},{'DataPacks','LevelName'})
        for key in ('DataPacks','LevelName'):new=new.replace(m.serialize(key,now[key]),m.serialize(key,prior[key]),1)
        self.assertEqual(new,old)
        with self.assertRaises(ValueError):make_level(self.spawn,survival_trial=True,pack_names=m.ORDERED_PACKS,assembled_trial=True)
        with self.assertRaises(ValueError):m.staged_level(self.old+b'\x00')

    def test_native_codec_refuses_wrong_enabled_pack(self):
        raw,doc=m.parse_level(self.level);old=doc['DataPacks'];bad={'Enabled':['vanilla','file/'+m.ORDERED_PACKS[0]],'Disabled':old['Disabled'][1:]}
        raw=gzip.compress(raw.replace(m.serialize('DataPacks',old),m.serialize('DataPacks',bad),1),mtime=0)
        with self.assertRaises(subprocess.CalledProcessError) as err:m.native_parser(raw,self.spawn,self.packs,'/usr/bin/java',self.paths[3])
        self.assertIn('Native decoded list differs',err.exception.stdout+err.exception.stderr)

    def test_nonzero_default_arm_is_detected_before_staging(self):
        packs=dict(self.packs);key='ORIGINS-Regional-Cook-Expansion-OFF.zip';data=read(packs[key],m.source.current.c.sha(packs[key]));path='data/origins_cook_supply_expansion/function/load.mcfunction';data[path]=data[path].replace(b'#armed owcse_gate 0',b'#armed owcse_gate 1',1);packs[key]=bundle(data)
        with self.assertRaises(ValueError):m.load_gate_audit(packs)
        with self.assertRaises(ValueError):m.assemble(self.args[0]+b'\0',*self.args[1:],'/usr/bin/java',self.paths[3])

if __name__=='__main__':unittest.main()
