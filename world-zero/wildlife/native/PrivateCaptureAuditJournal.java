package origins.nativeproof;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.charset.StandardCharsets;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.Arrays;
import java.util.Objects;
import java.util.UUID;
import java.util.zip.CRC32C;
import static origins.nativeproof.NativeCaptureInspection.*;

/** Private worker-only, one-attempt capture audit trail. Never a capture or restart authority. */
final class PrivateCaptureAuditJournal implements AutoCloseable {
    private static final int MAGIC=0x43415031, SPECIES=74, HEADER=4+6*16+1+SPECIES+4, STEP=1+16+4;
    private static final byte PARTY=1, PC=2, CLEAN_STOP=3, RESTART=4;
    record Scope(UUID world,UUID ball,Attempt attempt) {
        Scope {
            if(!real(world)||!real(ball)||attempt==null)throw new IllegalArgumentException("missing private capture scope");
        }
    }
    /** Built from the locked audit log only; a snapshot has no player or login authority. */
    static final class RestartView {
        private final Scope scope;
        private final UUID seal,boot;
        private final Observation observation;
        private RestartView(Scope scope,UUID seal,UUID boot,Observation observation){
            this.scope=scope;this.seal=seal;this.boot=boot;this.observation=observation;
        }
        boolean matches(UUID actualWorld,UUID actualSeal,UUID actualBoot,Attempt exact){
            return scope.world.equals(actualWorld)&&seal.equals(actualSeal)&&boot.equals(actualBoot)
                &&scope.attempt.equals(exact)&&NativeCaptureInspection.matchesRestart(exact,actualBoot,observation);
        }
        Observation observation(){return observation;}
    }
    private final Scope scope;
    private final FileChannel file;
    private final FileLock lock;
    private final Thread worker=Thread.currentThread();
    private Observation captured;
    private UUID seal,newBoot;
    private boolean closed;
    private PrivateCaptureAuditJournal(Scope scope,FileChannel file,FileLock lock){
        this.scope=scope;this.file=file;this.lock=lock;
    }
    private static boolean real(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static void uuid(ByteBuffer b,UUID u){b.putLong(u.getMostSignificantBits()).putLong(u.getLeastSignificantBits());}
    private static UUID uuid(ByteBuffer b){return new UUID(b.getLong(),b.getLong());}
    private static void write(FileChannel f,ByteBuffer b)throws IOException{
        while(b.hasRemaining())if(f.write(b)<=0)throw new IOException("incomplete capture journal write");
    }
    private static ByteBuffer read(FileChannel f,int n)throws IOException{
        var b=ByteBuffer.allocate(n);
        while(b.hasRemaining())if(f.read(b)<=0)throw new IOException("incomplete capture journal read");
        return b.flip();
    }
    private static int check(ByteBuffer b){
        final var crc=new CRC32C();crc.update(b.array(),0,b.capacity()-4);return (int)crc.getValue();
    }
    private static ByteBuffer header(Scope s){
        var a=s.attempt;
        var b=ByteBuffer.allocate(HEADER).putInt(MAGIC);
        uuid(b,s.world);uuid(b,s.ball);uuid(b,a.reservation());uuid(b,a.originBoot());uuid(b,a.profile());uuid(b,a.specimen());
        byte[] species=a.species().getBytes(StandardCharsets.US_ASCII);
        b.put((byte)species.length).put(species);
        b.position(HEADER-4);b.putInt(check(b));return b.flip();
    }
    /** Separate explicit provisioning in a reviewed private directory; never overwrite. */
    static void provision(Path target,Scope scope)throws IOException {
        Objects.requireNonNull(scope);
        var path=target.toAbsolutePath();
        try(var f=FileChannel.open(path,StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){
            write(f,header(scope));f.force(true);
        }
        try(var dir=FileChannel.open(path.getParent(),StandardOpenOption.READ)){dir.force(true);}
    }
    /** Supplied scope must come from the operator's independent reviewed attempt, not this file. */
    static PrivateCaptureAuditJournal open(Path target,Scope scope)throws IOException {
        Objects.requireNonNull(scope);
        var f=FileChannel.open(target,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS);
        try{
            var lock=f.tryLock();
            if(lock==null)throw new IOException("capture journal already open");
            long n=f.size();
            if(n<HEADER||n>HEADER+3*STEP||(n-HEADER)%STEP!=0||!Arrays.equals(read(f,HEADER).array(),header(scope).array()))
                throw new IOException("malformed or wrong capture journal scope");
            var x=new PrivateCaptureAuditJournal(scope,f,lock);
            for(int i=0;i<(n-HEADER)/STEP;i++){
                var row=read(f,STEP);byte kind=row.get();UUID value=uuid(row);
                if(row.getInt()!=check(row)||!x.accepts(kind,value))throw new IOException("invalid capture journal chain");
                x.remember(kind,value);
            }
            return x;
        }catch(IOException|RuntimeException failure){try{f.close();}catch(IOException e){failure.addSuppressed(e);}throw failure;}
    }
    private boolean accepts(byte kind,UUID id){
        if(!real(id))return false;
        var origin=scope.attempt.originBoot();
        return switch(kind){
            case PARTY,PC -> captured==null&&seal==null&&newBoot==null&&origin.equals(id);
            case CLEAN_STOP -> captured!=null&&seal==null&&newBoot==null&&!origin.equals(id);
            case RESTART -> captured!=null&&seal!=null&&newBoot==null&&!origin.equals(id)&&!seal.equals(id);
            default -> false;
        };
    }
    private void remember(byte kind,UUID id){
        switch(kind) {
            case PARTY,PC -> captured=new Observation(scope.attempt,id,scope.ball,kind==PARTY?Location.PARTY:Location.PC);
            case CLEAN_STOP -> seal=id;
            case RESTART -> newBoot=id;
            default -> throw new IllegalStateException("unknown capture journal row");
        }
    }
    private void requireWorker()throws IOException{
        if(closed||Thread.currentThread()!=worker||!lock.isValid())throw new IOException("capture journal worker unavailable");
    }
    private boolean append(byte kind,UUID id)throws IOException{
        if(!accepts(kind,id))return false;
        var b=ByteBuffer.allocate(STEP).put(kind);uuid(b,id);b.putInt(check(b));
        try{write(file,b.flip());file.force(true);}catch(IOException e){
            try{close();}catch(IOException failure){e.addSuppressed(failure);}throw e;
        }
        remember(kind,id);return true;
    }
    /** Call from the worker with the observation copied from this exact trusted native observer only. */
    boolean recordObserved(UUID actualWorld,CallbackObservation callback)throws IOException{
        requireWorker();
        Observation observation=callback==null?null:callback.data();
        if(!scope.world.equals(actualWorld)||observation==null||!scope.attempt.equals(observation.attempt())
            ||!scope.ball.equals(observation.ball())||observation.location()==null)return false;
        return append(observation.location()==Location.PARTY?PARTY:PC,observation.boot());
    }
    /** Caller must have independently observed completed save and clean stop in the original boot. */
    boolean recordCleanStop(UUID actualWorld,UUID stoppedBoot,UUID cleanSeal)throws IOException{
        requireWorker();
        return scope.world.equals(actualWorld)&&scope.attempt.originBoot().equals(stoppedBoot)&&append(CLEAN_STOP,cleanSeal);
    }
    /** Caller must have independently established native restart from the actual sealed same save. */
    boolean recordRestart(UUID actualWorld,UUID priorCleanSeal,UUID distinctBoot)throws IOException{
        requireWorker();
        return scope.world.equals(actualWorld)&&seal!=null&&seal.equals(priorCleanSeal)&&append(RESTART,distinctBoot);
    }
    RestartView restartView(UUID actualWorld,UUID actualSeal,UUID actualBoot)throws IOException{
        requireWorker();
        return newBoot!=null&&newBoot.equals(actualBoot)&&scope.world.equals(actualWorld)&&seal.equals(actualSeal)
            ?new RestartView(scope,seal,newBoot,captured):null;
    }
    @Override public void close()throws IOException{
        if(Thread.currentThread()!=worker)throw new IOException("wrong capture journal close thread");
        if(!closed){closed=true;file.close();}
    }
}
