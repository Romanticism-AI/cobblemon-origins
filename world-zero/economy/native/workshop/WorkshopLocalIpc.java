package origins.workshop;

import java.io.InputStream;
import java.io.OutputStream;
import java.nio.ByteBuffer;
import java.security.MessageDigest;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.TimeUnit;
import java.util.function.Function;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Dedicated inherited process pipe; never Minecraft console or game thread. */
final class WorkshopLocalIpc {
    private static final byte[] DOMAIN="origins/workshop-local-ipc/1\0".getBytes(java.nio.charset.StandardCharsets.US_ASCII);
    private static void require(boolean b){if(!b)throw new IllegalStateException("private Workshop IPC refused");}
    private static long remaining(long end){long n=end-System.nanoTime();require(n>0);return n;}
    private static byte[] read(InputStream in,int n,long end)throws Exception{
        remaining(end);byte[] b=in.readNBytes(n);require(b.length==n);remaining(end);return b;
    }
    private static void write(OutputStream out,byte[] b,long end)throws Exception{remaining(end);out.write(b);out.flush();remaining(end);}
    private static byte[] mac(byte[] key,byte dir,byte[] challenge,byte[] length,byte[] data)throws Exception{
        var m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(key,"HmacSHA256"));
        m.update(DOMAIN);m.update(dir);m.update(challenge);m.update(length);m.update(data);return m.doFinal();
    }
    private final java.util.concurrent.atomic.AtomicBoolean used=new java.util.concurrent.atomic.AtomicBoolean();
    boolean exchange(InputStream in,OutputStream out,Thread gameThread,long millis,
            Function<WorkshopWire.Envelope,CompletionStage<WorkshopFabricReceipt.DurableProof>> dispatch){
        if(in==null||out==null||gameThread==null||Thread.currentThread()==gameThread||millis<1||millis>5000||dispatch==null||!used.compareAndSet(false,true))return false;
        byte[] key=null;
        try{
            // The independently authorized parent owns the exact inherited
            // pipe endpoints and enforces the absolute IO deadline, closing
            // its channel on timeout. This worker never waits on game thread.
            long end=System.nanoTime()+TimeUnit.MILLISECONDS.toNanos(millis);
            key=read(in,32,end);byte[] challenge=read(in,32,end),length=read(in,4,end);
            int n=ByteBuffer.wrap(length).getInt();require(n>0&&n<=WorkshopWire.MAX_BYTES);
            byte[] planBytes=read(in,n,end),tag=read(in,32,end);
            require(MessageDigest.isEqual(tag,mac(key,(byte)'P',challenge,length,planBytes)));
            var plan=WorkshopWire.parse(planBytes);require(plan!=null);
            // Dispatch must return a stage immediately; native mutation and
            // readback run on appropriate native/off-thread executors.
            // A timeout never cancels an ambiguous native transaction.
            var stage=dispatch.apply(plan);require(stage!=null);
            var proof=stage.toCompletableFuture().get(remaining(end),TimeUnit.NANOSECONDS);
            byte[] response=WorkshopWire.encodeProof(plan,proof);require(response!=null);
            byte[] size=ByteBuffer.allocate(4).putInt(response.length).array();
            write(out,size,end);write(out,response,end);write(out,mac(key,(byte)'R',challenge,size,response),end);
            return true;
        }catch(Exception|LinkageError refused){return false;}
        finally{if(key!=null)java.util.Arrays.fill(key,(byte)0);}
    }
}
