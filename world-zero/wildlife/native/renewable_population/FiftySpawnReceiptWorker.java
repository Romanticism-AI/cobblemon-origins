package origins.nativeproof;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFileAttributes;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import javax.crypto.*;
/** Dedicated bounded proof transport. Worker never reads native world/entity/player.
 * Native server thread only offers opaque immutable tokens and reads exact cached ack. */
public final class FiftySpawnReceiptWorker implements AutoCloseable{
 static final String ACK="ORIGINS-FIFTY-SPAWN-ACK-V1",DOMAIN="ORIGINS-FIFTY-NATIVE-RECEIPT-V1";
 private record Work(String kind,Object token){}
 private record Pending(Work work,String serial,String context,String scopeDigest,Map<String,Object> fields){}
 private final Path dir;private final FiftyRegionalAdmission.Scope scope;private final SecretKey nativeKey,regionalKey,ackKey;
 private final ArrayBlockingQueue<Work> queue=new ArrayBlockingQueue<>(300);
 private final ConcurrentMap<Object,Boolean> submitted=new ConcurrentHashMap<>();
 private final Set<Object> durable=ConcurrentHashMap.newKeySet();private final Set<Object> claimConsumed=ConcurrentHashMap.newKeySet(),battleCompleted=ConcurrentHashMap.newKeySet();
 private final AtomicBoolean closed=new AtomicBoolean(),poisoned=new AtomicBoolean();
 private final Thread thread;
 private FiftySpawnReceiptWorker(Path dir,FiftyRegionalAdmission.Scope scope,SecretKey n,SecretKey r,SecretKey a){this.dir=dir;this.scope=scope;nativeKey=n;regionalKey=r;ackKey=a;thread=new Thread(this::run,"origins-fifty-spawn-proof-worker");thread.setDaemon(true);}
 public static FiftySpawnReceiptWorker open(boolean independentlyReviewed,Path dir,FiftyRegionalAdmission.Scope scope,SecretKey n,SecretKey r,SecretKey a)throws IOException{
   if(!independentlyReviewed||scope==null||!scope.exact()||!key(n)||!key(r)||!key(a)||same(n,r)||same(n,a)||same(r,a)||!safeDirectory(dir))return null;
   var out=new FiftySpawnReceiptWorker(dir,scope,n,r,a);out.thread.start();return out;
 }
 private static boolean key(SecretKey k){return k!=null&&"HmacSHA256".equals(k.getAlgorithm())&&k.getEncoded()!=null&&k.getEncoded().length==32;}
 private static boolean same(SecretKey a,SecretKey b){return MessageDigest.isEqual(a.getEncoded(),b.getEncoded());}
 private static boolean safeDirectory(Path dir)throws IOException{
   return dir!=null&&dir.isAbsolute()&&dir.equals(dir.toRealPath())&&Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS)&&Files.readAttributes(dir,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS).permissions().equals(PosixFilePermissions.fromString("rwx------"));
 }
 public boolean submitPrepared(FiftyManagedSpawnHost.Prepared token){return token!=null&&scope.fields().equals(token.receiptScope())&&submit(new Work("SAFE_NATIVE_SPAWN_PREPARE",token));}
 public boolean submitBound(FiftyManagedSpawnHost.Bound token){return token!=null&&scope.fields().equals(token.receiptScope())&&submit(new Work("EXACT_NATIVE_ADD_AND_LOAD",token));}
 public boolean submitClaim(FiftyFirstEngagementHost.Claim token){return token!=null&&scope.fields().equals(token.receiptScope())&&submit(new Work("FIRST_NATIVE_ENGAGEMENT",token));}
 public boolean submitExpired(FiftyFirstEngagementHost.Expired token){return token!=null&&scope.fields().equals(token.receiptScope())&&submit(new Work("NATIVE_ORIGINAL_STILL_ALIVE_IDLE",token));}
 public boolean submitStarted(FiftyNativeBattleBridge.Started token){return token!=null&&scope.fields().equals(token.receiptScope())&&submit(new Work("ACTUAL_NATIVE_BATTLE_ACCEPTED",token));}
 public boolean submitTerminal(FiftyNativeBattleBridge.Terminal token){return token!=null&&scope.fields().equals(token.receiptScope())&&submit(new Work("EXACT_NATIVE_TERMINAL",token));}
 public boolean submitSurvived(FiftyNativeBattleBridge.Survived token){return token!=null&&scope.fields().equals(token.receiptScope())&&submit(new Work("NATIVE_ORIGINAL_STILL_ALIVE_IDLE",token));}
 public boolean durableClaim(FiftyFirstEngagementHost.Claim token){return token!=null&&durable.contains(token)&&!poisoned.get()&&!closed.get();}
 public boolean durableExpired(FiftyFirstEngagementHost.Expired token){return token!=null&&durable.contains(token)&&!poisoned.get()&&!closed.get();}
 public boolean durableStarted(FiftyNativeBattleBridge.Started token){return token!=null&&durable.contains(token)&&!poisoned.get()&&!closed.get();}
 public boolean durableTerminal(FiftyNativeBattleBridge.Terminal token){return token!=null&&durable.contains(token)&&!poisoned.get()&&!closed.get();}
 public boolean durableSurvived(FiftyNativeBattleBridge.Survived token){return token!=null&&durable.contains(token)&&!poisoned.get()&&!closed.get();}
 /** Exact retained actual accepted battle acknowledgement matches original claim, no native read. */
 public boolean acceptedClaim(FiftyFirstEngagementHost.Claim claim){
   if(claim==null||poisoned.get()||closed.get())return false;var c=claim.receiptFields();
   for(var v:durable)if(v instanceof FiftyNativeBattleBridge.Started start){
     var e=start.receiptFields();if(List.of("slot","generation","entity","pokemon","actor","session").stream().allMatch(k->Objects.equals(c.get(k),e.get(k)))&&e.get("now") instanceof Long tick&&c.get("now") instanceof Long old&&old<=tick&&tick-old<60){claimConsumed.add(start);if(battleCompleted.remove(start)){claimConsumed.remove(start);forget(start);}return true;}
   }return false;
 }

 private boolean submit(Work w){
   if(closed.get()||poisoned.get())return false;
   if(durable.contains(w.token))return true;
   if(submitted.containsKey(w.token))return true;
   if(submitted.size()>=300||submitted.putIfAbsent(w.token,Boolean.TRUE)!=null)return false;
   if(queue.offer(w))return true;
   submitted.remove(w.token);return false;
 }
 public boolean durablePrepared(FiftyManagedSpawnHost.Prepared exact){return exact!=null&&durable.contains(exact)&&!poisoned.get()&&!closed.get();}
 public boolean durableBound(FiftyManagedSpawnHost.Bound exact){return exact!=null&&durable.contains(exact)&&!poisoned.get()&&!closed.get();}
 /** Called only after durable terminal/surviving ack by the native bridge. */
 public void finishBattle(FiftyNativeBattleBridge.Started started,Object outcome){
   if(started==null||outcome==null||!durable.contains(outcome))return;
   forget(outcome);battleCompleted.add(started);
   if(claimConsumed.remove(started)){battleCompleted.remove(started);forget(started);}
 }
 /** Explicit server-thread retirement after consuming cached ack. No native mutation. */
 public void forget(Object exact){if(exact!=null){durable.remove(exact);submitted.remove(exact);}}
 private static String sha(Object v)throws GeneralSecurityException{return FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(v));}
 private Pending publish(Work w)throws IOException,GeneralSecurityException{
   Map<String,Object> sc,f;byte[] n,rp=null,rt=null;
   if(w.token instanceof FiftyManagedSpawnHost.Prepared p){sc=p.receiptScope();f=p.receiptFields();var seal=p.seal(nativeKey,regionalKey);n=seal.nativeTag();rp=seal.regionalPayload();rt=seal.regionalTag();}
   else if(w.token instanceof FiftyManagedSpawnHost.Bound b){sc=b.receiptScope();f=b.receiptFields();n=b.seal(nativeKey);}
   else if(w.token instanceof FiftyFirstEngagementHost.Claim c){sc=c.receiptScope();f=c.receiptFields();var seal=c.seal(nativeKey,regionalKey);n=seal.nativeTag();rp=seal.regionalPayload();rt=seal.regionalTag();}
   else if(w.token instanceof FiftyFirstEngagementHost.Expired e){sc=e.receiptScope();f=e.receiptFields();n=e.seal(nativeKey);}
   else if(w.token instanceof FiftyNativeBattleBridge.Started x){sc=x.receiptScope();f=x.receiptFields();n=x.seal(nativeKey);}
   else if(w.token instanceof FiftyNativeBattleBridge.Terminal x){sc=x.receiptScope();f=x.receiptFields();n=x.seal(nativeKey);}
   else if(w.token instanceof FiftyNativeBattleBridge.Survived x){sc=x.receiptScope();f=x.receiptFields();n=x.seal(nativeKey);}
   else throw new IOException("not opaque native lifecycle token");
   if(!scope.fields().equals(sc)||!safeDirectory(dir))throw new IOException("wrong exact worker scope");
   String gate=rp==null?null:FiftyStage33NativeInventory.sha(rp);
   String serial=sha(Arrays.asList(DOMAIN,w.kind,sc,f,gate)),ctx=sha(List.of(w.kind,sc,f)),scopeDigest=sha(sc);
   var hx=HexFormat.of();
   String raw="{\"fields\":"+new String(FiftyRegionalAdmission.canonical(f),StandardCharsets.US_ASCII)+",\"kind\":\""+w.kind+"\",\"nativeTag\":\""+hx.formatHex(n)+"\",\"regionalPayload\":"+(rp==null?"null":"\""+hx.formatHex(rp)+"\"")+",\"regionalTag\":"+(rt==null?"null":"\""+hx.formatHex(rt)+"\"")+",\"scope\":"+new String(FiftyRegionalAdmission.canonical(sc),StandardCharsets.US_ASCII)+"}";
   RenewableNativeReceiptSpool.publishExact(dir,serial,raw.getBytes(StandardCharsets.US_ASCII));
   return new Pending(w,serial,ctx,scopeDigest,f);
 }
 static byte[] ackBody(String kind,String serial,String context,String scopeDigest,Map<String,Object> f){
   String phase=switch(kind){case "SAFE_NATIVE_SPAWN_PREPARE"->"PENDING";case "EXACT_NATIVE_ADD_AND_LOAD"->"BOUND";case "FIRST_NATIVE_ENGAGEMENT"->"RESERVED";case "ACTUAL_NATIVE_BATTLE_ACCEPTED"->"BATTLE";case "EXACT_NATIVE_TERMINAL"->"TERMINAL";case "NATIVE_ORIGINAL_STILL_ALIVE_IDLE"->"BOUND_IDLE";default->throw new IllegalArgumentException("wrong lifecycle kind");};
   return String.join("\t",ACK,kind,serial,context,phase,scopeDigest,String.valueOf(f.get("slot")),String.valueOf(f.get("generation")),String.valueOf(f.get("entity")),String.valueOf(f.get("pokemon")),String.valueOf(f.get("now"))).getBytes(StandardCharsets.US_ASCII);
 }
 private boolean ack(Pending p)throws IOException,GeneralSecurityException{
   Path a=dir.resolve(p.serial+".ack");if(!Files.exists(a,LinkOption.NOFOLLOW_LINKS))return false;
   var before=Files.readAttributes(a,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   if(!before.isRegularFile()||before.fileKey()==null||!before.permissions().equals(PosixFilePermissions.fromString("rw-------"))||before.size()>2048||((Number)Files.getAttribute(a,"unix:nlink",LinkOption.NOFOLLOW_LINKS)).longValue()!=1)return false;
   byte[] raw=Files.readAllBytes(a);var after=Files.readAttributes(a,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   if(!before.fileKey().equals(after.fileKey())||before.size()!=after.size()||!before.lastModifiedTime().equals(after.lastModifiedTime()))return false;
   byte[] body=ackBody(p.work.kind,p.serial,p.context,p.scopeDigest,p.fields);
   var m=Mac.getInstance("HmacSHA256");m.init(ackKey);
   String expected=new String(body,StandardCharsets.US_ASCII)+"\t"+HexFormat.of().formatHex(m.doFinal(body))+"\n";
   return MessageDigest.isEqual(raw,expected.getBytes(StandardCharsets.US_ASCII));
 }
 private void run(){
   Map<Object,Pending> pending=new IdentityHashMap<>();
   try{
     while(!closed.get()||!queue.isEmpty()){
       Work w=queue.poll(20,TimeUnit.MILLISECONDS);if(w!=null&&submitted.containsKey(w.token)){var p=publish(w);pending.put(w.token,p);}
       for(var it=pending.entrySet().iterator();it.hasNext();){var e=it.next();if(!submitted.containsKey(e.getKey())){it.remove();continue;}if(ack(e.getValue())){if(durable.size()>=300)throw new IOException("bounded ack cache full");durable.add(e.getKey());submitted.remove(e.getKey());it.remove();}}
       if(pending.size()>300)throw new IOException("bounded pending overflow");
     }
   }catch(IOException|GeneralSecurityException|RuntimeException|InterruptedException|LinkageError unavailable){poisoned.set(true);}
 }
 public boolean failed(){return poisoned.get();}
 /** Nonblocking; queued publication drains, no native world call or join. */
 @Override public void close(){closed.set(true);}
}
