package origins.partybond.root;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import java.util.zip.CRC32C;

/** One private, off-thread account/world Blink cooldown log. No move, authority or event registration. */
final class RiftBlinkCooldownLog implements AutoCloseable {
    private static final int MAGIC=0x52424331, HEADER=36, RECORD=37, MAX_RECORDS=4096;
    private static final long WINDOW=8, COOLDOWN=500;
    private static final byte RESERVE=1, MOVED=2, NO_WRITE=3;
    private record Verdict(long tick,int status) {}
    static final class Grant {
        private final long serial,start,deadline;
        private final AtomicReference<Verdict> state=new AtomicReference<>();
        private Grant(long serial,long start,long deadline){this.serial=serial;this.start=start;this.deadline=deadline;}
        /** Native thread before attempting the already-authorized compare-and-move. No disk I/O. */
        boolean claim(long savedWorldTick){
            return savedWorldTick>=start&&savedWorldTick<=deadline
                &&state.compareAndSet(null,new Verdict(savedWorldTick,0));
        }
        /** Native thread after that same-tick result; never report no-write for ambiguity. */
        boolean finish(long savedWorldTick,boolean wrote){
            var prior=state.get();
            return prior!=null&&prior.status==0&&prior.tick==savedWorldTick
                &&state.compareAndSet(prior,new Verdict(savedWorldTick,wrote?MOVED:NO_WRITE));
        }
        /** Retire a request before movement begins; future takes fail. */
        boolean cancel(long savedWorldTick){
            return savedWorldTick>=start&&savedWorldTick<=deadline
                &&state.compareAndSet(null,new Verdict(savedWorldTick,NO_WRITE));
        }
        private void revoke(){state.compareAndSet(null,new Verdict(-1,-1));}
    }
    private record Row(byte kind,long serial,long time,long deadline,long fence) {}
    private final FileChannel channel;
    private final FileLock lock;
    private final Thread worker=Thread.currentThread();
    private Row current;
    private Grant outstanding;
    private int count;
    private boolean closed;

