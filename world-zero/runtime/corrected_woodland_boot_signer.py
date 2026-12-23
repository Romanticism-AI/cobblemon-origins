"""Explicit independently authorized Woodland boot signing CLI.

No daemon, key generation, approval inference, or runtime activation. The
operator must separately sign the exact immutable native request authorization.
All four Ed25519 identities must be distinct; private signer key files never
enter the public/native request spool.
"""
import argparse, ctypes, errno, hashlib, json, os, stat, tempfile, time
from pathlib import Path
from uuid import UUID
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import load_der_private_key, load_der_public_key, Encoding, PublicFormat
from cryptography.exceptions import InvalidSignature
from corrected_owner_fence import WOODLAND, GEOMETRY, PACKSET

REQUEST="ORIGINS-CORRECTED-WOODLAND-BOOT-REQUEST-V1"
AUTH="ORIGINS-CORRECTED-WOODLAND-MASTER-BOOT-AUTHORIZATION-V1"
PURPOSE="EXPLICIT_PRIVATE_WOODLAND_BOOT_ONLY"
BINDING="ORIGINS-CORRECTED-WOODLAND-OPERATOR-BINDING-V1"
COMPOSITION="ORIGINS-CORRECTED-WOODLAND-COMPOSITION-ACTIVATION-V2"
FENCE="ORIGINS-CORRECTED-OWNER-FENCE-ACTIVATION-V1"
SCOPE={"world","deployment","stage","geometry","packset","runtime"}
ADAPTERS={"ORIGIN","CHARACTER_PROFILE","PARTY_DUNGEON","POPULATION","COMBAT_BOND","EQUIPMENT","REWARDS","CAPTURE","PROFESSION_ECONOMY","PRESENTATION"}
ROLES={"operatorReviewer","composition","ownerFence"}
REQUEST_FIELDS=SCOPE|{"boot","permitSha","markerSha","stableLoadedIdentitySha","adapters"}
AUTH_FIELDS={"requestSha","scope","boot","keyPins","issued","expires","purpose"}

class Refused(ValueError):pass
def need(ok,why):
    if not ok:raise Refused(why)
def canonical(value):
    return json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False).encode("ascii")
def sha(raw):return hashlib.sha256(raw).hexdigest()
def valid_sha(s):return type(s) is str and len(s)==64 and all(c in "0123456789abcdef" for c in s) and s!="0"*64
def uuid(s):
    try:return type(s) is str and str(UUID(s))==s and UUID(s).int!=0
    except (TypeError,ValueError,AttributeError):return False
def unique_object(pairs):
    d={}
    for k,v in pairs:
        need(k not in d,"duplicate JSON field");d[k]=v
    return d
def parse(raw,domain,fields,limit):
    need(type(raw) is bytes and 0<len(raw)<=limit,"bounded immutable payload")
    try:x=json.loads(raw.decode("ascii"),object_pairs_hook=unique_object)
    except (UnicodeError,json.JSONDecodeError) as e:raise Refused("invalid ASCII JSON") from e
    need(type(x) is list and len(x)==2 and x[0]==domain and type(x[1]) is dict and set(x[1])==fields and canonical(x)==raw,"wrong canonical signed domain/schema")
    return x[1]
def request(raw):
    q=parse(raw,REQUEST,REQUEST_FIELDS,16384)
    need(all(uuid(q[k]) for k in ("world","deployment","boot")) and len({q["world"],q["deployment"],q["boot"]})==3 and q["stage"]==WOODLAND and q["geometry"]==GEOMETRY[WOODLAND] and q["packset"]==PACKSET,"foreign native scope")
    need(all(valid_sha(q[k]) for k in ("runtime","permitSha","markerSha","stableLoadedIdentitySha")) and type(q["adapters"]) is dict and set(q["adapters"])==ADAPTERS and all(map(valid_sha,q["adapters"].values())) and len(set(q["adapters"].values()))==len(ADAPTERS),"invalid exact adapter/readback roster")
    return q
