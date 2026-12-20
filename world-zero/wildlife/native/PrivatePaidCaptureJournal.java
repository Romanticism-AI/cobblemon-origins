package origins.nativeproof;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Arrays;
import java.util.Objects;
import java.util.Set;
import java.util.UUID;
import java.util.zip.CRC32C;
import static origins.nativeproof.NativeCaptureInspection.*;

/** New-format audit only: one paid original, stop, restart, and native owner re-read. No live auth or inventory writer. */
final class PrivatePaidCaptureJournal implements AutoCloseable {
    private static final int MAGIC=0x43415032, SPECIES=74, HEADER=4+6*16+1+SPECIES+4, ROW=1+16+16+32+4;
    private static final byte PARTY=1,PC=2,STOP=3,RESTART=4,RESTORED_PARTY=5,RESTORED_PC=6;
    private static final UUID ZERO=new UUID(0,0);
    private static final byte[] EMPTY=new byte[32];
    record Scope(UUID deployment,UUID world,Attempt attempt) {
        Scope {
            if(!id(deployment)||!id(world)||attempt==null)throw new IllegalArgumentException("missing paid capture scope");
        }
    }
    record SaveSeal(UUID id,String manifestSha256) {
        SaveSeal{
            if(!PrivatePaidCaptureJournal.id(id)||manifestSha256==null||!manifestSha256.matches("[0-9a-f]{64}")
                ||manifestSha256.equals("0".repeat(64)))throw new IllegalArgumentException("missing exact save seal");
        }
        byte[] bytes(){return java.util.HexFormat.of().parseHex(manifestSha256);}
    }
    /** Installed only by an independent private supervisor, not the event or file being audited. */
    interface SaveAuthority {
        boolean cleanlyStopped(Scope exact,Observation capture,SaveSeal sealed);
        boolean exactRestart(Scope exact,Observation capture,SaveSeal sealed,UUID newBoot);
    }
    static final class RestartView {
        private final PrivatePaidCaptureJournal owner;
        private final Scope scope;
        private final SaveSeal seal;
        private final UUID boot,priorSigned;
        private final Observation prior;
        private RestartView(PrivatePaidCaptureJournal j,UUID b){
            owner=j;scope=j.scope;seal=j.seal;boot=b;priorSigned=j.originalSigned;prior=j.capture;
        }
        boolean matches(UUID deployment,UUID world,UUID actualBoot,Attempt attempt,UUID liveSigned){
            return !owner.closed&&owner.lock.isValid()&&!owner.confirmed
                &&scope.deployment.equals(deployment)&&scope.world.equals(world)&&boot.equals(actualBoot)
                &&scope.attempt.equals(attempt)&&id(liveSigned)&&!priorSigned.equals(liveSigned)
                &&NativeCaptureInspection.matchesRestart(attempt,actualBoot,prior);
        }
        Observation prior(){return prior;}
        SaveSeal sealed(){return seal;}
    }
    record Verified(Scope scope,Observation original,SaveSeal sealed,UUID restartedBoot,Location persistedLocation) {}
    private final Scope scope;
    private final SaveAuthority authority;
    private final FileChannel file;
    private final FileLock lock;
    private final Thread worker=Thread.currentThread();
    private Observation capture;
    private UUID originalSigned,newBoot;
    private SaveSeal seal;
    private Location storedLocation;
    private volatile boolean closed,confirmed;
    private PrivatePaidCaptureJournal(Scope scope,SaveAuthority authority,FileChannel f,FileLock l){
        this.scope=scope;this.authority=authority;file=f;lock=l;
    }
    private static boolean id(UUID u){return u!=null&&!ZERO.equals(u);}
    private static void put(ByteBuffer b,UUID u){b.putLong(u.getMostSignificantBits()).putLong(u.getLeastSignificantBits());}
    private static UUID get(ByteBuffer b){return new UUID(b.getLong(),b.getLong());}
    private static int crc(ByteBuffer b){var x=new CRC32C();x.update(b.array(),0,b.capacity()-4);return (int)x.getValue();}
    private static void write(FileChannel f,ByteBuffer b)throws IOException{
        while(b.hasRemaining())if(f.write(b)<=0)throw new IOException("incomplete paid capture write");
    }
    private static ByteBuffer read(FileChannel f,int count)throws IOException{
        var b=ByteBuffer.allocate(count);
        while(b.hasRemaining())if(f.read(b)<=0)throw new IOException("incomplete paid capture read");
        return b.flip();
    }
    private static ByteBuffer header(Scope s){
        var a=s.attempt;
        var b=ByteBuffer.allocate(HEADER).putInt(MAGIC);
        put(b,s.deployment);put(b,s.world);put(b,a.reservation());put(b,a.originBoot());put(b,a.profile());put(b,a.specimen());
        byte[] name=a.species().getBytes(StandardCharsets.US_ASCII);
        b.put((byte)name.length).put(name);b.position(HEADER-4);b.putInt(crc(b));return b.flip();
    }
    private static Path ownerDirectory(Path target)throws IOException{
        var path=target.toAbsolutePath().normalize();
        var parent=path.getParent();
        if(parent==null||!parent.equals(parent.toRealPath())||!Files.isDirectory(parent,LinkOption.NOFOLLOW_LINKS)
            ||!Files.getPosixFilePermissions(parent,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------")))
            throw new IOException("paid capture requires original private 0700 directory");
        return path;
    }
    static void provision(Path target,Scope scope)throws IOException{
        Objects.requireNonNull(scope);
        var path=ownerDirectory(target);
        try(var f=FileChannel.open(path,Set.of(StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS),
                PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")))){
            write(f,header(scope));f.force(true);
        }
        try(var dir=FileChannel.open(path.getParent(),StandardOpenOption.READ)){dir.force(true);}
    }
    static PrivatePaidCaptureJournal open(Path target,Scope scope,SaveAuthority authority)throws IOException{
        Objects.requireNonNull(scope);
        Objects.requireNonNull(authority);
        var path=ownerDirectory(target);
        if(!Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS)
            ||!Files.getPosixFilePermissions(path,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rw-------"))
            ||!Integer.valueOf(1).equals(Files.getAttribute(path,"unix:nlink",LinkOption.NOFOLLOW_LINKS))
            ||!Files.getOwner(path,LinkOption.NOFOLLOW_LINKS).equals(Files.getOwner(path.getParent(),LinkOption.NOFOLLOW_LINKS)))
            throw new IOException("paid capture journal must be an owner-only regular file");
        var f=FileChannel.open(path,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS);
        try{
            var lock=f.tryLock();
            if(lock==null)throw new IOException("paid capture journal locked");
            long size=f.size();
            if(size<HEADER||size>HEADER+4*ROW||(size-HEADER)%ROW!=0
                ||!Arrays.equals(read(f,HEADER).array(),header(scope).array()))throw new IOException("wrong paid capture format or scope");
            var j=new PrivatePaidCaptureJournal(scope,authority,f,lock);
            for(int i=0;i<(size-HEADER)/ROW;i++){
                var row=read(f,ROW);
                byte kind=row.get();var first=get(row);var second=get(row);byte[] manifest=new byte[32];row.get(manifest);
                if(row.getInt()!=crc(row)||!j.accepts(kind,first,second,manifest))throw new IOException("invalid paid capture chain");
                j.remember(kind,first,second,manifest);
            }
            return j;
        }catch(IOException|RuntimeException failure){try{f.close();}catch(IOException io){failure.addSuppressed(io);}throw failure;}
    }
    private boolean accepts(byte kind,UUID a,UUID b,byte[] m){
        if(!id(a)||m.length!=32)return false;
        var originalBoot=scope.attempt.originBoot();
        return switch(kind){
            case PARTY,PC -> capture==null&&seal==null&&newBoot==null&&!confirmed&&id(b)&&Arrays.equals(m,EMPTY);
            case STOP -> capture!=null&&seal==null&&newBoot==null&&!confirmed&&!a.equals(originalBoot)&&ZERO.equals(b)&&!Arrays.equals(m,EMPTY);
            case RESTART -> capture!=null&&seal!=null&&newBoot==null&&!confirmed&&!a.equals(originalBoot)&&!a.equals(seal.id())
                &&seal.id().equals(b)&&Arrays.equals(m,seal.bytes());
            case RESTORED_PARTY,RESTORED_PC -> capture!=null&&seal!=null&&newBoot!=null&&!confirmed&&a.equals(newBoot)
                &&id(b)&&!b.equals(originalSigned)&&Arrays.equals(m,seal.bytes());
            default -> false;
        };
    }
    private void remember(byte kind,UUID a,UUID b,byte[] m){
        switch(kind){
            case PARTY,PC -> {
                capture=new Observation(scope.attempt,scope.attempt.originBoot(),a,kind==PARTY?Location.PARTY:Location.PC);
                originalSigned=b;
            }
            case STOP -> seal=new SaveSeal(a,java.util.HexFormat.of().formatHex(m));
            case RESTART -> newBoot=a;
            case RESTORED_PARTY,RESTORED_PC -> {
                storedLocation=kind==RESTORED_PARTY?Location.PARTY:Location.PC;confirmed=true;
            }
            default -> throw new IllegalStateException("unknown paid capture record");
        }
    }
    private void worker()throws IOException{
        if(closed||Thread.currentThread()!=worker||!lock.isValid())throw new IOException("paid capture worker unavailable");
    }
    private boolean append(byte kind,UUID a,UUID b,byte[] m)throws IOException{
        if(!accepts(kind,a,b,m))return false;
        var row=ByteBuffer.allocate(ROW).put(kind);put(row,a);put(row,b);row.put(m);row.putInt(crc(row));
        try{write(file,row.flip());file.force(true);}catch(IOException failure){
            try{close();}catch(IOException io){failure.addSuppressed(io);}throw failure;
        }
        remember(kind,a,b,m);return true;
    }
    boolean recordPaid(PaidCallbackObservation proof)throws IOException{
        worker();
        if(proof==null||!scope.deployment.equals(proof.deployment())||!scope.world.equals(proof.world()))return false;
        var o=proof.observation();
        return o!=null&&scope.attempt.equals(o.attempt())&&scope.attempt.originBoot().equals(o.boot())&&o.location()!=null
            &&append(o.location()==Location.PARTY?PARTY:PC,o.ball(),proof.signedSession(),EMPTY);
    }
    boolean recordStop(SaveSeal exact)throws IOException{
        worker();
        if(exact==null||!accepts(STOP,exact.id(),ZERO,exact.bytes())||!authority.cleanlyStopped(scope,capture,exact))return false;
        return append(STOP,exact.id(),ZERO,exact.bytes());
    }
    boolean recordRestart(SaveSeal expected,UUID boot)throws IOException{
        worker();
        if(seal==null||!seal.equals(expected)||!accepts(RESTART,boot,seal.id(),seal.bytes())
            ||!authority.exactRestart(scope,capture,seal,boot))return false;
        return append(RESTART,boot,seal.id(),seal.bytes());
    }
    RestartView currentView(SaveSeal expected,UUID boot)throws IOException{
        worker();
        if(confirmed||newBoot==null||!newBoot.equals(boot)||!seal.equals(expected)||!authority.exactRestart(scope,capture,seal,boot))
            return null;
        return new RestartView(this,newBoot);
    }
    boolean recordOwnership(PaidRestartOwnership proof)throws IOException{
        worker();
        if(proof==null||proof.view()==null||proof.view().owner!=this||!proof.view().matches(scope.deployment,scope.world,
            newBoot,scope.attempt,proof.currentSigned())||proof.location()==null
            ||!authority.exactRestart(scope,capture,seal,newBoot))return false;
        return append(proof.location()==Location.PARTY?RESTORED_PARTY:RESTORED_PC,newBoot,proof.currentSigned(),seal.bytes());
    }
    Verified verified()throws IOException{
        worker();
        return confirmed&&authority.exactRestart(scope,capture,seal,newBoot)
            ?new Verified(scope,capture,seal,newBoot,storedLocation):null;
    }
    @Override public void close()throws IOException{
        if(Thread.currentThread()!=worker)throw new IOException("paid capture journal owned by worker");
        if(!closed){closed=true;file.close();}
    }
}
