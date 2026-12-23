package origins.huntxp;
import com.google.gson.*;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicReference;
import javax.crypto.*;
import javax.crypto.spec.SecretKeySpec;
import origins.nativeproof.CorrectedOriginScope;
import origins.qa.lifecycle.CorrectedOwnerPermit;

/** Private off-native-thread file mailbox for real selected progression.
 * Bounded last-frame cache; read errors never become a successful response. */
public final class CorrectedProgressionMailbox implements AutoCloseable{
 static final String CONTROL="ORIGINS-CORRECTED-PROGRESSION-WORKER-CONTROL-V1";
 record Control(byte[] marker,byte[] raw,byte[] tag,CorrectedOwnerPermit.Permit permit){Control{marker=marker.clone();raw=raw.clone();tag=tag.clone();}public byte[] marker(){return marker.clone();}public byte[] raw(){return raw.clone();}public byte[] tag(){return tag.clone();}}
 private record Frame(long seq,long issued,long expires,List<Control> rows,Set<UUID> demand){}
 private static final Set<PosixFilePermission> DIR=PosixFilePermissions.fromString("rwx------"),FILE=PosixFilePermissions.fromString("rw-------");
 private final Path root;private final Object dirKey;private final UserPrincipal user;private final Thread nativeThread;private final CorrectedOriginScope scope;private final UUID boot;private final byte[] ingress,control;private final SecretKey common;
 private volatile boolean dead;private volatile long tick=-1;
 private final AtomicReference<Frame> latest=new AtomicReference<>();
 private final ScheduledThreadPoolExecutor reader=new ScheduledThreadPoolExecutor(1,r->{var t=new Thread(r,"origins-progression-control");t.setDaemon(true);return t;});
 private final ThreadPoolExecutor io=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(128),r->{var t=new Thread(r,"origins-progression-ingress");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
 public CorrectedProgressionMailbox(boolean explicit,Path path,Path actualWorld,Thread nativeThread,CorrectedOriginScope scope,UUID boot,byte[] ingress,byte[] control,SecretKey common)throws Exception{
  if(!explicit||nativeThread==null||Thread.currentThread()==nativeThread||scope==null||!scope.exact()||boot==null||boot.equals(new UUID(0,0))||Set.of(scope.world(),scope.deployment()).contains(boot)||common==null||!"HmacSHA256".equals(common.getAlgorithm())||!CorrectedProgressionProfileSource.distinct(ingress,control,common.getEncoded()))throw new IllegalArgumentException("distinct explicit progression mailbox");
  root=path.toAbsolutePath().normalize();if(!root.equals(root.toRealPath())||root.startsWith(actualWorld.toRealPath())||!Files.getPosixFilePermissions(root,LinkOption.NOFOLLOW_LINKS).equals(DIR))throw new IllegalArgumentException("exact private external progression root");
  var a=Files.readAttributes(root,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);dirKey=a.fileKey();user=a.owner();if(!a.isDirectory()||dirKey==null)throw new IllegalArgumentException("unbound progression directory");
  this.nativeThread=nativeThread;this.scope=scope;this.boot=boot;this.ingress=ingress.clone();this.control=control.clone();this.common=common;
  reader.scheduleWithFixedDelay(this::refresh,0,50,TimeUnit.MILLISECONDS);
 }
 boolean exact(CorrectedOriginScope s,UUID b){return !dead&&scope.equals(s)&&boot.equals(b);}
 private boolean dir()throws Exception{var a=Files.readAttributes(root,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);return a.isDirectory()&&dirKey.equals(a.fileKey())&&user.equals(a.owner())&&DIR.equals(a.permissions())&&root.equals(root.toRealPath());}
 private byte[] read(Path p,int max)throws Exception{
  if(Thread.currentThread()==nativeThread||!dir()||!p.getParent().equals(root)||!p.equals(p.toRealPath()))throw new IllegalStateException("not exact private progression file");
  var a=Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!a.isRegularFile()||!user.equals(a.owner())||!FILE.equals(a.permissions())||a.fileKey()==null||a.size()<1||a.size()>max||!Integer.valueOf(1).equals(Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))throw new IllegalArgumentException("foreign progression file");
  byte[] b;try(var s=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)){b=s.readNBytes(max+1);}var z=Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(b.length!=a.size()||a.size()!=z.size()||!a.fileKey().equals(z.fileKey())||!a.lastModifiedTime().equals(z.lastModifiedTime())||!dir())throw new IllegalStateException("unstable progression read");return b;
 }
 private static byte[] canonical(Object v){return new GsonBuilder().serializeNulls().disableHtmlEscaping().create().toJson(v).getBytes(StandardCharsets.US_ASCII);}
 private static JsonElement sorted(JsonElement x){if(x.isJsonObject()){var a=new JsonObject();var o=new TreeMap<String,JsonElement>();x.getAsJsonObject().entrySet().forEach(e->o.put(e.getKey(),sorted(e.getValue())));o.forEach(a::add);return a;}if(x.isJsonArray()){var a=new JsonArray();x.getAsJsonArray().forEach(v->a.add(sorted(v)));return a;}return x;}
 private static String str(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isString())throw new IllegalArgumentException(k);return v.getAsString();}
 private static long num(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isNumber()||!v.toString().matches("0|[1-9][0-9]*"))throw new IllegalArgumentException(k);return Long.parseLong(v.toString());}
 private static byte[] hex(JsonObject o,String k,int max){String s=str(o,k);if(s.length()<2||s.length()>max*2||s.length()%2!=0||!s.matches("[0-9a-f]+"))throw new IllegalArgumentException(k);return HexFormat.of().parseHex(s);}
 private boolean inScope(CorrectedOwnerPermit.Plan p){return p!=null&&Set.of("DUNGEON_REWARD","XP").contains(p.lane())&&scope.world().equals(p.world())&&scope.deployment().equals(p.deployment())&&scope.stage().equals(p.stage())&&scope.archive().equals(p.geometry())&&scope.packset().equals(p.packset());}
 private Frame decode(byte[] bytes)throws Exception{
  var envelope=JsonParser.parseString(new String(bytes,StandardCharsets.US_ASCII)).getAsJsonObject();if(!envelope.keySet().equals(Set.of("raw","tag"))||!Arrays.equals(bytes,canonical(sorted(envelope))))throw new IllegalArgumentException("invalid progression control envelope");
  byte[] raw=hex(envelope,"raw",250000),tag=hex(envelope,"tag",32);var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(control,"HmacSHA256"));if(tag.length!=32||!java.security.MessageDigest.isEqual(mac.doFinal(raw),tag))throw new IllegalArgumentException("foreign progression control signature");
  var a=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(a.size()!=2||!CONTROL.equals(a.get(0).getAsString())||!Arrays.equals(raw,canonical(sorted(a))))throw new IllegalArgumentException("noncanonical control");
  var o=a.get(1).getAsJsonObject();if(!o.keySet().equals(Set.of("scope","boot","sequence","issued","expires","rows","demand"))||!boot.toString().equals(str(o,"boot"))||!new Gson().toJsonTree(scope.fields()).equals(o.get("scope")))throw new IllegalArgumentException("foreign progression control");
  long seq=num(o,"sequence"),issued=num(o,"issued"),expiry=num(o,"expires"),now=tick;if(seq<1||issued>now||expiry<now||expiry-issued!=10)throw new IllegalArgumentException("stale saved world control");
  var rows=new ArrayList<Control>();var ids=new HashSet<UUID>();
  for(var x:o.getAsJsonArray("rows")){var v=x.getAsJsonObject();if(!v.keySet().equals(Set.of("marker","permit"))||rows.size()>=100)throw new IllegalArgumentException("control roster");var p=v.getAsJsonObject("permit");if(!p.keySet().equals(Set.of("raw","tag")))throw new IllegalArgumentException("permit row");byte[] marker=hex(v,"marker",8192),r=hex(p,"raw",8192),t=hex(p,"tag",32);var q=CorrectedOwnerPermit.verify(r,t,common);if(q==null||!inScope(q.plan())||!ids.add(q.plan().nonce())||!DungeonRewardCommitWire.sha(marker).equals(q.plan().intent()))throw new IllegalArgumentException("wrong progression permit");rows.add(new Control(marker,r,t,q));}
  var demand=new HashSet<UUID>();for(var e:o.getAsJsonArray("demand")){if(!e.isJsonPrimitive()||!e.getAsJsonPrimitive().isString()||demand.size()>=50)throw new IllegalArgumentException("demand roster");var id=UUID.fromString(e.getAsString());if(!id.toString().equals(e.getAsString())||id.equals(new UUID(0,0))||!demand.add(id))throw new IllegalArgumentException("wrong demand identity");}
  return new Frame(seq,issued,expiry,List.copyOf(rows),Set.copyOf(demand));
 }
 private void refresh(){if(dead||tick<0)return;try{var f=decode(read(root.resolve("current.progression-control"),524288));var old=latest.get();if(old==null||f.seq()>old.seq()&&f.issued()>=old.issued())latest.set(f);}catch(Exception|LinkageError refused){/* expire naturally */}}
 List<Control> rows(long actual){if(dead||Thread.currentThread()!=nativeThread||actual<tick)return List.of();tick=actual;var f=latest.get();return f!=null&&f.issued()<=actual&&actual<=f.expires()?f.rows():List.of();}
 Set<UUID> demand(long actual){if(dead||Thread.currentThread()!=nativeThread||actual<tick)return Set.of();tick=actual;var f=latest.get();return f!=null&&f.issued()<=actual&&actual<=f.expires()?f.demand():Set.of();}
 private void write(Path path,byte[] bytes,boolean replace)throws Exception{
  if(dead||Thread.currentThread()==nativeThread||!dir())throw new IllegalStateException("closed progression mailbox");
  if(Files.exists(path,LinkOption.NOFOLLOW_LINKS)){var old=read(path,65536);if(!replace){if(!Arrays.equals(bytes,old))throw new IllegalStateException("changed immutable progression event");return;}if(Arrays.equals(bytes,old))return;}
  Path p=Files.createTempFile(root,".progression-", ".tmp",PosixFilePermissions.asFileAttribute(FILE));try{try(var c=FileChannel.open(p,StandardOpenOption.WRITE)){var b=ByteBuffer.wrap(bytes);while(b.hasRemaining())c.write(b);c.force(true);}if(!dir())throw new IllegalStateException("changed progression mailbox");if(replace)Files.move(p,path,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);else Files.move(p,path,StandardCopyOption.ATOMIC_MOVE);try(var d=FileChannel.open(root,StandardOpenOption.READ)){d.force(true);}}finally{Files.deleteIfExists(p);}
 }
 private boolean enqueue(Path path,DungeonRewardCommitWire.Wire w,boolean replace){
  if(dead||w==null)return false;byte[] body=canonical(new TreeMap<>(Map.of("raw",HexFormat.of().formatHex(w.raw()),"tag",w.mac())));try{io.execute(()->{try{write(path,body,replace);}catch(Exception|LinkageError ignored){}});return true;}catch(RejectedExecutionException denied){return false;}
 }
 boolean profile(CorrectedProgressionProfileSource.Frame f){if(Thread.currentThread()!=nativeThread)return false;try{return enqueue(root.resolve(f.owner()+".progression-profile"),CorrectedProgressionWire.frame(scope,boot,f,ingress),true);}catch(Exception|LinkageError refused){return false;}}
 boolean acknowledge(Control row,long now,boolean expired){if(Thread.currentThread()!=nativeThread||row==null||!"RESERVED".equals(row.permit().phase()))return false;try{var w=CorrectedProgressionWire.freeze(scope,boot,row.permit().plan(),now,row.raw(),row.tag(),expired,ingress);return enqueue(root.resolve(row.permit().plan().nonce()+".progression-ack"),w,true);}catch(Exception|LinkageError refused){return false;}}
 boolean receipt(byte[] raw,String tag){try{
  if(dead||Thread.currentThread()==nativeThread||raw==null||tag==null||!tag.matches("[0-9a-f]{64}"))return false;
  var p=root.resolve(DungeonRewardCommitWire.sha(raw)+".progression-in");write(p,canonical(new TreeMap<>(Map.of("raw",HexFormat.of().formatHex(raw),"tag",tag))),false);return true;
 }catch(Exception|LinkageError refused){return false;}}
 boolean distinctFrom(byte[]... keys){var s=new HashSet<String>();for(var k:new byte[][]{ingress,control,common.getEncoded()})s.add(HexFormat.of().formatHex(k));for(var k:keys)if(k==null||k.length!=32||Arrays.equals(k,new byte[32])||!s.add(HexFormat.of().formatHex(k)))return false;return true;}
 private boolean event(DungeonRewardCommitWire.Wire w)throws Exception{return w!=null&&enqueue(root.resolve(DungeonRewardCommitWire.sha(w.raw())+".progression-in"),w,false);}
 public void close(){dead=true;latest.set(null);reader.shutdownNow();io.shutdown();}
}