def public_der(k):return k.public_bytes(Encoding.DER,PublicFormat.SubjectPublicKeyInfo)
def master_authorization(raw_request,raw_auth,signature,master_der,trusted_master_pin,now):
    q=request(raw_request);a=parse(raw_auth,AUTH,AUTH_FIELDS,16384)
    need(valid_sha(trusted_master_pin) and sha(master_der)==trusted_master_pin and len(signature)==64,"independently pinned master public key required")
    try:
        key=load_der_public_key(master_der)
        need(isinstance(key,Ed25519PublicKey) and public_der(key)==master_der,"exact Ed25519 master public DER")
        key.verify(signature,raw_auth)
    except (InvalidSignature,ValueError,TypeError) as e:raise Refused("invalid master operator authorization") from e
    need(a["requestSha"]==sha(raw_request) and a["scope"]=={k:q[k] for k in SCOPE} and a["boot"]==q["boot"] and a["purpose"]==PURPOSE,"authorization is not for this exact native request")
    need(type(a["keyPins"]) is dict and set(a["keyPins"])==ROLES and all(map(valid_sha,a["keyPins"].values())) and len({trusted_master_pin,*a["keyPins"].values()})==4,"three distinct independently authorized signer keys")
    i,e=a["issued"],a["expires"]
    need(type(i) is int and type(e) is int and type(now) is int and 0<=i<=now<=e<10**18 and 0<e-i<=14400,"expired or unbounded master authorization")
    return q,a

def response(raw_request,raw_auth,master_sig,master_der,master_pin,private_der,now=None):
    """Compute exact Java wire only after master signature and signer-key pins
    verify. A signing time cannot extend the master authorization."""
    now=int(time.time()) if now is None else now
    q,a=master_authorization(raw_request,raw_auth,master_sig,master_der,master_pin,now)
    need(type(private_der) is dict and set(private_der)==ROLES,"exact signer-key roster required")
    keys={};ders={}
    for name,raw in private_der.items():
        need(type(raw) is bytes and 1<=len(raw)<=4096,"bounded private key")
        try:k=load_der_private_key(raw,password=None)
        except (ValueError,TypeError) as exc:raise Refused("invalid private signer key") from exc
        need(isinstance(k,Ed25519PrivateKey),"Ed25519 signer required")
        der=public_der(k.public_key())
        need(sha(der)==a["keyPins"][name],"private key is not authorized for this lane")
        keys[name]=k;ders[name]=der
    i,e=a["issued"],a["expires"]
    scope={k:q[k] for k in SCOPE};base=dict(scope,adapters=q["adapters"],permitSha=q["permitSha"],stableLoadedIdentitySha=q["stableLoadedIdentitySha"],boot=q["boot"],issued=i,expires=e)
    ob=canonical([BINDING,dict(base,markerSha=q["markerSha"],compositionPublicKeySha=a["keyPins"]["composition"],independentReviewerPublicKeySha=a["keyPins"]["operatorReviewer"])])
    ac=canonical([COMPOSITION,dict(base,codeMarkerSha=q["markerSha"])])
    of=canonical([FENCE,dict(scope=scope,permitSha=q["permitSha"],markerSha=q["markerSha"],issued=i,expires=e,purpose="EXPLICIT_CORRECTED_OWNER_FENCE_ACTIVATION")])
    def wire(role,raw):return dict(raw=raw.hex(),signature=keys[role].sign(raw).hex(),publicDer=ders[role].hex(),issued=i,expires=e)
    return canonical(dict(requestSha=sha(raw_request),operatorBinding=wire("operatorReviewer",ob),compositionActivation=wire("composition",ac),ownerFenceActivation=wire("ownerFence",of)))

