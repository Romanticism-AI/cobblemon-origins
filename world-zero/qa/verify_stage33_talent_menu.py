"""Exact offline stock 1.21.1 parser for new independent menu."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from hashlib import sha256
import sys,json
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'combat'));sys.path.insert(0,str(ROOT));
from stage33_talent_menu import build
from export_minecraft import make_preset
from verify_with_minecraft import audit

def verify(server_jar,java):
    with TemporaryDirectory(prefix='origins-stage33-talent-menu-') as t:
        root=Path(t);core=root/'core.zip';menu=root/'ORIGINS-Stage33-Talent-Menu-OFF.zip';raw=build();menu.write_bytes(raw)
        pin=sha256(raw).hexdigest()
        if pin!='6305a2aa3cb357c9adedf0b82fc3fb06308b1f401d1f9611859de29618b13da9':raise ValueError('exact menu archive changed')
        with ZipFile(core,'x') as z:
            z.writestr('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'Offline parser fixture only'}}));z.writestr('data/origins_zero/worldgen/world_preset/void.json',json.dumps(make_preset()))
        audit(core,java,server_jar,(menu,));print(json.dumps({'archive':pin,'choiceCount':90,'serverStarted':False,'runtimeMounted':False,'nativeEffects':False}))
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--server-jar',type=Path);p.add_argument('--java',default='java');a=p.parse_args();verify(a.server_jar,a.java)
