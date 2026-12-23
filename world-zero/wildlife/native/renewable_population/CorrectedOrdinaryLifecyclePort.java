package origins.nativeproof;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import javax.crypto.SecretKey;
/** Native immutable ordinary lifecycle observer, bounded off-thread spool and
 * independently signed durable ACK cache. Never opens filesystem on game thread. */
final class CorrectedOrdinaryLifecyclePort implements AutoCloseable {
 static final String FILE="ORIGINS-CORRECTED-ORDINARY-LIFECYCLE-FILE-V1",ACK="ORIGINS-CORRECTED-ORDINARY-LIFECYCLE-ACK-V1";
 private final Path root;private final Object rootKey;private final Thread game;private final CorrectedOriginScope scope;private final String runtime;private final SecretKey prepared,generation,reservation,engagement,worker;
 private record Ack(Long due){}
 private static final class Pending{final String domain,id,slot;final long generation;final byte[] raw,tag;final AtomicBoolean queued=new AtomicBoolean();volatile Ack ack;volatile long attempts;boolean consumed;Pending(String domain,String id,String slot,long generation,byte[] raw,byte[] tag){this.domain=domain;this.id=id;this.slot=slot;this.generation=generation;this.raw=raw.clone();this.tag=tag.clone();}}
 private final Map<String,Pending> pending=new ConcurrentHashMap<>();private final ThreadPoolExecutor io=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(64),r->{var t=new Thread(r,"origins-corrected-ordinary-lifecycle-files");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());private volatile boolean closed;
 CorrectedOrdinaryLifecyclePort(boolean explicit,Path root,Thread game,CorrectedOriginScope scope,String runtime,SecretKey prepared,SecretKey generation,SecretKey reservation,SecretKey engagement,SecretKey worker)throws Exception{
  if(!explicit||root==null||game==null||Thread.currentThread()==game||scope==null||!scope.exact()||!FiftyRegionalAdmission.digest(runtime)||!root.isAbsolute()||!root.equals(root.normalize())||!root.equals(root.toRealPath())||!ModeCaptureSpawnProof.distinct(prepared,generation,reservation,engagement,worker))throw new IllegalArgumentException("exact independent native lifecycle source");
  this.root=root;this.game=game;this.scope=scope;this.runtime=runtime;this.prepared=prepared;this.generation=generation;this.reservation=reservation;this.engagement=engagement;this.worker=worker;rootKey=attrs(root).fileKey();if(!current())throw new IllegalArgumentException("actual private lifecycle directory");
 }
 boolean matches(Thread game,String runtime,CorrectedOriginScope sc,String pp,String gp,String rp,String ep,String... other){try{return !closed&&this.game==game&&this.runtime.equals(runtime)&&scope.equals(sc)&&pin(prepared).equals(pp)&&pin(generation).equals(gp)&&pin(reservation).equals(rp)&&pin(engagement).equals(ep)&&!List.of(other).contains(pin(worker));}catch(Exception denied){return false;}}
 private static String pin(SecretKey k)throws Exception{return ModeCaptureSpawnProof.serial(k.getEncoded());}
 private static PosixFileAttributes attrs(Path p)throws Exception{return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
 private boolean current()throws Exception{var a=attrs(root);return rootKey!=null&&rootKey.equals(a.fileKey())&&a.isDirectory()&&a.permissions().equals(PosixFilePermissions.fromString("rwx------"))&&root.equals(root.toRealPath());}
 private static byte[] wire(JsonElement x){return CorrectedCaptureBallFingerprint.canonical(x).getBytes(StandardCharsets.US_ASCII);}
 private static String key(String prefix,String id)throws Exception{return ModeCaptureSpawnProof.serial((prefix+id).getBytes(StandardCharsets.US_ASCII));}
 private boolean observe(String domain,byte[] raw,byte[] tag,SecretKey source){
  try{
   if(Thread.currentThread()!=game||closed||raw.length<1||raw.length>3500||!ModeCaptureSpawnProof.authentic(source,raw,tag))return false;
   var j=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(j.size()!=2||!domain.equals(j.get(0).getAsString())||!Arrays.equals(raw,wire(j)))return false;
   var b=j.get(1).getAsJsonObject();if(!b.getAsJsonObject("scope").equals(new Gson().toJsonTree(scope.fields())))return false;
   String slot=b.get("slot").getAsString(),id=ModeCaptureSpawnProof.serial(raw);long gen=b.get("generation").getAsLong();if(gen<1||!slot.matches("[a-z0-9-]+/bed-01"))return false;
   var old=pending.get(id);if(old!=null)return Arrays.equals(old.raw,raw)&&Arrays.equals(old.tag,tag)&&old.domain.equals(domain);
   if(pending.size()>=2048)return false;var p=new Pending(domain,id,slot,gen,raw,tag);if(pending.putIfAbsent(id,p)!=null)return false;submit(p);return true;
  }catch(Exception|LinkageError denied){return false;}
 }
 boolean observe(CorrectedOrdinarySpawnHost.Prepared p){try{return p!=null&&observe(CorrectedOrdinarySpawnHost.PREPARED,p.payload(),p.seal(prepared),prepared);}catch(Exception denied){return false;}}
 boolean observe(CorrectedOrdinarySpawnHost.Bound b){try{return b!=null&&observe(CorrectedOrdinarySpawnHost.GEN,b.payload(),b.seal(generation),generation);}catch(Exception denied){return false;}}
 boolean observe(CorrectedOrdinaryFirstEngagementHost.Claim c){try{return c!=null&&observe(CorrectedOrdinaryFirstEngagementHost.RESERVE,c.payload(),c.seal(reservation),reservation);}catch(Exception denied){return false;}}
 boolean observe(CorrectedOrdinaryFirstEngagementHost.Engagement e){try{return e!=null&&observe(CorrectedOrdinaryFirstEngagementHost.ENG,e.payload(),e.seal(engagement),engagement);}catch(Exception denied){return false;}}
 boolean observe(CorrectedOrdinaryFirstEngagementHost.Release r){try{return r!=null&&observe(CorrectedOrdinaryFirstEngagementHost.RELEASE,r.payload(),r.seal(reservation),reservation);}catch(Exception denied){return false;}}
 private void submit(Pending p){if(closed||p.ack!=null||!p.queued.compareAndSet(false,true))return;p.attempts++;try{io.execute(()->{try{if(!closed)p.ack=exchange(p);}catch(Exception|LinkageError denied){}finally{p.queued.set(false);}});}catch(RejectedExecutionException denied){p.queued.set(false);}}
 void pump(){if(Thread.currentThread()!=game||closed)return;int n=0;for(var p:pending.values().stream().filter(v->v.ack==null&&!v.queued.get()).sorted(Comparator.comparingLong((Pending v)->v.attempts).thenComparing(v->v.id)).toList())if(n++<40)submit(p);}
 private Ack exchange(Pending p)throws Exception{
  if(Thread.currentThread()==game||closed||!current())return null;
  var b=new JsonObject();b.addProperty("domain",p.domain);b.addProperty("raw",HexFormat.of().formatHex(p.raw));b.addProperty("tag",HexFormat.of().formatHex(p.tag));b.addProperty("runtimeSha",runtime);var f=new JsonArray();f.add(FILE);f.add(b);
  RenewableNativeReceiptSpool.publishModeV2Exact(root,key("origins-ordinary-lifecycle/",p.id),wire(f));
  Path dst=root.resolve(key("origins-ordinary-lifecycle-ack/",p.id)+".receipt");if(!Files.exists(dst,LinkOption.NOFOLLOW_LINKS)||!current())return null;
  var a=attrs(dst);if(!a.isRegularFile()||!a.owner().equals(attrs(root).owner())||!a.permissions().equals(PosixFilePermissions.fromString("rw-------"))||a.size()<1||a.size()>8192||!Integer.valueOf(1).equals(Files.getAttribute(dst,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  byte[] bytes;try(var reader=Files.newByteChannel(dst,Set.of(StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS))){var data=java.nio.ByteBuffer.allocate((int)a.size()+1);while(data.hasRemaining()&&reader.read(data)!=-1){}if(data.position()!=a.size())return null;bytes=Arrays.copyOf(data.array(),data.position());}
  var a2=attrs(dst);if(!Objects.equals(a.fileKey(),a2.fileKey())||a2.size()!=a.size()||!a.lastModifiedTime().equals(a2.lastModifiedTime())||!current())return null;
  var wrap=JsonParser.parseString(new String(bytes,StandardCharsets.US_ASCII)).getAsJsonObject();if(!wrap.keySet().equals(Set.of("raw","tag"))||!Arrays.equals(bytes,wire(wrap)))return null;
  byte[] r=HexFormat.of().parseHex(wrap.get("raw").getAsString()),tag=HexFormat.of().parseHex(wrap.get("tag").getAsString());if(!ModeCaptureSpawnProof.authentic(worker,r,tag))return null;
  var j=JsonParser.parseString(new String(r,StandardCharsets.US_ASCII)).getAsJsonArray();if(j.size()!=2||!ACK.equals(j.get(0).getAsString())||!Arrays.equals(r,wire(j)))return null;
  var v=j.get(1).getAsJsonObject();if(!v.keySet().equals(Set.of("scope","slot","generation","domain","sourceSha","due"))||!v.getAsJsonObject("scope").equals(new Gson().toJsonTree(scope.fields()))||!p.slot.equals(v.get("slot").getAsString())||!Long.toString(p.generation).equals(v.get("generation").getAsString())||!p.domain.equals(v.get("domain").getAsString())||!p.id.equals(v.get("sourceSha").getAsString()))return null;
  var d=v.get("due");if(p.domain.equals(CorrectedOrdinarySpawnHost.PREPARED)){if(!d.isJsonPrimitive()||!d.getAsJsonPrimitive().isNumber())return null;long due=d.getAsLong();if(due<0||!Long.toString(due).equals(d.getAsString()))return null;return new Ack(due);}return d.isJsonNull()?new Ack(null):null;
 }
 private Pending exact(byte[] raw,String domain){try{if(Thread.currentThread()!=game||closed)return null;var p=pending.get(ModeCaptureSpawnProof.serial(raw));return p!=null&&p.ack!=null&&p.domain.equals(domain)&&Arrays.equals(p.raw,raw)?p:null;}catch(Exception denied){return null;}}
 boolean prepared(CorrectedOrdinarySpawnHost.Prepared p,long now,boolean begin){var x=p==null?null:exact(p.payload(),CorrectedOrdinarySpawnHost.PREPARED);if(x==null||x.consumed||x.ack.due()==null||x.ack.due()!=now||now<p.tick()+2||now>p.tick()+40)return false;if(begin)x.consumed=true;return true;}
 boolean bound(CorrectedOrdinarySpawnHost.Bound b){return b!=null&&exact(b.payload(),CorrectedOrdinarySpawnHost.GEN)!=null;}
 boolean reservation(CorrectedOrdinaryFirstEngagementHost.Claim c){return c!=null&&exact(c.payload(),CorrectedOrdinaryFirstEngagementHost.RESERVE)!=null;}
 boolean engagement(CorrectedOrdinaryFirstEngagementHost.Engagement e){return e!=null&&exact(e.payload(),CorrectedOrdinaryFirstEngagementHost.ENG)!=null;}
 boolean release(CorrectedOrdinaryFirstEngagementHost.Release r){return r!=null&&exact(r.payload(),CorrectedOrdinaryFirstEngagementHost.RELEASE)!=null;}
 void forget(CorrectedOrdinarySpawnHost.Bound b){if(Thread.currentThread()!=game||b==null)return;pending.entrySet().removeIf(e->e.getValue().slot.equals(b.prepared().slot())&&e.getValue().generation==b.prepared().generation());}
 @Override public void close(){if(Thread.currentThread()!=game)throw new IllegalStateException("native thread");closed=true;pending.clear();io.shutdown();}
}
