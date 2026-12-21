"""Bounded canonical private Workshop coordinator wire. No transport mounted."""
from workshop_native_cas import *
from workshop_native_journal import SavedCommit
MAX_BYTES=32768
PLAN='origins/workshop-native-plan/1'
PROOF='origins/workshop-native-proof/1'
def line(*s):return '\t'.join(map(str,s))
def canonical(rows):
    raw=('\n'.join(rows)+'\n').encode('ascii');need(0<len(raw)<=MAX_BYTES,'native wire bound');return raw
def cell_line(prefix,i,c):
    return line(prefix,i,'-') if c is None else line(prefix,i,c.native_unit_sha,c.count,c.key or '-',c.grade or '-',c.selector_sha or '-')
def progress_line(prefix,p):return line(prefix,','.join(map(str,p.rank)),','.join(map(str,p.practice)),','.join(map(str,p.xp)),','.join(map(str,p.first_paid)) or '-')
def encode_plan(p):
    # Called only inside the single host.commit_once invocation already fenced
    # by the durable ledger. This serializer does not confer mutation authority.
    r=p.request;b=p.before
    need(type(p) is Plan and p.before_sha==snapsha(b) and p.after_sha==snapsha(p.after),'exact sealed snapshots required')
    return canonical([line(PLAN,r.nonce,r.owner,r.world,r.session,r.tick,b.revision,b.last_nonce or '-',b.selected,r.recipe,r.grade,p.before_sha,p.after_sha,p.output_slot,p.stage),
        progress_line('PB',b.progress),progress_line('PA',p.after.progress),*[cell_line('B',i,c) for i,c in enumerate(b.cells)],*[cell_line('A',i,c) for i,c in enumerate(p.after.cells)],
        *[line('D',*d) for d in p.debits]])
def decode_proof(raw,p):
    need(type(raw) is bytes and 0<len(raw)<=MAX_BYTES,'bounded native proof')
    try:rows=raw.decode('ascii').split('\n')
    except UnicodeDecodeError as e:raise Refused('non-ASCII native proof') from e
    r=p.request;a=p.after;head=rows[0].split('\t')
    expected=[PROOF,r.nonce,r.owner,r.world,r.session,str(a.revision),str(a.selected),p.before_sha,p.after_sha,p.stage,'same-file-forced']
    need(len(head)==len(expected)+1 and head[:-1]==expected and hv(head[-1]) and rows[1:]==[progress_line('PA',a.progress),*[cell_line('A',i,c) for i,c in enumerate(a.cells)],''],'native proof scope, exact progress or inventory mismatch')
    return SavedCommit(r,p.before_sha,p.after_sha,a,head[-1],True,True,True)
