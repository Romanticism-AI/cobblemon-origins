package origins.workshop;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.channels.FileChannel;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.Executor;
import java.util.concurrent.atomic.AtomicBoolean;
import javax.crypto.*;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.*;
import origins.nativeproof.CorrectedWoodlandRuntimeComposition;
/** Read-only actual saved world clock and current authenticated native roster;
 * immutable capture on the server thread, private durable publication only on
 * provided worker executor. This key grants no owner operation. */
final class CorrectedProfessionRuntimeClock{
 static final String DOMAIN="origins/corrected-profession-runtime-clock/1";
 record Actor(UUID owner,UUID session){}
 private record Snapshot(long tick,List<Actor> actors){}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final UUID boot;private final SecretKey key;private final Path root,worldRoot;private final Object rootKey;private final Thread nativeThread;private final Executor executor;private final AtomicBoolean pending=new AtomicBoolean();
 private long last=-1;
 CorrectedProfessionRuntimeClock(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,UUID boot,SecretKey key,Path root,Object rootKey,Executor executor){
  if(s==null||w==null||f==null||!s.method_18854()||w.method_8503()!=s||!f.accepts(s,f.scope())||boot==null||boot.equals(new UUID(0,0))||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32])||root==null||!root.isAbsolute()||rootKey==null||executor==null)throw new IllegalArgumentException("exact actual profession runtime clock");
  server=s;world=w;fence=f;this.boot=boot;this.key=key;this.root=root;worldRoot=s.method_27050(net.minecraft.class_5218.field_24182).toAbsolutePath().normalize().getParent();this.rootKey=rootKey;this.executor=executor;nativeThread=Thread.currentThread();
 }
 private JsonObject scope(){
  var s=fence.scope();var o=new JsonObject();o.addProperty("stage",s.stage());o.addProperty("geometry",s.geometry());o.addProperty("packset",s.packset());o.addProperty("world",s.world().toString());o.addProperty("deployment",s.deployment().toString());o.addProperty("runtime",s.runtime());return o;
 }
 boolean bootstrap(origins.nativeproof.Woodland43NativeDeploymentPrerequisite.Permit permit,origins.nativeproof.Full43NativeInventory.Witness files,origins.nativeproof.Full43RuntimeCodeWitness.Witness code){
  if(Thread.currentThread()!=nativeThread||server.method_3788()!=0||permit==null||files==null||code==null||!permit.boot().equals(boot)||!code.matches(permit)||!code.matchesActualClassOrigin(getClass())||!fence.accepts(server,fence.scope())||origins.nativeproof.Full43NativeInventory.observeWoodlandLoadedReadOnly(server,world,files,permit)==null||!pending.compareAndSet(false,true))return false;
  try{var snap=new Snapshot(world.method_8510(),List.of());executor.execute(()->{try{publish(snap);}finally{pending.set(false);}});return true;}catch(RuntimeException rejected){pending.set(false);return false;}
 }
 void tick(CorrectedWoodlandRuntimeComposition.Token active){
  if(Thread.currentThread()!=nativeThread||active==null||!active.current(server,fence.scope())||!fence.accepts(server,fence.scope()))return;long t=world.method_8510();if(t<0||t>Long.MAX_VALUE-80||last>=0&&t>=last&&t-last<3||!pending.compareAndSet(false,true))return;
  try{
   var actors=new ArrayList<Actor>();var ids=new HashSet<UUID>();ids.add(fence.scope().world());ids.add(fence.scope().deployment());ids.add(boot);
   for(var p:List.copyOf(server.method_3760().method_14571())){if(!CorrectedLiveOwnerFenceHost.authenticatedNative(server,world,p))continue;
    UUID owner=p.method_5667(),session=p.method_45163().comp_1085();if(owner==null||session==null||owner.equals(new UUID(0,0))||session.equals(new UUID(0,0))||!ids.add(owner)||!ids.add(session)||actors.size()>=64){pending.set(false);return;}actors.add(new Actor(owner,session));}
   actors.sort(Comparator.comparing(a->a.owner.toString()));var snap=new Snapshot(t,List.copyOf(actors));last=t;executor.execute(()->{try{if(active.active())publish(snap);}finally{pending.set(false);}});
  }catch(RuntimeException|LinkageError denied){pending.set(false);}
 }
 static byte[] canonicalClock(JsonObject scope,UUID boot,long seq,long tick,List<Actor> actors){
  var b=new JsonObject();b.add("scope",scope.deepCopy());b.addProperty("boot",boot.toString());b.addProperty("sequence",seq);b.addProperty("observed",tick);var a=new JsonArray();for(var row:actors){var o=new JsonObject();o.addProperty("owner",row.owner.toString());o.addProperty("session",row.session.toString());a.add(o);}b.add("actors",a);var arr=new JsonArray();arr.add(DOMAIN);arr.add(b);return CorrectedFrostironCommercialReceipt.canonical(arr);
 }
 private byte[] mac(byte[] raw)throws Exception{var m=Mac.getInstance("HmacSHA256");m.init(key);return m.doFinal(raw);}
 private long prior(Path path,long tick)throws Exception{
  if(!Files.exists(path,LinkOption.NOFOLLOW_LINKS))return 0;
  var a=Files.readAttributes(path,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!a.isRegularFile()||a.fileKey()==null||!a.permissions().equals(PosixFilePermissions.fromString("rw-------"))||!Integer.valueOf(1).equals(Files.getAttribute(path,"unix:nlink",LinkOption.NOFOLLOW_LINKS))||a.size()<33||a.size()>32768||!Files.readAttributes(root,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS).owner().equals(a.owner()))throw new IllegalArgumentException("private exact clock mailbox");
  byte[] data;try(var in=Files.newInputStream(path,LinkOption.NOFOLLOW_LINKS)){data=in.readNBytes((int)a.size()+1);}
  var after=Files.readAttributes(path,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(data.length!=a.size()||!a.fileKey().equals(after.fileKey())||a.size()!=after.size()||!a.lastModifiedTime().equals(after.lastModifiedTime()))throw new IllegalArgumentException("changed clock mailbox");
  byte[] raw=Arrays.copyOfRange(data,32,data.length);if(!MessageDigest.isEqual(Arrays.copyOf(data,32),mac(raw)))throw new IllegalArgumentException("clock HMAC");
  var rows=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(rows.size()!=2||!DOMAIN.equals(rows.get(0).getAsString())||!Arrays.equals(raw,CorrectedFrostironCommercialReceipt.canonical(rows)))throw new IllegalArgumentException("clock exact schema");
  var b=rows.get(1).getAsJsonObject();long seq=CorrectedRecurringToolReceipt.l(b,"sequence"),observed=CorrectedRecurringToolReceipt.l(b,"observed");if(!b.keySet().equals(Set.of("scope","boot","sequence","observed","actors"))||!scope().equals(b.getAsJsonObject("scope"))||!boot.toString().equals(CorrectedRecurringToolReceipt.s(b,"boot"))||seq<1||seq==Long.MAX_VALUE||observed>tick)throw new IllegalArgumentException("clock changed boot/scope/sequence");
  return seq;
 }
 private boolean publish(Snapshot s){
  if(Thread.currentThread()==nativeThread)return false;Path tmp=null;
  try{
   if(root.startsWith(worldRoot.toRealPath())||!Objects.equals(rootKey,CorrectedProfessionNativeTransport.readPrivateRoot(root)))return false;Path p=root.resolve("profession-runtime.clock");long seq=prior(p,s.tick)+1;
   byte[] raw=canonicalClock(scope(),boot,seq,s.tick,s.actors),tag=mac(raw);
   tmp=Files.createTempFile(root,".profession-clock-",".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));try(var ch=FileChannel.open(tmp,StandardOpenOption.WRITE)){var bytes=java.nio.ByteBuffer.allocate(tag.length+raw.length).put(tag).put(raw).flip();while(bytes.hasRemaining())ch.write(bytes);ch.force(true);}
   if(!Objects.equals(rootKey,CorrectedProfessionNativeTransport.readPrivateRoot(root)))return false;Files.move(tmp,p,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);tmp=null;try(var dir=FileChannel.open(root,StandardOpenOption.READ)){dir.force(true);}return true;
  }catch(Exception|LinkageError refused){return false;}finally{if(tmp!=null)try{Files.deleteIfExists(tmp);}catch(Exception ignored){}}
 }
}
