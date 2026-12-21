"""Bounded canonical private native-plan wire; local IPC transport is not mounted."""
from iceglass_commercial_miner import need,Refused,SHELF_GEOMETRY
from iceglass_native_commit import SavedCommit,decode
from iceglass_slot_plan import Plan,Cell,InventorySlots,Tool,build,hv

MAX_BYTES=32768
PLAN='origins/iceglass-native-plan/1'
PROOF='origins/iceglass-native-save-proof/1'
CURRENT_PLAN='origins/iceglass-native-plan/2/current-shelf'
CURRENT_PROOF='origins/iceglass-native-save-proof/2/current-shelf'

def cell_line(prefix,i,c):
    if c is None:return '\t'.join((prefix,str(i),'-'))
    head=(prefix,str(i),c.unit_digest,str(c.count),'-' if c.material is None else str(c.material))
    tail=('-',) if c.commercial_tool is None else (c.commercial_tool.owner,c.commercial_tool.serial,str(c.commercial_tool.uses),c.commercial_tool.hand)
    return '\t'.join(head+tail)

def canonical(lines):
    raw=('\n'.join(lines)+'\n').encode('ascii')
    need(len(raw)<=MAX_BYTES,'native IPC wire too large')
    return raw

def encode_plan(p,geometry=None):
    need(type(p) is Plan and p==build(p.order,p.before),'exact sealed slot plan required')
    need(geometry is None or geometry==SHELF_GEOMETRY,'unreviewed commercial wire geometry')
    o=p.order;b=p.before
    fields=((CURRENT_PLAN if geometry else PLAN),o.nonce,o.owner,o.session,o.world,str(o.tick),str(b.revision),str(b.selected),p.before_sha256,p.after_sha256)
    if geometry:fields+= (geometry,)
    return canonical(['\t'.join(fields),
        *[cell_line('B',i,c) for i,c in enumerate(b.cells)],*[cell_line('A',i,c) for i,c in enumerate(p.after.cells)]])

def export_started(journal,owner):
    with journal.tx():
        o=journal.pending(owner);need(o is not None,'no pending order')
        row=journal.db.execute('SELECT payload,started FROM native_plans WHERE nonce=?',(o.nonce,)).fetchone()
        need(row is not None and row[1]==1,'native IPC plan lacks durable STARTED')
        return encode_plan(decode(row[0],o),journal.geometry if journal.geometry==SHELF_GEOMETRY else None)

def decode_proof(raw,p,geometry=None):
    """Only the authenticated private native host may supply raw proof bytes."""
    need(type(raw) is bytes and 0<len(raw)<=MAX_BYTES,'invalid bounded proof wire')
    try:lines=raw.decode('ascii').split('\n')
    except UnicodeDecodeError as e:raise Refused('non-ASCII proof wire') from e
    need(len(lines)==43 and lines[-1]=='','wrong native proof line count')
    o=p.order;after=p.after
    header=lines[0].split('\t')
    need(geometry is None or geometry==SHELF_GEOMETRY,'unreviewed proof geometry')
    expected=[CURRENT_PROOF if geometry else PROOF,o.nonce,o.owner,o.session,o.world,str(after.revision),str(after.selected),p.before_sha256,p.after_sha256,'same-file-forced']
    need(header[:10]==expected and (len(header)==12 and header[11]==geometry if geometry else len(header)==11) and hv(header[10]),'native proof scope mismatch')
    need(lines[1:-1]==[cell_line('A',i,c) for i,c in enumerate(after.cells)],'complete native proof slot image mismatch')
    return SavedCommit(o,p.before_sha256,p.after_sha256,after,header[10],True,True,geometry)

def wire_fixture():
    """Deterministic detached fixture for the strict native cross-language parser."""
    from iceglass_commercial_miner import Order
    owner='00000001-0000-0002-0000-000300000004'
    serial='00000005-0000-0006-0000-000700000008'
    session='00000009-0000-000a-0000-000b0000000c'
    world='0000000d-0000-000e-0000-000f00000010'
    nonce='00000011-0000-0012-0000-001300000014'
    o=Order(nonce,owner,session,world,100,5,'issue',serial,0,(0,)*6,(0,)*6,0,18,0,None)
    return build(o,InventorySlots(owner,session,world,0,0,(None,)*41))
