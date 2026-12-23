import os,tempfile,time,unittest
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PrivateFormat,NoEncryption
from corrected_woodland_boot_signer import *
U=lambda n:str(UUID(int=n))
H=lambda n:format(n,"064x")
def pk(k):return k.private_bytes(Encoding.DER,PrivateFormat.PKCS8,NoEncryption())

class Test(unittest.TestCase):
 def test_exact_native_request_and_master_authorization(self):
    env=os.getenv("ORIGINS_WOODLAND_BOOT_SIGNER_JAVA_REQUEST")
    raw=Path(env).read_bytes() if env else canonical([REQUEST,dict(world=U(1),deployment=U(2),boot=U(3),stage=WOODLAND,geometry=GEOMETRY[WOODLAND],packset=PACKSET,runtime=H(1),permitSha=H(20),markerSha=H(21),stableLoadedIdentitySha=H(22),adapters={k:H(i+2) for i,k in enumerate(sorted(ADAPTERS))})])
    q=request(raw);now=int(time.time())
    master=Ed25519PrivateKey.generate();keys={k:Ed25519PrivateKey.generate() for k in ROLES}
    der=public_der(master.public_key());pin=sha(der)
    pins={k:sha(public_der(v.public_key())) for k,v in keys.items()}
    a=dict(requestSha=sha(raw),scope={k:q[k] for k in SCOPE},boot=q["boot"],keyPins=pins,issued=now-1,expires=now+120,purpose=PURPOSE)
    auth=canonical([AUTH,a]);sig=master.sign(auth);private={k:pk(v) for k,v in keys.items()}
    result=response(raw,auth,sig,der,pin,private,now)
    self.assertEqual(json.loads(result)["requestSha"],sha(raw))
    for candidate in (dict(a,boot=U(7)),dict(a,requestSha=H(100)),dict(a,expires=now-1),dict(a,keyPins=dict(pins,ownerFence=pins["composition"])),dict(a,scope=dict(a["scope"],runtime=H(200)))):
        bad=canonical([AUTH,candidate])
        with self.assertRaises(Refused):response(raw,bad,master.sign(bad),der,pin,private,now)
    with self.assertRaises(Refused):response(raw,auth,b'x'*64,der,pin,private,now)
    with self.assertRaises(Refused):response(raw,auth,sig,der,H(100),private,now)
    with self.assertRaises(Refused):response(raw,auth,sig,der,pin,dict(private,ownerFence=private["composition"]),now)
    with self.assertRaises(Refused):response(raw+b' ',auth,sig,der,pin,private,now)
    with tempfile.TemporaryDirectory() as d:
        root=Path(d);spool=root/"spool";outside=root/"keys";spool.mkdir(mode=0o700);outside.mkdir(mode=0o700)
        def save(path,content):path.write_bytes(content);path.chmod(0o600);return path
        req=save(spool/(sha(raw)+".request"),raw);au=save(outside/"auth",auth);si=save(outside/"sig",sig);mp=save(outside/"master.der",der)
        files={k:save(outside/(k+".der"),v) for k,v in private.items()}
        out=sign_files(req,au,si,mp,pin,files)
        self.assertEqual(out.read_bytes(),result);self.assertEqual(out.stat().st_mode&0o777,0o600);self.assertEqual(out.stat().st_nlink,1)
        with self.assertRaises(Refused):sign_files(req,au,si,mp,pin,files)
        self.assertEqual(out.read_bytes(),result)
        out.unlink();files["ownerFence"].chmod(0o644)
        with self.assertRaises(Refused):sign_files(req,au,si,mp,pin,files)
        self.assertFalse(out.exists());files["ownerFence"].chmod(0o600)
        link=outside/"link";link.symlink_to(files["ownerFence"])
        with self.assertRaises(OSError):sign_files(req,au,si,mp,pin,dict(files,ownerFence=link))
    target=os.getenv("ORIGINS_WOODLAND_BOOT_SIGNER_JAVA_RESPONSE")
    if target:
        Path(target).write_bytes(result)
        Path(target+".pins").write_text("\n".join(pins[k] for k in ("operatorReviewer","composition","ownerFence"))+"\n")
if __name__=="__main__":unittest.main()
