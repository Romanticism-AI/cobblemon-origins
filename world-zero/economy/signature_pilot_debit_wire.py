"""Canonical sealed ASCII payment witness produced by the OFF native pilot debit reader."""
from dataclasses import dataclass
from hashlib import sha256
import re
from uuid import UUID

SCHEMA='origins/pilot-signature-debit/1'
SCOPE='origins:signature_workshop/v1/'
_ALLOWED={
 SCOPE+'f028/trackplate_greaves/common_only/q1':('origins_signature:f028/trackplate_greaves','common_only',1),
 SCOPE+'f028/trackplate_greaves/rare_substitution/q1':('origins_signature:f028/trackplate_greaves','rare_substitution',1),
 SCOPE+'f075/pursuit_horn/common_only/q3':('origins_signature:f075/pursuit_horn','common_only',3),
 SCOPE+'f075/pursuit_horn/rare_substitution/q3':('origins_signature:f075/pursuit_horn','rare_substitution',3),
}
HEX=re.compile('[0-9a-f]{64}')
KEY=re.compile('(?:origins:drop_[a-z0-9_]+|material/[a-z0-9_]+)')
ID=re.compile('[0-9a-f]{32}')
DEC=re.compile('0|[1-9][0-9]{0,18}')


@dataclass(frozen=True)
class Wire:
    output:str
    path:str
    grade:int
    world:UUID
    owner:UUID
    session:UUID
    serial:UUID
    order:UUID
    payment:UUID
    slot:int
    before:int
    before_sha:str
    next:int
    next_sha:str
    lines:tuple
    digest:str


def need(ok):
    if not ok:raise ValueError('invalid sealed native signature debit witness')


def integer(s,lo,hi):
    need(DEC.fullmatch(s) is not None)
    val=int(s)
    need(lo<=val<=hi)
    return val


def parse(blob):
    need(type(blob) is bytes and 1<=len(blob)<=4096 and blob.endswith(b'\n') and b'\r' not in blob)
    try:
        all_lines=blob.decode('ascii').split('\n')
    except UnicodeDecodeError as cause:
        raise ValueError('invalid sealed native signature debit witness') from cause
    need(all_lines[-1]=='' and 3<=len(all_lines)<=38)
    header=all_lines[0].split('\t')
    need(len(header)==13 and header[0]==SCHEMA and header[1] in _ALLOWED)
    ids=header[2:8]
    need(all(ID.fullmatch(v) is not None and v!='0'*32 for v in ids))
    slot=integer(header[8],0,35)
    before=integer(header[9],0,2**63-2)
    nxt=integer(header[11],before+1,before+1)
    need(HEX.fullmatch(header[10]) is not None and HEX.fullmatch(header[12]) is not None and header[10]!=header[12])
    lines=[];previous=-1
    for line in all_lines[1:-1]:
        fields=line.split('\t')
        need(len(fields)==5 and KEY.fullmatch(fields[1]) is not None)
        k=integer(fields[0],previous+1,35)
        grade=integer(fields[2],0,3)
        old=integer(fields[3],1,64)
        new=integer(fields[4],0,old-1)
        need(k!=slot and (grade==0)==fields[1].startswith('origins:'))
        previous=k
        lines.append((k,fields[1],grade,old,new))
    return Wire(*_ALLOWED[header[1]],*(UUID(hex=v) for v in ids),slot,before,header[10],nxt,header[12],
                tuple(lines),sha256(blob).hexdigest())
