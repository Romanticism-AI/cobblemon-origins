package origins.huntxp;
import com.google.gson.*;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.time.Instant;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicReference;
import javax.crypto.*;
import java.security.MessageDigest;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Boot-scoped off-thread private mailbox. Immutable HMAC native ingress
 * and independent signed worker frames; no native thread filesystem work. */
final class CorrectedTalentTransport implements CorrectedTalentHost.Transport {
 static final String IN="origins/corrected-talent-native-mailbox/1",OUT="origins/corrected-talent-worker-frame/2";
 private static final Gson GSON=new GsonBuilder().disableHtmlEscaping().create();
 private static final Set<PosixFilePermission> DIR=PosixFilePermissions.fromString("rwx------"),FILE=PosixFilePermissions.fromString("rw-------");
 private record Settled(UUID owner,String marker,String file,String receipt){}
 private record Frame(long sequence,long issued,long expires,Map<UUID,CorrectedNineTalentCombatProof.Signed> current,List<CorrectedTalentHost.Wire> permits,Map<UUID,Settled> settled,Map<UUID,byte[]> earned){}
 private final Path folder;private final Object dirKey;private final UserPrincipal user;private final CorrectedNativeOwnerFence.Scope scope;private final UUID boot;private final Thread nativeThread;private final SecretKey ingress,frameKey,common,proofKey;
 private final AtomicReference<Frame> frame=new AtomicReference<>();private final ScheduledThreadPoolExecutor poller=new ScheduledThreadPoolExecutor(1,r->{var t=new Thread(r,"origins-talent-mailbox-read");t.setDaemon(true);return t;});
 private final ThreadPoolExecutor io=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(128),r->{var t=new Thread(r,"origins-talent-mailbox-write");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
 private volatile boolean dead;private int written;
 CorrectedTalentTransport(Path folder,Path actualWorld,CorrectedNativeOwnerFence.Scope scope,UUID boot,Thread nativeThread,SecretKey ingress,SecretKey frameKey,SecretKey common,SecretKey proofKey)throws IOException{
  if(scope==null||!scope.valid()||boot==null||boot.equals(new UUID(0,0))||Set.of(scope.world(),scope.deployment()).contains(boot)||nativeThread==null||Thread.currentThread()==nativeThread)throw new IllegalArgumentException("independent private mailbox preparation");
  var keys=List.of(ingress,frameKey,common,proofKey);var pins=new HashSet<String>();for(var k:keys)if(!CorrectedNineTalentCombatProof.key(k)||!pins.add(HexFormat.of().formatHex(k.getEncoded())))throw new IllegalArgumentException("distinct talent mailbox keys");
  this.folder=folder.toAbsolutePath().normalize();if(!this.folder.equals(this.folder.toRealPath())||this.folder.startsWith(actualWorld.toRealPath())||!Files.isDirectory(this.folder,LinkOption.NOFOLLOW_LINKS)||!Files.getPosixFilePermissions(this.folder).equals(DIR))throw new IOException("exact private external talent mailbox");
  var a=Files.readAttributes(this.folder,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);dirKey=a.fileKey();user=a.owner();if(dirKey==null)throw new IOException("no mailbox inode");
  this.scope=scope;this.boot=boot;this.nativeThread=nativeThread;this.ingress=ingress;this.frameKey=frameKey;this.common=common;this.proofKey=proofKey;
  poller.scheduleWithFixedDelay(this::refresh,0,50,TimeUnit.MILLISECONDS);
 }
 private boolean sameDir()throws IOException{var a=Files.readAttributes(folder,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);return a.isDirectory()&&dirKey.equals(a.fileKey())&&user.equals(a.owner())&&a.permissions().equals(DIR)&&folder.equals(folder.toRealPath());}
 private byte[] read(Path p,int max)throws IOException{
  if(!sameDir()||!p.getParent().equals(folder)||!p.equals(p.toRealPath()))throw new IOException("foreign mailbox");
  var a=Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!a.isRegularFile()||!a.owner().equals(user)||!a.permissions().equals(FILE)||a.fileKey()==null||a.size()<1||a.size()>max||!Integer.valueOf(1).equals(Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))throw new IOException("foreign mailbox file");
  byte[] b;try(var r=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)){b=r.readNBytes(max+1);}var z=Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(b.length!=a.size()||!a.fileKey().equals(z.fileKey())||a.size()!=z.size()||!a.lastModifiedTime().equals(z.lastModifiedTime())||!sameDir())throw new IOException("unstable mailbox");return b;
 }
 static byte[] canonical(Object o){return GSON.toJson(o).getBytes(StandardCharsets.US_ASCII);}
 static byte[] mac(String domain,byte[] raw,SecretKey key)throws Exception{var m=Mac.getInstance("HmacSHA256");m.init(key);m.update((domain+"\0").getBytes(StandardCharsets.US_ASCII));return m.doFinal(raw);}
 static byte[] signed(String domain,byte[] raw,SecretKey key)throws Exception{var tag=mac(domain,raw,key);var out=Arrays.copyOf(tag,tag.length+raw.length);System.arraycopy(raw,0,out,tag.length,raw.length);return out;}
 private static Map<String,Object> scope(CorrectedNativeOwnerFence.Scope s){var m=new TreeMap<String,Object>();m.put("world",s.world().toString());m.put("deployment",s.deployment().toString());m.put("stage",s.stage());m.put("geometry",s.geometry());m.put("packset",s.packset());m.put("runtime",s.runtime());return m;}
 static Map<String,String> wire(byte[] raw,byte[] tag){if(raw==null||raw.length<1||raw.length>8192||tag==null||tag.length!=32)throw new IllegalArgumentException("bounded exact frame");return Map.of("raw",HexFormat.of().formatHex(raw),"tag",HexFormat.of().formatHex(tag));}
 static byte[] event(CorrectedNativeOwnerFence.Scope sc,UUID boot,String kind,Map<String,Object> body){var m=new TreeMap<String,Object>();m.put("schema",IN);m.put("scope",scope(sc));m.put("boot",boot.toString());m.put("kind",kind);m.put("body",new TreeMap<>(body));return canonical(m);}
 private void immutable(byte[] raw)throws Exception{
  if(dead||!sameDir())throw new IOException("mailbox closed");
  if(written++%64==0)try(var items=Files.list(folder)){if(items.filter(p->p.getFileName().toString().endsWith(".talent-in")).limit(2049).count()>2048)throw new IOException("talent ingress backlog");}
  Path p=folder.resolve(CorrectedNineTalentBudget.sha(raw)+".talent-in");if(Files.exists(p,LinkOption.NOFOLLOW_LINKS)){if(!Arrays.equals(raw,read(p,49152)))throw new IOException("replay clobber");return;}
  var q=Files.createTempFile(folder,".talent-",".tmp",PosixFilePermissions.asFileAttribute(FILE));try{
   try(var out=FileChannel.open(q,StandardOpenOption.WRITE)){var b=ByteBuffer.wrap(raw);while(b.hasRemaining())out.write(b);out.force(true);}
   Files.move(q,p);try(var dir=FileChannel.open(folder,StandardOpenOption.READ)){dir.force(true);}
  }finally{Files.deleteIfExists(q);}
 }
 private boolean enqueue(String kind,Map<String,Object> body){if(dead)return false;try{
  byte[] raw=event(scope,boot,kind,body);io.execute(()->{try{immutable(signed(IN,raw,ingress));}catch(Exception|LinkageError failure){dead=true;frame.set(null);}});return true;
 }catch(RuntimeException refused){return false;}}
 boolean earnedCandidate(byte[] raw){return Thread.currentThread()==nativeThread&&raw!=null&&raw.length>0&&raw.length<=8192&&enqueue("EARNED_CANDIDATE",Map.of("profile",HexFormat.of().formatHex(raw)));}
 byte[] earned(UUID owner){var f=currentFrame();if(Thread.currentThread()!=nativeThread||f==null)return null;var b=f.earned().get(owner);return b==null?null:b.clone();}
 public boolean profile(byte[] profile,byte[] seal,String marker){return Thread.currentThread()==nativeThread&&("none".equals(marker)||CorrectedNineTalentBudget.hash(marker))&&enqueue("PROFILE",Map.of("profile",new TreeMap<>(wire(profile,seal)),"marker",marker));}
 public boolean intent(byte[] marker,byte[] profile,byte[] seal){return Thread.currentThread()==nativeThread&&marker!=null&&marker.length<=8192&&enqueue("INTENT",Map.of("marker",HexFormat.of().formatHex(marker),"profile",new TreeMap<>(wire(profile,seal))));}
 public boolean reserved(CorrectedOwnerPermit.Plan p,byte[] raw,byte[] tag,long observed){var q=CorrectedOwnerPermit.verify(raw,tag,common);return Thread.currentThread()==nativeThread&&q!=null&&q.plan().equals(p)&&q.phase().equals("RESERVED")&&observed>=p.observed()&&observed<=p.expires()&&enqueue("FROZEN",Map.of("permit",new TreeMap<>(wire(raw,tag)),"observed",observed));}
 public boolean expired(CorrectedOwnerPermit.Plan p,byte[] raw,byte[] tag,long observed){var q=CorrectedOwnerPermit.verify(raw,tag,common);return Thread.currentThread()==nativeThread&&q!=null&&q.plan().equals(p)&&q.phase().equals("RESERVED")&&observed>p.expires()&&enqueue("UNSTARTED_EXPIRED",Map.of("permit",new TreeMap<>(wire(raw,tag)),"observed",observed));}
 public boolean released(CorrectedOwnerPermit.Plan p,byte[] raw,byte[] tag,long observed){var q=CorrectedOwnerPermit.verify(raw,tag,common);return Thread.currentThread()==nativeThread&&q!=null&&q.plan().equals(p)&&Set.of("SETTLED","EXPIRED").contains(q.phase())&&observed>=q.tick()&&enqueue("RELEASED",Map.of("permit",new TreeMap<>(wire(raw,tag)),"observed",observed));}
 public boolean nativeReceipt(byte[] raw,byte[] tag){return Thread.currentThread()!=nativeThread&&enqueue("SAVED",Map.of("receipt",new TreeMap<>(wire(raw,tag))));}
 private static String str(JsonObject o,String k){var x=o.get(k);if(x==null||!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isString())throw new IllegalArgumentException(k);return x.getAsString();}
 private static long num(JsonObject o,String k){var x=o.get(k);if(x==null||!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isNumber()||!x.getAsString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException(k);return x.getAsLong();}
 private static byte[] hex(JsonObject o,String k,int max){var x=str(o,k);if(x.length()>max*2||x.length()%2!=0||!x.matches("[0-9a-f]+"))throw new IllegalArgumentException(k);return HexFormat.of().parseHex(x);}
 private static CorrectedTalentHost.Wire row(JsonObject o){if(!o.keySet().equals(Set.of("raw","tag")))throw new IllegalArgumentException("wire row");return new CorrectedTalentHost.Wire(hex(o,"raw",8192),hex(o,"tag",32));}
 private boolean inScope(CorrectedOwnerPermit.Plan p){return p.world().equals(scope.world())&&p.deployment().equals(scope.deployment())&&p.stage().equals(scope.stage())&&p.geometry().equals(scope.geometry())&&p.packset().equals(scope.packset())&&p.lane().equals("TALENT");}
 private boolean inScope(CorrectedNineTalentCombatProof.Claim c){return c.world().equals(scope.world())&&c.deployment().equals(scope.deployment())&&c.stage().equals(scope.stage())&&c.geometry().equals(scope.geometry())&&c.packset().equals(scope.packset());}
 private Frame decode(byte[] signed,long now)throws Exception{
  if(signed.length<33||signed.length>524288)throw new IllegalArgumentException("frame bound");byte[] raw=Arrays.copyOfRange(signed,32,signed.length);if(!MessageDigest.isEqual(Arrays.copyOf(signed,32),mac(OUT,raw,frameKey)))throw new IllegalArgumentException("bad worker signature");
  var o=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();var sorted=new TreeMap<String,JsonElement>();o.entrySet().forEach(e->sorted.put(e.getKey(),e.getValue()));
  if(!Arrays.equals(raw,canonical(sorted))||!o.keySet().equals(Set.of("schema","scope","boot","sequence","issued","expires","current","permits","settled","earned"))||!OUT.equals(str(o,"schema"))||!boot.toString().equals(str(o,"boot"))||!GSON.toJsonTree(scope(scope)).equals(o.get("scope")))throw new IllegalArgumentException("wrong worker frame scope");
  long seq=num(o,"sequence"),issued=num(o,"issued"),expires=num(o,"expires");if(seq<1||issued>now||expires<now||expires-issued!=5)throw new IllegalArgumentException("stale frame");
  var c=new HashMap<UUID,CorrectedNineTalentCombatProof.Signed>();var p=new ArrayList<CorrectedTalentHost.Wire>();var d=new HashMap<UUID,Settled>();var ids=new HashSet<UUID>();var earned=new HashMap<UUID,byte[]>();
  for(var x:o.getAsJsonArray("current")){var wire=row(x.getAsJsonObject());var claim=GSON.fromJson(new String(wire.raw(),StandardCharsets.US_ASCII),CorrectedNineTalentCombatProof.Claim.class);var value=new CorrectedNineTalentCombatProof.Signed(claim,wire.seal());if(!Arrays.equals(wire.raw(),CorrectedNineTalentCombatProof.canonical(claim))||!inScope(claim)||!CorrectedNineTalentCombatProof.verify(value,claim,proofKey)||c.size()>=50||c.putIfAbsent(claim.owner(),value)!=null)throw new IllegalArgumentException("bad signed talent proof");}
  for(var x:o.getAsJsonArray("permits")){var wire=row(x.getAsJsonObject());var v=CorrectedOwnerPermit.verify(wire.raw(),wire.seal(),common);if(v==null||!inScope(v.plan())||p.size()>=100||!ids.add(v.plan().nonce()))throw new IllegalArgumentException("foreign or duplicate permit");p.add(wire);}
  for(var x:o.getAsJsonArray("settled")){var v=x.getAsJsonObject();if(!v.keySet().equals(Set.of("owner","marker","file","receipt")))throw new IllegalArgumentException("settled shape");var r=new Settled(UUID.fromString(str(v,"owner")),str(v,"marker"),str(v,"file"),str(v,"receipt"));if(!CorrectedNineTalentBudget.hash(r.marker())||!CorrectedNineTalentBudget.hash(r.file())||!CorrectedNineTalentBudget.hash(r.receipt())||d.size()>=50||d.putIfAbsent(r.owner(),r)!=null)throw new IllegalArgumentException("bad settled record");}
  for(var e:o.getAsJsonArray("earned")){
   var v=e.getAsJsonObject();if(!v.keySet().equals(Set.of("scope","actor","session","realm","role","characterLevel","xp","profileRevision","phase","observed","nativeProfileSha","playerFileSha")))throw new IllegalArgumentException("earned shape");
   var sc=v.getAsJsonObject("scope");String who=str(v,"actor");if(!who.matches("[a-f0-9]{32}")||!str(v,"session").matches("[a-f0-9]{32}")||!str(sc,"world").equals(scope.world().toString().replace("-",""))||!str(sc,"deployment").equals(scope.deployment().toString().replace("-",""))||!str(sc,"stage").equals(scope.stage())||!str(sc,"archive").equals(scope.geometry())||!str(sc,"packset").equals(scope.packset())||!CorrectedNineTalentBudget.hash(str(v,"nativeProfileSha"))||!CorrectedNineTalentBudget.hash(str(v,"playerFileSha"))||earned.size()>=50)throw new IllegalArgumentException("foreign earned candidate");
   var id=UUID.fromString(who.substring(0,8)+"-"+who.substring(8,12)+"-"+who.substring(12,16)+"-"+who.substring(16,20)+"-"+who.substring(20));var order=new TreeMap<String,JsonElement>();v.entrySet().forEach(x->order.put(x.getKey(),x.getValue()));
   if(earned.putIfAbsent(id,canonical(order))!=null)throw new IllegalArgumentException("duplicate earned candidate");
  }
  return new Frame(seq,issued,expires,Map.copyOf(c),List.copyOf(p),Map.copyOf(d),Map.copyOf(earned));
 }
 private void refresh(){if(dead)return;try{
  var f=decode(read(folder.resolve("latest.talent-frame"),524288),Instant.now().getEpochSecond());var old=frame.get();if(old==null||f.sequence()>old.sequence()&&f.issued()>=old.issued())frame.set(f);
 }catch(Exception|LinkageError unavailable){/* last signed frame will naturally expire */}}
 private Frame currentFrame(){var f=frame.get();long now=Instant.now().getEpochSecond();return !dead&&f!=null&&now>=f.issued()&&now<=f.expires()?f:null;}
 public boolean prepared(CorrectedNativeOwnerFence.Scope s){return scope.equals(s)&&!dead;}
 public boolean ready(){return currentFrame()!=null;}
 public List<CorrectedTalentHost.Wire> permits(){var f=currentFrame();return Thread.currentThread()==nativeThread&&f!=null?f.permits():List.of();}
 public CorrectedNineTalentCombatProof.Signed current(UUID owner){var f=currentFrame();return Thread.currentThread()==nativeThread&&f!=null?f.current().get(owner):null;}
 public boolean settled(UUID owner,String marker,String file,String receipt){var f=currentFrame();return Thread.currentThread()==nativeThread&&f!=null&&new Settled(owner,marker,file,receipt).equals(f.settled().get(owner));}
 public void close(){dead=true;frame.set(null);io.shutdown();poller.shutdown();}
}
