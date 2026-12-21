"""Synthetic fixture bytes plus optional independent released Mojang NBT writer, never live saves."""
from dataclasses import replace
from hashlib import sha256
import gzip,json,os,struct,subprocess,tempfile,unittest
from pathlib import Path
from uuid import UUID
from capture_save_artifact import Scope,Refused,inspect,decode
def u(i):return UUID(int=(1<<64)|i)
def string(s): b=s.encode();return struct.pack('>H',len(b))+b
def field(n,t,data):return bytes([t])+string(n)+data
def compound(*parts):return b''.join(parts)+b'\0'
def root(*parts):return gzip.compress(b'\x0a\0\0'+compound(*parts),mtime=0)
def num(v,kind='i'):return struct.pack('>'+kind,v)
def member(specimen=u(6),species='cobblemon:pidgey',form='normal',trainer=u(5),duplicate=False,flag=None):
    rows=[field('UUID',11,num(4)+specimen.bytes),field('Species',8,string(species)),field('FormId',8,string(form)),
          field('Level',3,num(2)),field('CaughtBall',8,string('cobblemon:poke_ball')),field('PokemonOriginalTrainerType',8,string('PLAYER')),field('PokemonOriginalTrainer',8,string(str(trainer)))]
    if flag:rows.append(field('PokemonData',9,b'\x08'+num(1)+string(flag)))
    if duplicate:rows.append(field('UUID',11,num(4)+specimen.bytes))
    return compound(*rows)
def party(*slots):return root(field('SlotCount',3,num(6)),*slots)
def pc(*slots,backup=(),count=1):
    return root(field('BoxCount',2,num(count,'h')),field('BoxCountLocked',1,num(0,'b')),
                field('BackupStore',10,compound(*backup)),field('UnlockedWallpapers',9,b'\0'+num(0)),
                field('UnseenWallpapers',9,b'\0'+num(0)),field('Box0',10,compound(field('BoxWallpaper',8,string('cobblemon:default')),*slots)))
LEVEL=root(field('Data',10,compound(field('DataVersion',3,num(3955)))))
class Artifact(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name)
        self.paths=[self.base/'level.dat',self.base/'pokemon/playerpartystore/00'/f'{u(5)}.dat',self.base/'pokemon/pcstore/00'/f'{u(5)}.dat']
    def setup(self,party_bytes,pc_bytes,level=LEVEL):
        for f,b in zip(self.paths,[level,party_bytes,pc_bytes]):
            f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
        return self.seal()
    def seal(self):
        dig=[sha256(f.read_bytes()).hexdigest() for f in self.paths]
        manifest={'schema':'origins.capture.stopped-export.v1','deployment':str(u(1)),'world':str(u(2)),
          'reservation':str(u(3)),'originBoot':str(u(4)),'account':str(u(5)),'specimen':str(u(6)),
          'species':'cobblemon:pidgey','seal':str(u(7)),'primarySha256':dict(zip(('level','party','pc'),dig))}
        raw=(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n').encode('ascii')
        scope=Scope(u(1),u(2),u(3),u(4),u(5),u(6),'cobblemon:pidgey',u(7),sha256(raw).hexdigest(),*dig)
        return scope,raw
    def verify(self,scope,raw):return inspect(self.base,scope,raw,True)
    def test_party_pc_primary(self):
        for location,p,c in [('PARTY',party(field('Slot0',10,member())),pc()),('PC',party(),pc(field('Slot4',10,member())))]:
            scope,raw=self.setup(p,c);before=[f.read_bytes() for f in self.paths]
            result=self.verify(scope,raw)
            self.assertEqual(result['location'],location)
            self.assertFalse(result['cleanStopProven']);self.assertFalse(result['nativeRestartProven'])
            self.assertNotIn(str(scope.account),str(result));self.assertNotIn(str(scope.specimen),str(result))
            self.assertEqual(before,[f.read_bytes() for f in self.paths])
    def test_duplicate_wrong_form_or_original(self):
        for p,c in [
            (party(field('Slot0',10,member())),pc(field('Slot4',10,member()))),
            (party(),pc(backup=[field('Slot0',10,member())])),
            (party(field('Slot0',10,member())),pc(backup=[field('Slot0',10,member())])),
            (party(field('Slot0',10,member(form='alola'))),pc()),
            (party(field('Slot0',10,member(species='cobblemon:abra'))),pc()),
            (party(field('Slot0',10,member(trainer=u(9)))),pc()),
            (party(field('Slot0',10,member(duplicate=True))),pc()),
            (party(field('Slot0',10,member(flag='uncatchable'))),pc()),
            (party(field('Slot0',10,member(flag='battleClone'))),pc()),
            (party(field('Slot6',10,member())),pc()),
            (party(),pc(field('Slot30',10,member()))),
            (party(),pc(field('Slot4',10,member()),count=2)),
            (party(),pc())]:
            s,raw=self.setup(p,c)
            with self.assertRaises(Refused):self.verify(s,raw)
    def test_manifest_primary_staleness_temp_and_links(self):
        s,raw=self.setup(party(field('Slot0',10,member())),pc())
        with self.assertRaises(Refused):inspect(self.base,s,raw,False)
        with self.assertRaises(Refused):self.verify(s,raw+b' ')
        with self.assertRaises(Refused):self.verify(replace(s,account=u(10)),raw)
        with self.assertRaises(Refused):self.verify(replace(s,seal=u(10)),raw)
        p=self.paths[1];old=p.with_name(p.name+'.old');old.write_bytes(p.read_bytes())
        p.write_bytes(party())
        with self.assertRaises(Refused):self.verify(s,raw)
        s2,r2=self.seal()
        with self.assertRaises(Refused):self.verify(s2,r2) # .old cannot substitute for primary
        p.write_bytes(old.read_bytes());tmp=p.with_name(p.name+'.temp');tmp.write_bytes(p.read_bytes())
        with self.assertRaises(Refused):self.verify(s,raw)
        tmp.unlink();p.unlink();p.symlink_to(old)
        with self.assertRaises(Refused):self.verify(s,raw)
        p.unlink();p.write_bytes(old.read_bytes());(self.base/'level934.dat').write_bytes(LEVEL)
        with self.assertRaises(Refused):self.verify(s,raw)
        (self.base/'level934.dat').unlink();p.unlink();os.link(old,p)
        with self.assertRaises(Refused):self.verify(s,raw)
    def test_wrong_gzip_or_version(self):
        for b in (LEVEL+b'extra',LEVEL+LEVEL,LEVEL[:-1],b'notgzip'):
            with self.assertRaises(Refused):decode(b)
        s,raw=self.setup(party(field('Slot0',10,member())),pc(),root(field('Data',10,compound(field('DataVersion',3,num(1))))))
        with self.assertRaises(Refused):self.verify(s,raw)
    @unittest.skipUnless(os.getenv('ORIGINS_CAPTURE_ARTIFACT_FIXTURE_CP'),'exact Mojang fixture classpath optional')
    def test_released_native_binary_writer(self):
        subprocess.run(['java','-cp',os.environ['ORIGINS_CAPTURE_ARTIFACT_FIXTURE_CP'],
                   'origins.nativeproof.NativeCaptureArtifactFixture',str(self.base)],check=True,timeout=25)
        s,raw=self.seal()
        self.assertEqual(self.verify(s,raw)['location'],'PC')
if __name__=='__main__':unittest.main()
