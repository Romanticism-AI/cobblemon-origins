"""Separate no-client still-water runner. Dry by default; never mounts a gameplay pack."""
import argparse,json,os,queue,re,subprocess,tempfile,threading,time
from pathlib import Path
from zipfile import ZipFile
from fulgar_backwater_integrity import plan,PINS,signed,sha,REGION
from fulgar_backwater_wet import NBT,decode_words
from galespine_lee_spall import records,payload

JAR='e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'
LEVEL='e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0'
PROP='''server-ip=127.0.0.1
server-port=25588
online-mode=true
white-list=true
enforce-whitelist=true
enforce-secure-profile=true
level-name=stillwater
gamemode=adventure
difficulty=peaceful
spawn-animals=false
spawn-npcs=false
spawn-monsters=false
enable-command-block=false
enable-query=false
enable-rcon=false
max-players=1
view-distance=3
simulation-distance=3
initial-enabled-packs=vanilla
'''

def require(test,msg):
    if not test:raise ValueError(msg)

def staged(args,root,manifest):
    require(sha(args.jar.read_bytes())==JAR,'unexpected stock server jar')
    ld=args.level.read_bytes();require(sha(ld)==LEVEL,'unexpected stock save metadata')
    wet=signed(args.wet,PINS[2])
    world=root/'stillwater'
    (world/'region').mkdir(parents=True)
    (world/'level.dat').write_bytes(ld)
    with ZipFile(args.base) as z:
        entries=sorted(n for n in z.namelist() if re.fullmatch(r'region/r\.-?\d+\.-?\d+\.mca',n))
        require(len(entries)==42 and REGION in entries,'unexpected exact region roster')
        for n in entries:
            expected=wet if n==REGION else z.read(n)
            (world/n).write_bytes(expected)
            require(sha((world/n).read_bytes())==sha(expected),'staging modified selected region')
    (root/'server.properties').write_text(PROP)
    (root/'whitelist.json').write_text('[]\n')
    rows=manifest['sourceStates']+manifest['containedEdges']+manifest['dryWitnesses']
    chunks=sorted({(x//16,z//16) for x,_,z,_ in rows})
    require(12<=len(chunks)<=16 and all(96<=x<=127 and 32<=z<=63 for x,z in chunks),'excess or wrong ticket footprint')
    return world,rows,chunks,len(entries)

def native_records(raw):
    require(len(raw)>=8192 and len(raw)%4096==0,'invalid saved Anvil length')
    result={};used={0,1}
    for k in range(1024):
        offset=int.from_bytes(raw[4*k:4*k+3],'big');n=raw[4*k+3]
        if not offset and not n:continue
        space=set(range(offset,offset+n))
        require(offset>=2 and n>0 and not space&used and (offset+n)*4096<=len(raw),'invalid saved Anvil sector allocation')
        used|=space
        start=4096*offset;size=int.from_bytes(raw[start:start+4],'big')
        require(2<=size<=n*4096-4 and raw[start+4]==2,'unsupported saved Anvil codec')
        result[k]=raw[start:start+n*4096]
    return result

def state_key(row):
    return (row['Name'],tuple(sorted(row.get('Properties',{}).items())))

def native_identity(identities, java, jar, scratch):
    """Exact registry codec expansion of both palettes; unknown/invalid explicit values fail."""
    require(sha(jar.read_bytes())==JAR,'unexpected stock server jar for offline codec')
    identities=sorted(set(identities))
    with tempfile.TemporaryDirectory(prefix='backwater-codec.',dir=scratch) as tmp:
        d=Path(tmp)
        with ZipFile(jar) as z:
            cp=[z.extract(n,d) for n in z.namelist()
                if re.fullmatch(r'META-INF/(?:versions|libraries)/[A-Za-z0-9._+/\-]+[.]jar',n)
                and '..' not in Path(n).parts]
        src=d/'palettes.ndjson';out=d/'canonical.ndjson'
        src.write_text(''.join(json.dumps(dict(Name=name,**({'Properties':dict(attrs)} if attrs else {})))+'\n'
                               for name,attrs in identities))
        subprocess.run([str(java.resolve()),'-Xmx768M','-cp',os.pathsep.join(cp),
                        str(Path(__file__).with_name('StillwaterStateCodec.java')),str(src),str(out)],
                        cwd=d,check=True,timeout=90)
        canonical=[state_key(json.loads(r)) for r in out.read_text().splitlines()]
        require(len(identities)==len(canonical),'incomplete official codec result')
    return dict(zip(identities,canonical))

def chunk_data(stream):
    return NBT(payload(stream)).root()

def chunk_state(n, mapping):
    result={}
    for sec in n['sections']:
        if 'block_states' not in sec:continue
        q=sec['block_states'];p=q['palette']
        values=[mapping[state_key(r)] for r in p]
        codes=decode_words(q['data'],max(4,(len(p)-1).bit_length()),4096) if len(p)>1 else (0,)*4096
        result[sec['Y']]=tuple(values[c] for c in codes)
    return result

def footprint(n,key):
    # Keep coordinate + type when known; do not copy inventory or private payloads into receipts.
    return [[r.get('x'),r.get('y'),r.get('z'),r.get('id',r.get('i'))] for r in n.get(key,[])]

def compare_saved(before,after,codec,receipt):
    old,new=records(before),native_records(after)
    require(old.keys()<=new.keys(),'a reviewed Anvil chunk was lost')
    palette=set()
    for chunks in (old,new):
        for pkt in chunks.values():
            for sec in chunk_data(pkt)['sections']:
                for item in sec.get('block_states',{}).get('palette',[]):
                    palette.add(state_key(item))
    mapping=codec(palette)
    air=(('minecraft:air',()),)*4096
    for k,packet in old.items():
        orig=chunk_data(packet);saved=chunk_data(new[k])
        a,b=(chunk_state(n,mapping) for n in (orig,saved))
        def discrepancy(**extra):
            receipt['firstDiscrepancy']=dict(phase='post-save-official-codec',chunk=[orig['xPos'],orig['zPos']],
                expectedFluidTicks=footprint(orig,'fluid_ticks'),actualFluidTicks=footprint(saved,'fluid_ticks'),
                expectedBlockEntities=footprint(orig,'block_entities'),actualBlockEntities=footprint(saved,'block_entities'),
                expectedBlockTicks=footprint(orig,'block_ticks'),actualBlockTicks=footprint(saved,'block_ticks'),**extra)
        for sec in sorted(a.keys()|b.keys()):
            xs,ys=a.get(sec,air),b.get(sec,air)
            if xs==ys:continue
            i=next(i for i,(x,y) in enumerate(zip(xs,ys)) if x!=y)
            xyz=[orig['xPos']*16+i%16,sec*16+(i>>8),orig['zPos']*16+((i>>4)%16)]
            discrepancy(kind='canonical-block-state-changed',xyz=xyz,expected=xs[i],actual=ys[i])
            raise ValueError(f'STILL_WATER_STATE_CHANGED: {xyz}')
        for label in ('fluid_ticks','block_ticks','block_entities'):
            if orig.get(label,[])!=saved.get(label,[]):
                discrepancy(kind=label,expectedCount=len(orig.get(label,[])),actualCount=len(saved.get(label,[])))
                raise ValueError(f'STILL_WATER_AUXILIARY_CHANGED: {label} chunk {k}')
    for k in new.keys()-old.keys():
        n=chunk_data(new[k]);blocks=chunk_state(n,mapping)
        first=next(((y,i) for y,v in sorted(blocks.items()) for i,(name,_) in enumerate(v) if name=='minecraft:water'),None)
        if first or n.get('fluid_ticks') or n.get('block_entities'):
            i=first[1] if first else None
            xyz=[n['xPos']*16+i%16,first[0]*16+(i>>8),n['zPos']*16+((i>>4)%16)] if first else None
            receipt['firstDiscrepancy']=dict(phase='post-save-official-codec',kind='unreviewed-new-chunk-water-or-container',
                chunk=[n['xPos'],n['zPos']],xyz=xyz,actualFluidTicks=footprint(n,'fluid_ticks'),
                actualBlockEntities=footprint(n,'block_entities'))
            raise ValueError(f'STILL_WATER_ESCAPED_REVIEWED_CELLS: new chunk {k}')
    receipt['canonicalPaletteStates']=len(mapping)
    return len(old)

class Console:
    def __init__(self,proc,log):
        self.p=proc;self.q=queue.Queue();self.lines=[];self.n=0
        def pump():
            for l in proc.stdout:
                log.write(l);log.flush();self.lines.append(l);self.q.put(l.strip())
        self.thread=threading.Thread(target=pump,daemon=True);self.thread.start()
    def cmd(self,s):
        require(self.p.poll() is None,'stock server exited prematurely')
        self.p.stdin.write(s+'\n');self.p.stdin.flush()
    def wait(self,test,t=15):
        end=time.monotonic()+t
        while time.monotonic()<end:
            try:l=self.q.get(timeout=min(0.3,max(0.001,end-time.monotonic())))
            except queue.Empty:
                if self.p.poll() is not None:break
            else:
                if test(l):return l
        raise TimeoutError('native console witness timeout')
    def witness(self,predicate,t=10):
        self.n+=1;tag=f'QA_STILLWATER_{self.n:05d}'
        self.cmd(f'{predicate} run say {tag}')
        return self.wait(lambda s:s.endswith('[Server] '+tag),t)
    def clock(self):
        self.cmd('time query gametime')
        return int(re.search(r'The time is (\d+)$',self.wait(lambda l:re.search(r'The time is \d+$',l)))[1])

DIMS=('overworld','the_nether','the_end')

def vanilla_only(line):
    # Mojang's single-entry print still uses the plural verb and template.
    return line.endswith('There are 1 data pack(s) enabled: [vanilla (built-in)]')

def no_tickets(c):
    for d in DIMS:
        c.cmd(f'execute in minecraft:{d} run forceload query')
        c.wait(lambda s:s.endswith(f'No force loaded chunks were found in minecraft:{d}'),8)

def loaded(c,x,z,phase,receipt,attempts=20):
    predicate=f'execute in minecraft:overworld if loaded {x*16} 64 {z*16}'
    for attempt in range(1,attempts+1):
        try:
            c.witness(predicate,1)
            receipt.setdefault('loadedChunkWitnesses',[]).append(dict(phase=phase,chunk=[x,z],polls=attempt))
            return
        except TimeoutError:
            if c.p.poll() is not None:break
    receipt.setdefault('firstDiscrepancy',dict(phase=phase,chunk=[x,z],kind='exact-loaded-witness-missing'))
    raise TimeoutError(f'STILL_WATER_CHUNK_NOT_WITNESSED: {phase} chunk {x},{z}')

def launch(args,root,world,rows,chunks,receipt):
    (root/'eula.txt').write_text('eula=true\n')
    with args.log.open('x') as log:
        p=subprocess.Popen([str(args.java.resolve()),'-Xms1G','-Xmx3G','-jar',str(args.jar.resolve()),'nogui'],
              cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
        c=Console(p,log);tickets=[]
        try:
            c.wait(lambda s:'Done (' in s,120)
            c.cmd('gamerule doMobSpawning false')
            c.wait(lambda s:'doMobSpawning' in s and s.endswith('false'))
            c.cmd('datapack list enabled')
            c.wait(vanilla_only)
            receipt['soleBuiltinVanillaPackWitnessed']=True
            no_tickets(c)
            for x,z in chunks:
                tickets.append((x,z))
                c.cmd(f'execute in minecraft:overworld run forceload add {x*16} {z*16}')
                try:c.wait(lambda line:line.endswith(f'Marked chunk [{x}, {z}] in minecraft:overworld to be force loaded'),5)
                except TimeoutError:
                    receipt.setdefault('firstDiscrepancy',dict(phase='ticket-acquisition',chunk=[x,z],kind='exact-ticket-ack-missing'))
                    raise
                loaded(c,x,z,'loaded-before',receipt)
            receipt['ticketCount']=len(tickets)
            def phase(label):
                for d in DIMS:c.witness(f'execute in minecraft:{d} unless entity @a unless entity @e')
                for i in range(0,len(rows),16):
                    predicates=' '.join(f'if block {x} {y} {z} {state}' for x,y,z,state in rows[i:i+16])
                    try:c.witness(f'execute in minecraft:overworld {predicates}',6)
                    except TimeoutError as e:
                        x,y,z,_=rows[i]
                        receipt.setdefault('firstDiscrepancy',dict(phase=label,batch=i//16,
                            firstBatchCell=[x,y,z],kind='missing-exact-block-batch-witness'))
                        raise ValueError(f'STILL_WATER_NATIVE_PREDICATE_FAILED: {label} batch {i//16}') from e
                    receipt['nativeBlockBatchesRead']=receipt.get('nativeBlockBatchesRead',0)+1
                    if i<1236:receipt['nativeWaterBatchRead']=True
                receipt.setdefault('witnessedPhases',[]).append(label)
            phase('loaded-before')
            start=c.clock();end=time.monotonic()+20
            while c.clock()-start<100:
                if time.monotonic()>=end:raise TimeoutError('ordinary 100 stock ticks did not arrive')
                time.sleep(.25)
            phase('ordinary-ticks-100')
            c.cmd('reload')
            c.wait(lambda s:s.endswith('Reloading!'),20)
            c.wait(lambda s:re.search(r'Loaded \d+ advancements$',s),40)
            for x,z in tickets:loaded(c,x,z,'reload-and-loaded-after',receipt)
            phase('reload-and-loaded-after')
        finally:
            cleanup_error=None
            if p.poll() is None:
                try:
                    for x,z in tickets:c.cmd(f'execute in minecraft:overworld run forceload remove {x*16} {z*16}')
                    no_tickets(c)
                    receipt['noLeakedTickets']=True
                except Exception as exc:
                    cleanup_error=exc
                try:c.cmd('stop')
                except Exception as exc:
                    if cleanup_error is None:cleanup_error=exc
            try:p.wait(timeout=60)
            except subprocess.TimeoutExpired:
                p.kill();p.wait();raise
            finally:c.thread.join(timeout=5)
            receipt['exitCode']=p.returncode
            receipt['allDimensionsSaved']=all(any('Saving chunks for level' in s and s.rstrip().endswith('/minecraft:'+d) for s in c.lines) for d in DIMS)
            if cleanup_error is not None:raise cleanup_error
            require(p.returncode==0 and receipt['allDimensionsSaved'],'game did not save all dimensions cleanly')
    receipt['savedReviewedChunksVerified']=compare_saved(signed(args.wet,PINS[2]),(world/REGION).read_bytes(),
        lambda states:native_identity(states,args.java,args.jar,args.scratch),receipt)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('base','control','wet','level','jar','java','scratch','receipt'):p.add_argument(k,type=Path)
    p.add_argument('--log',type=Path)
    p.add_argument('--accept-eula-for-this-fixture',action='store_true')
    a=p.parse_args()
    if a.accept_eula_for_this_fixture and (not a.log or a.log.exists() or a.receipt.exists()):
        p.error('one explicitly authorized fresh receipt and log only')
    for k in ('log','receipt'):
        if getattr(a,k): setattr(a,k,getattr(a,k).resolve())
    m=plan(a.base,a.control,a.wet);receipt={'nativeStarted':False,'passes':False}
    with tempfile.TemporaryDirectory(prefix='backwater-stillwater.',dir=a.scratch) as root:
        root=Path(root);w,r,c,n=staged(a,root,m)
        receipt.update(signedRegionCount=n,plannedTickets=len(c),plannedPredicates=len(r),
                       exactSingleMemberReplacement=True,dryControlMounted=False,gameplayDatapacks=0)
        try:
            if a.accept_eula_for_this_fixture:
                receipt['nativeStarted']=True
                launch(a,root,w,r,c,receipt)
                receipt['passes']=True
            else:
                compare_saved(signed(a.wet,PINS[2]),(w/REGION).read_bytes(),
                              lambda states:native_identity(states,a.java,a.jar,a.scratch),receipt)
        except BaseException as e:
            receipt['error']=str(e)
            receipt.setdefault('firstDiscrepancy',dict(phase='runner-or-save',kind=type(e).__name__))
            receipt['failedBeforeAnyNativeWaterBatch']=not receipt.get('nativeWaterBatchRead',False)
            raise
        finally:
            with a.receipt.open('x') as f:json.dump(receipt,f,sort_keys=True,indent=2);f.write('\n')

if __name__=='__main__':main()
