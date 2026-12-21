package origins.fishing;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.nio.file.attribute.PosixFileAttributes;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HashSet;
import java.util.Objects;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import java.util.concurrent.locks.LockSupport;

/** Unregistered single-site journal. Construct, provision and close only off the game thread. */
final class PrivateMeltwaterLeaseService implements AutoCloseable {
    private static final long MAGIC=0x4f57464c54303031L;
    private static final long MAGIC_WORLD_CLOCK=0x4f57464c54303032L;
    private static final int HEADER=24, BODY=72, HASH=32, RECORD=BODY+HASH, LIMIT=4096;
    private static final String SITE=F005ManagedHandoff.SITE;
    private static final long RENEW=F005ManagedHandoff.COOLDOWN;
    private static final LinkOption NOFOLLOW=LinkOption.NOFOLLOW_LINKS;
    private static final String DIRECTORY_MODE="rwx------", FILE_MODE="rw-------";

    /** Trusted immutable native-thread facts only; no packet, client data or claimant-chosen UUID. */
    record Frame(UUID deployment,Object world,Object owner,Object hook,UUID admission,UUID actor,UUID bobber,
                 Object readyWindow,long tick,int ticksLeft,long worldTick) {
        Frame(UUID deployment,Object world,Object owner,Object hook,UUID admission,UUID actor,UUID bobber,
              Object readyWindow,long tick,int ticksLeft) {
            this(deployment,world,owner,hook,admission,actor,bobber,readyWindow,tick,ticksLeft,-1);
        }
        boolean shape() {
            return valid(deployment)&&world!=null&&owner!=null&&hook!=null&&valid(admission)&&valid(actor)&&valid(bobber)
                &&readyWindow!=null
                && tick>=0&&tick<=Long.MAX_VALUE-RENEW-40&&ticksLeft>=1&&ticksLeft<=40;
        }
        boolean sameNative(Frame now) {
            return now!=null&&world==now.world&&owner==now.owner&&hook==now.hook
                &&deployment.equals(now.deployment)&&admission.equals(now.admission)
                &&actor.equals(now.actor)&&bobber.equals(now.bobber);
        }
        long lastTick() { return tick+ticksLeft-1; }
        boolean hasWorldTick() { return worldTick>=0&&worldTick<=Long.MAX_VALUE-RENEW-40; }
        boolean still(Frame now) {
            return sameNative(now)&&readyWindow==now.readyWindow&&now.shape()&&now.tick()>=tick&&now.tick()<=lastTick()
                &&(worldTick<0?now.worldTick()<0:now.worldTick()-worldTick==now.tick()-tick);
        }
    }
    private enum Phase { READY, BURNED, TAKEN, SPAWN_CLAIMED }
    private record Grant(Frame requested,Phase phase,Frame claimed,F005ManagedHandoff.Reservation lease) {}
    private final UUID deployment;
    private final Object world;
    private final Journal journal;
    interface PacedWorker extends AutoCloseable {boolean canReserveBeforeNativeGrant(long now);boolean reserveBeforeNativeGrant(UUID opportunity,long now)throws IOException;boolean hasPending();boolean drainOne()throws IOException;boolean expireUnclaimed(UUID opportunity,long now)throws IOException;@Override void close()throws IOException;}
    interface PacedFactory {PacedWorker openOnWorker(Runnable wake)throws IOException;}
    private final PacedFactory paced;
    private final AtomicReference<PacedWorker> pacedAuthority=new AtomicReference<>();
    private final Thread worker;
    private final AtomicReference<Frame> live=new AtomicReference<>(), pending=new AtomicReference<>();
    private final AtomicReference<Grant> grant=new AtomicReference<>();
    private volatile boolean closed, unavailable;
    private volatile long publishedWorldTick=-1;
    private long publishedTick=-1; // publisher is the one trusted server thread
    private PrivateMeltwaterLeaseService(UUID deployment,Object world,Journal journal) {this(deployment,world,journal,null);}
    private PrivateMeltwaterLeaseService(UUID deployment,Object world,Journal journal,PacedFactory paced) {
        this.deployment=deployment; this.world=Objects.requireNonNull(world); this.journal=journal;this.paced=paced;
        worker=new Thread(this::drain,"origins-private-meltwater-fsync");
        worker.setDaemon(true); worker.start();
    }

