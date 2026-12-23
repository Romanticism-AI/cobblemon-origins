package origins.workshop;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.channels.FileChannel;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicReference;
import javax.crypto.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.*;
import origins.nativeproof.CorrectedWoodlandRuntimeComposition;
/** Explicit approved marker seat -> actual absence observation -> independently
 * durable claim -> one native insertion -> actual entity-region save proof. */
final class CorrectedProfessionMarkerRuntime implements CorrectedResourceMarkerHost.Host,CorrectedResourceMarkerSave.Host{
 static final String EVENT="origins/corrected-profession-marker-event/1";
 private record Frozen(CorrectedResourceMarkerSave.Ticket ticket,CorrectedResourceMarkerHost.Seat seat,long tick){}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final UUID boot;private final CorrectedProfessionAdmissionCache cache;private final SecretKey events;private final byte[] save;private final Thread nativeThread;private final Executor executor;private final Path root,worldDir;private final Object rootKey;
 private final Set<UUID> absent=ConcurrentHashMap.newKeySet(),absencePending=ConcurrentHashMap.newKeySet(),attempted=new HashSet<>();private final Map<UUID,Long> inserted=new HashMap<>();private final Map<UUID,CorrectedProfessionAdmissionCache.Marker> claimed=new HashMap<>();private final AtomicReference<Frozen> frozen=new AtomicReference<>();private final java.util.concurrent.atomic.AtomicBoolean refresh=new java.util.concurrent.atomic.AtomicBoolean();
 private long last=-1;
 CorrectedProfessionMarkerRuntime(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,UUID boot,CorrectedProfessionAdmissionCache c,SecretKey events,SecretKey save,Thread nativeThread,Executor executor,Path root,Object rootKey){
  if(s==null||w==null||f==null||boot==null||c==null||events==null||save==null||nativeThread!=Thread.currentThread()||executor==null||root==null||rootKey==null||!f.accepts(s,f.scope()))throw new IllegalArgumentException("exact marker runtime source");
  server=s;world=w;fence=f;this.boot=boot;cache=c;this.events=events;this.save=save.getEncoded().clone();this.nativeThread=nativeThread;this.executor=executor;this.root=root;this.rootKey=rootKey;worldDir=s.method_27050(class_5218.field_24182).toAbsolutePath().normalize().getParent();
 }
 private CorrectedProfessionAdmissionCache.Marker current(CorrectedResourceMarkerHost.Seat seat){
  if(seat==null||Thread.currentThread()!=nativeThread)return null;var r=cache.marker(seat.marker(),world.method_8510());return r!=null&&r.seat().equals(seat)?r:null;
 }
 @Override public boolean exactAuthorizedSource(MinecraftServer s,class_3218 w,CorrectedResourceMarkerHost.Seat seat){var r=current(seat);return s==server&&w==world&&fence.accepts(s,fence.scope())&&r!=null&&Set.of("STARTED","DURABLE").contains(r.phase());}
 @Override public boolean claimNativeInsertion(CorrectedResourceMarkerHost.Seat seat){
  var r=current(seat);if(r==null||!"STARTED".equals(r.phase())||r.started()==null||r.started()>world.method_8510()||world.method_8510()>seat.expires()||!absent.contains(seat.marker())||frozen.get()!=null||!attempted.add(seat.marker()))return false;
  claimed.put(seat.marker(),r);return true;
 }
 @Override public String durableMarkerProof(CorrectedResourceMarkerHost.Seat seat){var r=current(seat);return r!=null&&"DURABLE".equals(r.phase())?r.proof():null;}
 @Override public void observedInserted(CorrectedResourceMarkerHost.Seat seat){if(Thread.currentThread()==nativeThread&&attempted.contains(seat.marker()))inserted.putIfAbsent(seat.marker(),world.method_8510());}
 @Override public void quarantine(CorrectedResourceMarkerHost.Seat seat){
  var r=claimed.get(seat.marker());if(r==null)r=current(seat);if(r!=null)submit(r,"QUARANTINE",world.method_8510(),null,null);
 }
 @Override public boolean exactObservedInsertionStillFrozen(class_3218 w,CorrectedResourceMarkerHost.Seat seat,long tick,class_8150 entity){return Thread.currentThread()==nativeThread&&w==world&&attempted.contains(seat.marker())&&Objects.equals(inserted.get(seat.marker()),tick)&&entity!=null&&world.method_14190(seat.marker())==entity&&entity.method_5805()&&current(seat)!=null&&"STARTED".equals(current(seat).phase());}
 @Override public Path exactEntityDirectory(class_3218 w){return w==world&&Thread.currentThread()==nativeThread?worldDir.resolve("entities"):null;}
 @Override public boolean stillFrozen(CorrectedResourceMarkerSave.Ticket t){var f=frozen.get();return f!=null&&f.ticket()==t;}
 private byte[] event(CorrectedProfessionAdmissionCache.Marker r,String phase,long tick,byte[] proof,byte[] proofTag){
  var b=new JsonObject();var sc=fence.scope();var x=new JsonObject();x.addProperty("stage",sc.stage());x.addProperty("geometry",sc.geometry());x.addProperty("packset",sc.packset());x.addProperty("world",sc.world().toString());x.addProperty("deployment",sc.deployment().toString());x.addProperty("runtime",sc.runtime());b.add("scope",x);b.addProperty("boot",boot.toString());b.addProperty("phase",phase);b.add("seat",JsonParser.parseString(new String(r.seat().canonical(),StandardCharsets.US_ASCII)));b.addProperty("seatTag",HexFormat.of().formatHex(r.tag()));b.addProperty("observed",tick);b.addProperty("proof",proof==null?null:HexFormat.of().formatHex(proof));b.addProperty("proofTag",proofTag==null?null:HexFormat.of().formatHex(proofTag));var a=new JsonArray();a.add(EVENT);a.add(b);return CorrectedFrostironCommercialReceipt.canonical(a);
 }
 private boolean write(byte[] raw){
  if(Thread.currentThread()==nativeThread)return false;Path tmp=null;
  try{if(root.startsWith(worldDir.toRealPath())||!Objects.equals(rootKey,CorrectedProfessionNativeTransport.readPrivateRoot(root)))return false;var mac=Mac.getInstance("HmacSHA256");mac.init(events);var env=new JsonObject();env.addProperty("raw",HexFormat.of().formatHex(raw));env.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));byte[] bytes=CorrectedFrostironCommercialReceipt.canonical(env);Path file=root.resolve(FinalPhysicalStageScope.digest(raw)+".marker-event");
   if(Files.exists(file,LinkOption.NOFOLLOW_LINKS)){var a=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);return a.isRegularFile()&&a.size()==bytes.length&&Files.getPosixFilePermissions(file,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rw-------"))&&Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS))&&MessageDigest.isEqual(bytes,Files.readAllBytes(file));}
   tmp=Files.createTempFile(root,".marker-event-",".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));try(var ch=FileChannel.open(tmp,StandardOpenOption.WRITE)){var b=java.nio.ByteBuffer.wrap(bytes);while(b.hasRemaining())ch.write(b);ch.force(true);}
   if(!Objects.equals(rootKey,CorrectedProfessionNativeTransport.readPrivateRoot(root)))return false;Files.createLink(file,tmp);Files.delete(tmp);tmp=null;try(var dir=FileChannel.open(root,StandardOpenOption.READ)){dir.force(true);}return true;
  }catch(Exception|LinkageError denied){return false;}finally{if(tmp!=null)try{Files.deleteIfExists(tmp);}catch(Exception ignored){}}
 }
 private boolean submit(CorrectedProfessionAdmissionCache.Marker row,String phase,long tick,byte[] proof,byte[] seal){
  byte[] raw=event(row,phase,tick,proof,seal);try{executor.execute(()->write(raw));return true;}catch(RejectedExecutionException denied){return false;}
 }
 boolean refreshOffThread(){return Thread.currentThread()!=nativeThread&&cache.refresh(root.resolve("profession-admission.cache"),worldDir);}
 void tick(CorrectedWoodlandRuntimeComposition.Token token,CorrectedResourceMarkerHost host){
  if(Thread.currentThread()!=nativeThread||token==null||!token.current(server,fence.scope())||host==null)return;long now=world.method_8510();
  if(last<0||now>=last&&now-last>=3){if(refresh.compareAndSet(false,true)){last=now;try{executor.execute(()->{try{refreshOffThread();}finally{refresh.set(false);}});}catch(RejectedExecutionException denied){refresh.set(false);}}}
  var view=cache.current(now);if(view==null||frozen.get()!=null)return;
  for(var r:view.markers().values().stream().sorted(Comparator.comparing(x->x.seat().kind()+":"+x.seat().site())).toList()){
   var s=r.seat();var shape=CorrectedResourceMarkerHost.shape(s.kind(),s.site());if(shape==null||now<s.issued()||now>s.expires())continue;
   if("AUTHORIZED".equals(r.phase())&&!absent.contains(s.marker())&&!absencePending.contains(s.marker())&&world.method_8398().method_12123(shape.cx(),shape.cz())&&world.method_37116(new class_1923(shape.cx(),shape.cz()).method_8324())&&CorrectedResourceMarkerHost.physical(world,s)&&world.method_14190(s.marker())==null&&CorrectedResourceMarkerHost.atSite(world,shape).isEmpty()){
    if(absencePending.add(s.marker())){byte[] raw=event(r,"ABSENT",now,null,null);try{executor.execute(()->{try{if(write(raw))absent.add(s.marker());}finally{absencePending.remove(s.marker());}});}catch(RuntimeException denied){absencePending.remove(s.marker());}}return;
   }
   if("STARTED".equals(r.phase())&&absent.contains(s.marker())&&!attempted.contains(s.marker())){
    if(!world.method_8398().method_12123(shape.cx(),shape.cz())||!world.method_37116(new class_1923(shape.cx(),shape.cz()).method_8324())||!CorrectedResourceMarkerHost.physical(world,s))continue;
    var entity=host.insertOnce(world,s,r.tag());if(entity==null)return;
    Long insertedAt=inserted.get(s.marker());if(insertedAt==null){quarantine(s);return;}var ticket=CorrectedResourceMarkerSave.flush(host,this,world,s,r.tag(),insertedAt,entity);if(ticket==null){quarantine(s);return;}
    var hold=new Frozen(ticket,s,insertedAt);if(!frozen.compareAndSet(null,hold)){quarantine(s);return;}
    try{executor.execute(()->{try{var proof=CorrectedResourceMarkerSave.readback(ticket,this);if(proof==null||!write(event(r,"SAVED",insertedAt,proof.canonical(),proof.seal(save))))write(event(r,"QUARANTINE",insertedAt,null,null));}catch(Exception|LinkageError denied){write(event(r,"QUARANTINE",insertedAt,null,null));}finally{frozen.compareAndSet(hold,null);}});}catch(RuntimeException rejected){frozen.compareAndSet(hold,null);quarantine(s);}return;
   }
  }
 }
}
