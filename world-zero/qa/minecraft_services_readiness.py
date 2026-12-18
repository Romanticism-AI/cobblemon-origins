"""Read owned Fabric logs and, optionally, probe ONLY official public key metadata."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit

HOST='api.minecraftservices.com'
SESSION='sessionserver.mojang.com'
URL='https://'+HOST+'/publickeys'
NAMED={'profilePropertyKeys','playerCertificateKeys'}
BOUND=65536
MARK=b'\nORIGINS_METADATA_STATUS '
KINDS=(
    ('name_resolution',r'(?:java\.net\.)?UnknownHostException:\s*api\.minecraftservices\.com\b'),
    ('tls_validation',r'(?:SSLHandshakeException|SSLPeerUnverifiedException|PKIX path building failed)'),
    ('transport_timeout',r'(?:SocketTimeoutException|HttpTimeoutException)'),
    ('transport_connection',r'(?:ConnectException|NoRouteToHostException)'),
)

def classify_log(blob):
    text=blob.decode(errors='replace')
    events=re.findall(r'Failed to request yggdrasil public key[^\n]*\n(?:[^\[][^\n]*\n){0,60}',text,re.I)
    matches=[]
    for event in events:
        if URL not in event:continue
        matches.append(next((kind for kind,pattern in KINDS if re.search(pattern,event,re.I)), 'unclassified'))
    return dict(logSha256=hashlib.sha256(blob).hexdigest(),errorEvents=matches)

def resolves(host):
    try:
        x=subprocess.run(['getent','ahosts',host],capture_output=True,timeout=6)
        return dict(resolved=x.returncode==0 and bool(x.stdout.strip()),getentStatus=x.returncode)
    except subprocess.TimeoutExpired:
        return dict(resolved=False,timedOut=True)

def metadata():
    # Use existing network policy only. Refuse ambient credential-bearing proxy
    # URLs and curl config/flags that could alter certificate validation.
    for k in ('HTTPS_PROXY','https_proxy','ALL_PROXY','all_proxy'):
        if os.environ.get(k):
            proxy=urlsplit(os.environ[k])
            if proxy.username is not None or proxy.password is not None:
                raise ValueError('metadata probe does not send proxy credentials')
    a=['curl','-q','--proto','=https','--connect-timeout','6','--max-time','12','--max-filesize',str(BOUND),
       '--silent','--show-error','--fail','--write-out',MARK.decode()+'%{http_code} %{ssl_verify_result} %{proxy_used} %{content_type}',URL]
    try:
        p=subprocess.run(a,capture_output=True,timeout=14)
    except subprocess.TimeoutExpired:
        return {'passed':False,'category':'transport_timeout'}
    raw,_,meta=p.stdout.rpartition(MARK)
    fields=meta.decode(errors='replace').strip().split(maxsplit=3)
    code,tls,proxy,mime=(fields+[None]*4)[:4]
    c=p.returncode
    result=dict(status=code,tlsVerifyResult=tls,ambientProxyUsed=proxy=='1',mimeType=mime,
                credentialsSent=False,authLoginAttempted=False)
    if c or code!='200' or tls!='0' or not mime or not mime.startswith('application/json'):
        return dict(result,passed=False,category={5:'proxy_resolution',6:'name_resolution',7:'transport_connection',28:'transport_timeout',
                    35:'tls_handshake',60:'tls_validation',22:'http_status'}.get(c,'http_or_content'),curlStatus=c)
    try:
        obj=json.loads(raw)
        shapes={n:len(obj[n]) for n in NAMED if isinstance(obj.get(n),list) and obj[n] and
                all(isinstance(q,dict) and isinstance(q.get('publicKey'),str) and
                    len(q['publicKey'])>=100 for q in obj[n])}
    except (ValueError,TypeError,AttributeError):
        shapes={}
    return dict(result,passed=set(shapes)==NAMED,keyArrayCounts=shapes,
                category='public_metadata_ok' if set(shapes)==NAMED else 'unexpected_response_shape')

def run(logs,probe=False):
    result=dict(schema='origins/minecraft-public-services-readiness/1',officialMetadataURL=URL,
                ownedLogs=[classify_log(p.read_bytes()) for p in logs],serverStarted=False,
                authenticatedLoginAttempted=False,realSessionVerified=False,trustPolicyChanged=False)
    if probe:
        result.update(systemResolver={h:resolves(h) for h in (HOST,SESSION)},proxyAwarePublicMetadata=metadata())
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--log',type=Path,action='append',required=True)
    p.add_argument('--probe-public-metadata',action='store_true',help='Only a standard TLS GET to Mojang’s public key endpoint')
    a=p.parse_args()
    print(json.dumps(run(a.log,a.probe_public_metadata),indent=2,sort_keys=True))
