package origins.workshop;
import java.io.*;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.Function;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
/** Closed one-attempt inherited process pipes, never native game thread or Minecraft console. */
final class FinalGatherLocalIpc{
 private static final byte[] DOMAIN="origins/final-native-gather-local-ipc/2\0".getBytes(StandardCharsets.US_ASCII);
 private static void need(boolean b){if(!b)throw new IllegalStateException("final gather IPC refused");}
 private static long remaining(long end){long n=end-System.nanoTime();need(n>0);return n;}
 private static byte[] read(InputStream in,int n,long end)throws Exception{remaining(end);byte[] b=in.readNBytes(n);need(b.length==n);remaining(end);return b;}
 private static void write(OutputStream out,byte[] b,long end)throws Exception{remaining(end);out.write(b);out.flush();remaining(end);}
 private static byte[] mac(byte[] k,byte d,byte[] c,byte[] len,byte[] data)throws Exception{var m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(k,"HmacSHA256"));m.update(DOMAIN);m.update(d);m.update(c);m.update(len);m.update(data);return m.doFinal();}
 private final AtomicBoolean used=new AtomicBoolean();
 private boolean begin(InputStream in,OutputStream out,Thread game,long ms){return in!=null&&out!=null&&game!=null&&game!=Thread.currentThread()&&ms>=1&&ms<=5000&&used.compareAndSet(false,true);}
 private static void send(OutputStream out,byte[] key,byte direction,byte[] challenge,byte[] data,long end)throws Exception{need(data!=null&&data.length>0&&data.length<=FinalGatherXpWire.MAX);byte[] len=ByteBuffer.allocate(4).putInt(data.length).array();write(out,len,end);write(out,data,end);write(out,mac(key,direction,challenge,len,data),end);}
 boolean exchangeStarted(InputStream in,OutputStream out,Thread game,long ms,Function<FinalGatherXpReceipt.Mark,CompletionStage<FinalGatherXpReceipt.DurableProof>> dispatch){if(dispatch==null||!begin(in,out,game,ms))return false;byte[] key=null;
  try{long end=System.nanoTime()+TimeUnit.MILLISECONDS.toNanos(ms);key=read(in,32,end);byte[] challenge=read(in,32,end),len=read(in,4,end);int n=ByteBuffer.wrap(len).getInt();need(n>0&&n<=FinalGatherXpWire.MAX);byte[] raw=read(in,n,end),tag=read(in,32,end);need(MessageDigest.isEqual(tag,mac(key,(byte)'P',challenge,len,raw)));var mark=FinalGatherXpWire.decode(raw);need(mark!=null);var pending=dispatch.apply(mark);need(pending!=null);var proof=pending.toCompletableFuture().get(remaining(end),TimeUnit.NANOSECONDS);need(proof!=null&&mark.equals(proof.mark()));send(out,key,(byte)'R',challenge,FinalGatherXpWire.encodeAck(proof),end);return true;}catch(Exception|LinkageError refusal){return false;}finally{if(key!=null)Arrays.fill(key,(byte)0);}
 }
 boolean sendAcceptedHit(InputStream in,OutputStream out,Thread game,long ms,NativeFinalGatherObserver.Hit h){return sendHit(in,out,game,ms,FinalGatherHitWire.encode(h));}
 boolean sendAcceptedHit(InputStream in,OutputStream out,Thread game,long ms,NativeStormfernObserver.Hit h){return sendHit(in,out,game,ms,FinalGatherHitWire.encode(h));}
 private boolean sendHit(InputStream in,OutputStream out,Thread game,long ms,byte[] hit){if(hit==null||!begin(in,out,game,ms))return false;byte[] key=null;try{long end=System.nanoTime()+TimeUnit.MILLISECONDS.toNanos(ms);key=read(in,32,end);byte[] challenge=read(in,32,end);send(out,key,(byte)'H',challenge,hit,end);return true;}catch(Exception|LinkageError refusal){return false;}finally{if(key!=null)Arrays.fill(key,(byte)0);}}
}