    private RiftBlinkCooldownLog(FileChannel channel,FileLock lock){this.channel=channel;this.lock=lock;}
    private static void putUuid(ByteBuffer dst,UUID u){dst.putLong(u.getMostSignificantBits()).putLong(u.getLeastSignificantBits());}
    private static UUID getUuid(ByteBuffer src){return new UUID(src.getLong(),src.getLong());}
    private static boolean real(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static int crc(byte[] b){var crc=new CRC32C();crc.update(b,0,RECORD-4);return (int)crc.getValue();}
    private static void write(FileChannel f,ByteBuffer b)throws IOException{
        while(b.hasRemaining())if(f.write(b)<=0)throw new IOException("short Blink cooldown write");
    }
    private static ByteBuffer read(FileChannel f,int n)throws IOException{
        var b=ByteBuffer.allocate(n);
        while(b.hasRemaining())if(f.read(b)<=0)throw new IOException("short Blink cooldown record");
        return b.flip();
    }
    /** Provision a new file only in the reviewed private directory; never overwrite or silently replace it. */
    static void provision(Path file,UUID world,UUID account)throws IOException {
        if(file==null||!real(world)||!real(account))throw new IOException("exact Blink log scope required");
        var b=ByteBuffer.allocate(HEADER).putInt(MAGIC);putUuid(b,world);putUuid(b,account);
        var full=file.toAbsolutePath();
        try(var f=FileChannel.open(full,StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){
            write(f,b.flip());f.force(true);
        }
        try(var dir=FileChannel.open(full.getParent(),StandardOpenOption.READ)){dir.force(true);}
    }
    /** No AUTO-CREATE, no repair. Partial/corrupt logs and another worker fail closed. */
    static RiftBlinkCooldownLog open(Path file,UUID world,UUID account)throws IOException {
        if(file==null||!real(world)||!real(account))throw new IOException("exact Blink log scope required");
        var f=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS);
        try{
            var lock=f.tryLock();
            if(lock==null)throw new IOException("Blink cooldown log already held");
            var x=new RiftBlinkCooldownLog(f,lock);
            long size=f.size();
            if(size<HEADER||(size-HEADER)%RECORD!=0||size>HEADER+(long)RECORD*MAX_RECORDS)
                throw new IOException("bad Blink cooldown log length");
            var h=read(f,HEADER);
            if(h.getInt()!=MAGIC||!world.equals(getUuid(h))||!account.equals(getUuid(h)))
                throw new IOException("wrong Blink cooldown log scope");
            for(int i=0;i<(size-HEADER)/RECORD;i++){
                var b=read(f,RECORD);
                var row=new Row(b.get(),b.getLong(),b.getLong(),b.getLong(),b.getLong());
                if(b.getInt()!=crc(b.array())||!x.valid(row))throw new IOException("invalid Blink cooldown history");
                x.current=row;x.count++;
            }
            return x;
        }catch(IOException|RuntimeException e){f.close();throw e;}
    }
    private static boolean safe(long tick){return tick>=0&&tick<=Long.MAX_VALUE-WINDOW-COOLDOWN;}
    private boolean valid(Row row){
        if(row.time<0||row.time>Long.MAX_VALUE-COOLDOWN||row.serial<1)return false;
        var old=current;
        if(row.kind==RESERVE)return safe(row.time)&&row.serial==(old==null?1:old.serial+1)
            &&(old==null||row.time>=old.fence)&&row.deadline==row.time+WINDOW&&row.fence==row.deadline+COOLDOWN;
        return old!=null&&old.kind==RESERVE&&old.serial==row.serial&&row.time>=old.time&&row.time<=old.deadline
            &&row.deadline==old.deadline&&((row.kind==MOVED&&row.fence==row.time+COOLDOWN)
                ||(row.kind==NO_WRITE&&row.fence==row.time));
    }
    private void usable()throws IOException{
        if(closed||Thread.currentThread()!=worker||!lock.isValid())throw new IOException("unexpected Blink log worker");
    }
    private void append(Row row)throws IOException{
        if(count>=MAX_RECORDS||!valid(row))throw new IOException("Blink cooldown record rejected");
        var b=ByteBuffer.allocate(RECORD).put(row.kind).putLong(row.serial).putLong(row.time).putLong(row.deadline).putLong(row.fence);
        b.putInt(crc(b.array()));
        try{write(channel,b.flip());channel.force(true);}catch(IOException failure){
            try{close();}catch(IOException closeFailure){failure.addSuppressed(closeFailure);}
            throw failure;
        }
        current=row;count++;
    }
    /** Durable permit before any movement. An unresolved reservation fences through deadline+500. */
    Grant reserve(long savedWorldTick)throws IOException{
        usable();
        if(!safe(savedWorldTick))throw new IOException("invalid saved world tick");
        if(current!=null&&savedWorldTick<current.fence)return null;
        if(count>MAX_RECORDS-2)throw new IOException("Blink cooldown log requires maintenance");
        if(outstanding!=null)outstanding.revoke();
        long serial=current==null?1:current.serial+1, deadline=savedWorldTick+WINDOW;
        append(new Row(RESERVE,serial,savedWorldTick,deadline,deadline+COOLDOWN));
        return outstanding=new Grant(serial,savedWorldTick,deadline);
    }
    /** Worker settlement uses native callback time: never substitute the delayed worker clock. */
    boolean settle(Grant grant)throws IOException{
        usable();
        if(grant==null||grant!=outstanding||current==null||current.kind!=RESERVE||grant.serial!=current.serial
                ||grant.start!=current.time||grant.deadline!=current.deadline)return false;
        var verdict=grant.state.get();
        if(verdict==null||(verdict.status!=MOVED&&verdict.status!=NO_WRITE))return false;
        append(new Row((byte)verdict.status,grant.serial,verdict.tick,grant.deadline,
            verdict.status==MOVED?verdict.tick+COOLDOWN:verdict.tick));
        outstanding=null;
        return true;
    }
    @Override public void close()throws IOException {
        if(Thread.currentThread()!=worker)throw new IOException("unexpected Blink log worker");
        if(!closed){closed=true;if(outstanding!=null)outstanding.revoke();channel.close();}
    }
}