    /** Exact external immutable deployment ID and a previously nonexistent, operator-owned path. */
    static void provision(Path absent,UUID deployment,boolean localPosixAndRollbackAttested) throws IOException {
        provisionVersion(absent,deployment,localPosixAndRollbackAttested,MAGIC);
    }
    static void provisionWorldClockCandidate(Path absent,UUID deployment,boolean attested) throws IOException {
        provisionVersion(absent,deployment,attested,MAGIC_WORLD_CLOCK);
    }
    private static void provisionVersion(Path absent,UUID deployment,boolean localPosixAndRollbackAttested,long magic)
            throws IOException {
        check(localPosixAndRollbackAttested&&valid(deployment),"private durable local deployment required");
        Path p=trustedLocation(absent);
        try(var journal=FileChannel.open(p,Set.of(StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE,NOFOLLOW),
            PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString(FILE_MODE)));
            var dir=FileChannel.open(p.getParent(),StandardOpenOption.READ,NOFOLLOW)) {
            write(journal,ByteBuffer.wrap(header(deployment,magic)));
            journal.force(true); dir.force(true);
        }
    }
    static PrivateMeltwaterLeaseService open(Path exact,UUID deployment,Object realmWorld,boolean localPosixAndRollbackAttested)
            throws IOException {
        return openVersion(exact,deployment,realmWorld,localPosixAndRollbackAttested,MAGIC);
    }
    static PrivateMeltwaterLeaseService openWorldClockCandidate(Path exact,UUID deployment,Object realmWorld,
            boolean attested) throws IOException {
        return openVersion(exact,deployment,realmWorld,attested,MAGIC_WORLD_CLOCK);
    }
    private static PrivateMeltwaterLeaseService openVersion(Path exact,UUID deployment,Object realmWorld,
            boolean localPosixAndRollbackAttested,long magic) throws IOException {
        check(localPosixAndRollbackAttested&&valid(deployment)&&realmWorld!=null,"private durable local deployment required");
        return new PrivateMeltwaterLeaseService(deployment,realmWorld,new Journal(trustedLocation(exact),deployment,magic));
    }

    /** Separate OFF optional same-worker composition of saved-world lease and outstanding entity fence.
     * Both journals are already independently provisioned, and native host remains unregistered. */
    static PrivateMeltwaterLeaseService openPacedWorldClockCandidate(Path exact,UUID deployment,Object world,PacedFactory factory,boolean attested)throws IOException {
        check(attested&&valid(deployment)&&world!=null&&factory!=null,"distinct private world and fence custody required");
        return new PrivateMeltwaterLeaseService(deployment,world,new Journal(trustedLocation(exact),deployment,MAGIC_WORLD_CLOCK),factory);
    }
    PacedWorker pacedAuthority(){return pacedAuthority.get();}

    /** Offline candidate export only. Caller must keep the independently quiesced source retired;
     * the retained source is not marked, removed, or selected by this helper. A failure after
     * link publication makes the candidate uncertain: never promote it. */
    static void exportLegacyWorldClockCandidate(Path exactV1,Path absentSibling,UUID deployment,
            long savedWorldTick,boolean retiredSourceAndRollbackAttested) throws IOException {
        check(retiredSourceAndRollbackAttested&&valid(deployment)&&savedWorldTick>=0
            &&savedWorldTick<=Long.MAX_VALUE-2*(RENEW+40),"offline world lineage and a safe saved tick required");
        var source=trustedLocation(exactV1);
        var candidate=trustedLocation(absentSibling);
        check(!source.equals(candidate)&&source.getParent().equals(candidate.getParent()),"distinct sibling required");
        try(var old=new Journal(source,deployment,MAGIC,true)) {
            check(old.count>0,"empty source has no legacy spent rows to import");
            var temp=Files.createTempFile(source.getParent(),".clock-candidate-",".tmp",
                PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString(FILE_MODE)));
            try {
                try(var staged=FileChannel.open(temp,StandardOpenOption.WRITE,NOFOLLOW)) {
                    byte[] header=header(deployment,MAGIC_WORLD_CLOCK), previous=hash(header,null);
                    write(staged,ByteBuffer.wrap(header));
                    long fence=savedWorldTick+RENEW+39;
                    for(var row:old.importRows) {
                        row.putLong(8,-1L);
                        row.putLong(16,fence);
                        var body=row.array();
                        previous=hash(body,previous);
                        write(staged,ByteBuffer.wrap(body));
                        write(staged,ByteBuffer.wrap(previous));
                    }
                    staged.force(true);
                }
                try(var verify=new Journal(temp,deployment,MAGIC_WORLD_CLOCK)) {
                    check(verify.count==old.count&&verify.spent.equals(old.spent),"imported spent rows differ");
                    old.stable(); verify.stable();
                    // Atomic no-overwrite, unlike an atomic rename on POSIX.
                    Files.createLink(candidate,temp);
                }
                try(var dir=FileChannel.open(source.getParent(),StandardOpenOption.READ,NOFOLLOW)) { dir.force(true); }
            } finally { Files.deleteIfExists(temp); }
        }
    }

    /** Single trusted server thread can revoke admission with null. This touches memory only. */
    void publish(Frame current) {
        if(!eligible(current) || current.tick()<publishedTick || current.worldTick()<publishedWorldTick
            || (current.tick()==publishedTick && live.get()!=current)) {
            live.set(null); // reject an earlier tick or replacement after same-tick revocation
            wakePacedExpiredReady();return;
        }
        publishedTick=current.tick();
        publishedWorldTick=current.worldTick();
        live.set(current);wakePacedExpiredReady();
    }
    private void wakePacedExpiredReady(){var g=grant.get();if(paced!=null&&g!=null&&g.phase()==Phase.READY&&!g.requested().still(live.get()))LockSupport.unpark(worker);}
    private void expirePacedUnclaimed(PacedWorker authority)throws IOException{
        var g=grant.get();if(g==null||g.phase()!=Phase.READY||g.requested().still(live.get()))return;
        // CAS races exact native burnOnce. Only if no native claim EVER succeeded may
        // worker settle known empty; an ambiguous/restarted RESERVED record stays quarantined.
        if(grant.compareAndSet(g,null)&&!authority.expireUnclaimed(g.requested().bobber(),Math.max(g.requested().worldTick(),publishedWorldTick)))throw new IOException("unclaimed opportunity terminal was not committed");
    }
    private boolean eligible(Frame f) {
        return !closed&&!unavailable&&f!=null&&f.shape()&&world==f.world()&&deployment.equals(f.deployment())
            &&(journal.worldClock?f.hasWorldTick():f.worldTick()==-1);
    }
    /** Bounded one-element CAS buffer; no waiting on the writer, files, futures or locks. */
    boolean request(Frame realNativeBite) {
        if(!eligible(realNativeBite)||live.get()!=realNativeBite||!pending.compareAndSet(null,realNativeBite)) return false;
        LockSupport.unpark(worker);
        return true; // enqueued, NOT durable or authorized
    }
    /** Same-frame pre-discard receipt; never calls a file, waits or starts work. */
    boolean burnOnce(Frame frame) {
        var r=grant.get();
        return ready(r,frame)&&grant.compareAndSet(r,new Grant(r.requested(),Phase.BURNED,frame,null));
    }
    /** Nonbinding observation only; burnOnce still enforces the exact same-frame CAS. */
    boolean ready(Frame frame) { return ready(grant.get(),frame); }
    private boolean ready(Grant r,Frame frame) {
        return eligible(frame)&&live.get()==frame&&r!=null&&r.phase()==Phase.READY&&r.requested().still(frame);
    }
    /** Same original callback after its independent real discard+clear verification. */
    F005ManagedHandoff.Reservation take(Frame original) {
        var r=grant.get();
        if(!eligible(original)||live.get()!=original||r==null||r.phase()!=Phase.BURNED||r.claimed()!=original) return null;
        var lease=new F005ManagedHandoff.Reservation(deployment,original.bobber(),original.actor(),SITE,original.tick());
        return grant.compareAndSet(r,new Grant(r.requested(),Phase.TAKEN,original,lease))?lease:null;
    }

    /** Only the exact Java object produced by take (not equivalent fields) can join this spawn. */
    boolean claimNativeSpawn(F005ManagedHandoff.Reservation lease,ReelSettlement.Key key) {
        var r=grant.get();
        if(lease==null||key==null||r==null||r.phase()!=Phase.TAKEN||r.lease()!=lease) return false;
        return exactClaim(r,lease,key)&&grant.compareAndSet(r,new Grant(r.requested(),Phase.SPAWN_CLAIMED,r.claimed(),lease));
    }
    boolean stillClaimedForSpawn(F005ManagedHandoff.Reservation lease,ReelSettlement.Key key) {
        var r=grant.get();
        return r!=null&&r.phase()==Phase.SPAWN_CLAIMED&&r.lease()==lease&&exactClaim(r,lease,key);
    }
    private boolean exactClaim(Grant r,F005ManagedHandoff.Reservation lease,ReelSettlement.Key key) {
        var f=r.claimed();
        return lease!=null&&key!=null&&eligible(f)&&live.get()==f&&f.world()==key.world()
            &&f.owner()==key.player()&&f.hook()==key.hook()&&lease.same(key);
    }

    private void drain() {
        try(journal;var authority=paced==null?null:paced.openOnWorker(()->LockSupport.unpark(worker))) {
            if(paced!=null&&authority==null)throw new IOException("missing independent outstanding worker");
            if(authority!=null)pacedAuthority.set(authority);
            while(!closed) {
                if(authority!=null){if(authority.hasPending()&&!authority.drainOne())throw new IOException("outstanding native receipt was not committed");expirePacedUnclaimed(authority);}
                Frame next=pending.getAndSet(null);
                if(next==null) { LockSupport.park(this); continue; }
                if(!eligible(next)||!next.still(live.get())||(authority!=null&&!authority.canReserveBeforeNativeGrant(next.worldTick()))) continue;
                if(journal.append(next)&&eligible(next)&&next.still(live.get())) {
                    if(authority!=null&&!authority.reserveBeforeNativeGrant(next.bobber(),next.worldTick()))throw new IOException("outstanding opportunity was not committed");
                    // The separately durable opportunity is pessimistically retained if the native frame went stale.
                    if(eligible(next)&&next.still(live.get()))grant.set(new Grant(next,Phase.READY,null,null));
                    else if(authority!=null&&!authority.expireUnclaimed(next.bobber(),Math.max(next.worldTick(),publishedWorldTick)))throw new IOException("never-published opportunity terminal was not committed");
                }
            }
        } catch(IOException | RuntimeException failure) {
            unavailable=true;
        } finally { pacedAuthority.set(null);grant.set(null); pending.set(null); live.set(null); }
    }

    /** Signal is memory-only; physical close/join stays on the lifecycle supervisor. */
    void retire() {
        closed=true; live.set(null); grant.set(null); pending.set(null); LockSupport.unpark(worker);
    }
    @Override public void close() throws IOException {
        retire();
        try { worker.join(5000); }
        catch(InterruptedException stop) { Thread.currentThread().interrupt(); throw new IOException("interrupted private writer stop",stop); }
        if(worker.isAlive()) throw new IOException("writer did not stop; retain exclusive journal lock and retire fixture");
    }
    private static final class Journal implements AutoCloseable {
        private final Path path;
        private final boolean worldClock;
        private final FileChannel channel;
        private final FileLock lock;
        private final Object fileKey,parentKey;
        private final Set<UUID> spent=new HashSet<>();
        private long siteUntil,lastTick=-1,count;
        private final java.util.List<ByteBuffer> importRows=new java.util.ArrayList<>();
        private byte[] previous;
        Journal(Path path,UUID deployment,long magic) throws IOException { this(path,deployment,magic,false); }
        Journal(Path path,UUID deployment,long magic,boolean collectImport) throws IOException {
            this.path=path;
            this.worldClock=magic==MAGIC_WORLD_CLOCK;
            var parent=attrs(path.getParent());var file=attrs(path);
            check(safeFile(file,parent)&&parent.fileKey()!=null,"unsafe journal");
            this.fileKey=file.fileKey();this.parentKey=parent.fileKey();
            this.channel=FileChannel.open(path,StandardOpenOption.READ,StandardOpenOption.WRITE,NOFOLLOW);
            try {
                FileLock held=channel.tryLock();
                check(held!=null,"journal already owned by another writer");
                this.lock=held;
                stable();
                long size=channel.size();
                check(size>=HEADER&&(size-HEADER)%RECORD==0&&(size-HEADER)/RECORD<=LIMIT,
                    "torn/oversize journal: never repair or truncate");
                byte[] header=read(channel,HEADER);
                check(MessageDigest.isEqual(header,header(deployment,magic)),"wrong immutable world deployment or clock version");
                previous=hash(header,null);
                while(channel.position()<size) {
                    byte[] body=read(channel,BODY), expected=hash(body,previous), actual=read(channel,HASH);
                    check(MessageDigest.isEqual(expected,actual),"corrupted synchronized journal record");
                    ByteBuffer b=ByteBuffer.wrap(body);
                    long seq=b.getLong(),tick=b.getLong(),until=b.getLong();
                    UUID actor=id(b),bobber=id(b),admission=id(b);
                    boolean imported=worldClock&&tick==-1;
                    boolean validClock=imported
                        ? lastTick==-1&&until>=RENEW+39&&until<=Long.MAX_VALUE-RENEW-40&&(count==0||until==siteUntil)
                        : tick>=siteUntil&&tick>=lastTick&&tick<=Long.MAX_VALUE-RENEW-40
                            &&until>=tick+RENEW&&until<tick+RENEW+40;
                    check(seq==count+1&&validClock&&valid(actor)&&valid(admission)&&valid(bobber)
                        &&spent.add(bobber),"inconsistent or duplicate durable reservation");
                    if(collectImport) importRows.add(b);
                    count=seq;lastTick=tick;siteUntil=until;previous=actual;
                }
                stable();
            } catch(IOException | RuntimeException failure) {
                channel.close();
                if(failure instanceof IOException io) throw io;
                throw new IOException("unsafe or locked private journal",failure);
            }
        }
        boolean append(Frame f) throws IOException {
            long clock=worldClock?f.worldTick():f.tick();
            if(count>=LIMIT || clock<lastTick || clock<siteUntil || spent.contains(f.bobber())) return false;
            stable();
            check(channel.size()==HEADER+count*RECORD&&channel.position()==channel.size(),"journal changed while locked");
            long expires=clock+f.ticksLeft()-1+RENEW;
            var entry=ByteBuffer.allocate(BODY);
            entry.putLong(count+1).putLong(clock).putLong(expires);
            put(entry,f.actor());put(entry,f.bobber());put(entry,f.admission());
            var body=entry.array();var checksum=hash(body,previous);
            write(channel,ByteBuffer.wrap(body));write(channel,ByteBuffer.wrap(checksum));
            channel.force(true); // one combined durable publication, on the dedicated worker ONLY
            stable();
            check(channel.size()==HEADER+(count+1)*RECORD,"incomplete journal append");
            spent.add(f.bobber());count++;lastTick=clock;siteUntil=expires;previous=checksum;
            return true;
        }
        private void stable() throws IOException {
            var parent=attrs(path.getParent());var file=attrs(path);
            check(DIRECTORY_MODE.equals(mode(parent))&&parent.isDirectory()&&parentKey.equals(parent.fileKey())
                &&safeFile(file,parent)&&fileKey.equals(file.fileKey()),"journal namespace changed");
        }
        @Override public void close() throws IOException { try { lock.close(); } finally {channel.close();} }
    }
    private static void put(ByteBuffer b,UUID u) { b.putLong(u.getMostSignificantBits()).putLong(u.getLeastSignificantBits()); }
    private static UUID id(ByteBuffer b) { return new UUID(b.getLong(),b.getLong()); }
    private static byte[] header(UUID deployment,long magic) {
        var b=ByteBuffer.allocate(HEADER);b.putLong(magic);put(b,deployment);return b.array();
    }
    private static byte[] hash(byte[] body,byte[] prior) {
        try { var d=MessageDigest.getInstance("SHA-256"); if(prior!=null)d.update(prior); return d.digest(body); }
        catch(NoSuchAlgorithmException failure) { throw new AssertionError(failure); }
    }
    private static byte[] read(FileChannel c,int n) throws IOException {
        var b=ByteBuffer.allocate(n);while(b.hasRemaining())check(c.read(b)>0,"truncated ledger");return b.array();
    }
    private static void write(FileChannel c,ByteBuffer b) throws IOException {
        while(b.hasRemaining())check(c.write(b)>0,"incomplete ledger write");
    }
    private static boolean valid(UUID u) { return u!=null&&(u.getLeastSignificantBits()!=0||u.getMostSignificantBits()!=0); }
    private static String mode(PosixFileAttributes a){return PosixFilePermissions.toString(a.permissions());}
    private static PosixFileAttributes attrs(Path p) throws IOException {return Files.readAttributes(p,PosixFileAttributes.class,NOFOLLOW);}
    private static boolean safeFile(PosixFileAttributes file,PosixFileAttributes parent) {
        return file.isRegularFile()&&file.fileKey()!=null&&FILE_MODE.equals(mode(file))&&file.owner().equals(parent.owner());
    }
    private static Path trustedLocation(Path p) throws IOException {
        var file=Objects.requireNonNull(p).toAbsolutePath().normalize();
        var parent=file.getParent();
        check(parent!=null&&parent.equals(parent.toRealPath()),"journal parent is absent or symbolic");
        var state=attrs(parent);
        check(state.isDirectory()&&DIRECTORY_MODE.equals(mode(state)),"journal parent must be private 0700 POSIX");
        return file;
    }
    private static void check(boolean b,String why) throws IOException {if(!b)throw new IOException(why);}
}