class PrivateDirectory:
    """Identity-bound 0700 directory; all files exact 0600, one link."""
    def __init__(self,path):
        self.path=Path(path)
        need(self.path.is_absolute() and self.path.resolve()==self.path,"canonical absolute private directory")
        self.fd=os.open(self.path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:
            self.identity=os.fstat(self.fd)
            need(self.identity.st_uid==os.getuid() and stat.S_IMODE(self.identity.st_mode)==0o700,"operator-owned private 0700 directory")
            self.current()
        except BaseException:os.close(self.fd);raise
    def current(self):
        st=self.path.lstat()
        need(stat.S_ISDIR(st.st_mode) and (st.st_dev,st.st_ino,st.st_uid,stat.S_IMODE(st.st_mode))==(self.identity.st_dev,self.identity.st_ino,self.identity.st_uid,0o700),"private directory identity changed")
    def close(self):os.close(self.fd)
    def __enter__(self):return self
    def __exit__(self,*_):self.close()
    def read(self,name,limit):
        need(Path(name).name==name and name not in ("",".",".."),"single private file name")
        self.current();fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=self.fd)
        def ident(s):return (s.st_dev,s.st_ino,s.st_uid,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink,stat.S_IMODE(s.st_mode))
        try:
            st=os.fstat(fd)
            need(stat.S_ISREG(st.st_mode) and st.st_uid==self.identity.st_uid and st.st_nlink==1 and stat.S_IMODE(st.st_mode)==0o600 and 0<st.st_size<=limit,"bounded single-link private 0600 regular file")
            with os.fdopen(os.dup(fd),"rb") as f:raw=f.read(limit+1)
            need(len(raw)==st.st_size and ident(st)==ident(os.fstat(fd))==ident(os.stat(name,dir_fd=self.fd,follow_symlinks=False)),"private file changed while reading")
            self.current();return raw
        finally:os.close(fd)
    def write_new(self,name,raw):
        self.current()
        # Linux renameat2(NO_REPLACE) avoids both clobbering and transient
        # two-link publication which the native reader correctly refuses.
        lib=ctypes.CDLL(None,use_errno=True);rename=getattr(lib,"renameat2",None)
        need(rename is not None,"atomic no-clobber rename unavailable")
        rename.argtypes=(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint);rename.restype=ctypes.c_int
        fd,tmp=tempfile.mkstemp(prefix=".boot-sign-",dir=self.path);tmp=Path(tmp).name
        try:
            with os.fdopen(fd,"wb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
            self.current()
            if rename(self.fd,os.fsencode(tmp),self.fd,os.fsencode(name),1)!=0:
                err=ctypes.get_errno()
                if err==errno.EEXIST:raise Refused("existing response is immutable; no clobber")
                raise OSError(err,os.strerror(err))
            os.fsync(self.fd)
            need(self.read(name,65536)==raw,"published response changed")
        finally:
            try:os.unlink(tmp,dir_fd=self.fd)
            except FileNotFoundError:pass

def sign_files(request_file,authorization_file,master_signature,master_public,master_pin,key_paths):
    paths={n:Path(p) for n,p in key_paths.items()}
    req=Path(request_file);others=[Path(authorization_file),Path(master_signature),Path(master_public),*paths.values()]
    need(all(p.is_absolute() and p.parent.resolve()==p.parent and p.parent!=req.parent and not p.parent.is_relative_to(req.parent) for p in others),"authorization and private keys must be outside native spool")
    need(len(set(others+[req]))==len(others)+1,"distinct input files required")
    def read(p,limit):
        with PrivateDirectory(p.parent) as d:return d.read(p.name,limit)
    with PrivateDirectory(req.parent) as spool:
        raw=spool.read(req.name,16384);need(req.name==sha(raw)+".request","request filename must be exact native digest")
        auth=read(others[0],16384);sig=read(others[1],64);master=read(others[2],256)
        private={r:read(paths[r],4096) for r in ROLES}
        result=response(raw,auth,sig,master,master_pin,private)
        need(spool.read(req.name,16384)==raw,"native request changed before publication")
        name=sha(raw)+".response";spool.write_new(name,result);return req.parent/name

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for flag in ("request","authorization","master-signature","master-public","trusted-master-pin","operator-reviewer-key","composition-key","owner-fence-key"):p.add_argument("--"+flag,required=True)
    a=p.parse_args()
    try:
        out=sign_files(a.request,a.authorization,a.master_signature,a.master_public,a.trusted_master_pin,dict(operatorReviewer=a.operator_reviewer_key,composition=a.composition_key,ownerFence=a.owner_fence_key))
        print(out)
    except (Refused,OSError,ValueError,TypeError) as e:p.exit(1,"Refused: "+str(e)+"\n")
if __name__=="__main__":main()
