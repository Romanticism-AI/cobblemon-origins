package origins.wilddrops;
import com.google.gson.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicReference;
import javax.crypto.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Private bounded independently signed worker control/native observation mailbox.
 * Never opens files on the native server thread. No stock drop roll is generated here. */
public final class CorrectedDropNativeMailbox implements AutoCloseable{
 public static final String CONTROL="origins/corrected-drop-control/1",INGRESS="origins/corrected-drop-native-ingress/1";
 public record Wire(byte[] raw,byte[] tag){public Wire{raw=raw.clone();tag=tag.clone();}@Override public byte[] raw(){return raw.clone();}@Override public byte[] tag(){return tag.clone();}}
 public record Row(UUID owner,UUID session,UUID nonce,String profileSha,String previousPlan,String state,Wire quote,Wire permit,CorrectedOwnerPermit.Permit authority){}
 private record Frame(long seq,long issued,long expires,Map<UUID,Row> rows,Set<UUID> demand){}
 private static final Set<PosixFilePermission> DIR=PosixFilePermissions.fromString("rwx------"),FILE=PosixFilePermissions.fromString("rw-------");
 private final Path root;private final Object dirKey;private final UserPrincipal user;private final Thread game;private final Map<String,Object> scope;private final UUID boot;
 private final SecretKey ingress,control,coordinator;private final String ingressPin,controlPin;
 private final AtomicReference<Frame> latest=new AtomicReference<>();private volatile long nativeTick=-1;private volatile boolean closed;
 private volatile CorrectedDropHostTransport host;
 private final ScheduledThreadPoolExecutor reader=new ScheduledThreadPoolExecutor(1,r->{var t=new Thread(r,"origins-drop-control");t.setDaemon(true);return t;});
 private final ThreadPoolExecutor output=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(128),r->{var t=new Thread(r,"origins-drop-ingress");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
 private long sentSeq=-1;private final Set<String> offered=new HashSet<>();
 public CorrectedDropNativeMailbox(boolean explicit,Path root,Path actualWorld,Thread game,CorrectedNativeOwnerFence.Scope exact,UUID boot,SecretKey ingress,SecretKey control,SecretKey coordinator,String ingressPin,String controlPin)throws Exception{
  if(!explicit||root==null||actualWorld==null||game==null||Thread.currentThread()==game||exact==null||!exact.valid()||boot==null||boot.equals(new UUID(0,0))||Set.of(exact.world(),exact.deployment()).contains(boot)||!CorrectedDropNativeWriter.validKey(ingress)||!CorrectedDropNativeWriter.validKey(control)||!CorrectedDropNativeWriter.validKey(coordinator)||!CorrectedDropBook.hash(ingress.getEncoded()).equals(ingressPin)||!CorrectedDropBook.hash(control.getEncoded()).equals(controlPin)||new HashSet<>(List.of(ingressPin,controlPin,CorrectedDropBook.hash(coordinator.getEncoded()))).size()!=3)throw new IllegalArgumentException("distinct DROP control and native ingress");
  this.root=root.toAbsolutePath().normalize();if(!this.root.equals(this.root.toRealPath())||this.root.startsWith(actualWorld.toRealPath()))throw new IllegalArgumentException("private external DROP root");
  var a=Files.readAttributes(this.root,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);dirKey=a.fileKey();user=a.owner();if(dirKey==null||!a.isDirectory()||!DIR.equals(a.permissions()))throw new IllegalArgumentException("exact private DROP directory");
  this.game=game;this.boot=boot;this.ingress=ingress;this.control=control;this.coordinator=coordinator;this.ingressPin=ingressPin;this.controlPin=controlPin;scope=scope(exact);
  reader.scheduleWithFixedDelay(this::refresh,0,50,TimeUnit.MILLISECONDS);
 }
 public static Map<String,Object> scope(CorrectedNativeOwnerFence.Scope s){return Map.of("world",s.world().toString(),"deployment",s.deployment().toString(),"stage",s.stage(),"geometry",s.geometry(),"packset",s.packset(),"runtime",s.runtime());}
 public boolean exact(CorrectedNativeOwnerFence.Scope actual,UUID boot,Thread nativeThread,Map<String,String> hostPins){return !closed&&game==nativeThread&&this.boot.equals(boot)&&scope.equals(scope(actual))&&hostPins!=null&&CorrectedDropBook.hash(coordinator.getEncoded()).equals(hostPins.get("coordinator"))&&!hostPins.containsValue(ingressPin)&&!hostPins.containsValue(controlPin);}
 public String ingressPin(){return ingressPin;}public String controlPin(){return controlPin;}
 public boolean attach(CorrectedDropHostTransport value){if(closed||value==null||host!=null||Thread.currentThread()==game)return false;host=value;return true;}
 public boolean touch(long now){if(closed||Thread.currentThread()!=game||now<0||now<nativeTick)return false;nativeTick=now;return true;}
 private Frame current(){var f=latest.get();long n=nativeTick;return !closed&&f!=null&&f.issued<=n&&n<=f.expires?f:null;}
 public Row row(UUID nonce){var f=current();return f==null?null:f.rows.get(nonce);}
 public Row owner(UUID owner){var f=current();if(f==null||owner==null)return null;for(var r:f.rows.values())if(r.owner.equals(owner))return r;return null;}
 public Row retained(UUID nonce){var f=latest.get();return f==null?null:f.rows.get(nonce);}
 public Set<UUID> demand(){var f=current();return f==null?Set.of():f.demand;}
 public long nativeTick(){return nativeTick;}
 private boolean dir()throws Exception{var a=Files.readAttributes(root,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);return a.isDirectory()&&dirKey.equals(a.fileKey())&&user.equals(a.owner())&&DIR.equals(a.permissions())&&root.equals(root.toRealPath());}
 private byte[] read(Path p,int max)throws Exception{if(Thread.currentThread()==game||!dir()||!p.getParent().equals(root)||!p.equals(p.toRealPath()))throw new IllegalArgumentException("exact DROP file");var a=Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!a.isRegularFile()||!user.equals(a.owner())||!FILE.equals(a.permissions())||a.fileKey()==null||a.size()<1||a.size()>max||!Integer.valueOf(1).equals(Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))throw new IllegalArgumentException("foreign DROP file");byte[] b;try(var i=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)){b=i.readNBytes(max+1);}var z=Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(b.length!=a.size()||a.size()!=z.size()||!a.fileKey().equals(z.fileKey())||!a.lastModifiedTime().equals(z.lastModifiedTime())||!dir())throw new IllegalStateException("changed DROP file");return b;}
 static byte[] canonical(Object x){var gson=new GsonBuilder().serializeNulls().disableHtmlEscaping().create();return gson.toJson(CorrectedDropInventory.canonical(gson.toJsonTree(x))).getBytes(StandardCharsets.US_ASCII);}
 static String str(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isString())throw new IllegalArgumentException(k);return v.getAsString();}
 static long num(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isNumber()||!v.toString().matches("0|[1-9][0-9]*"))throw new IllegalArgumentException(k);return Long.parseLong(v.toString());}
 static UUID id(JsonObject o,String k){String v=str(o,k);var x=UUID.fromString(v);if(!v.equals(x.toString())||x.equals(new UUID(0,0)))throw new IllegalArgumentException(k);return x;}
 private static byte[] hex(JsonObject o,String k,int max){String v=str(o,k);if(v.length()<2||v.length()>max*2||v.length()%2!=0||!v.matches("[0-9a-f]+"))throw new IllegalArgumentException(k);return HexFormat.of().parseHex(v);}
 private static Wire wire(JsonObject o,int max){if(!o.keySet().equals(Set.of("raw","tag")))throw new IllegalArgumentException("exact DROP wire");var w=new Wire(hex(o,"raw",max),hex(o,"tag",32));if(w.tag.length!=32)throw new IllegalArgumentException("DROP tag");return w;}
 private boolean scopePlan(CorrectedOwnerPermit.Plan p){return p!=null&&"DROP".equals(p.lane())&&scope.get("world").equals(p.world().toString())&&scope.get("deployment").equals(p.deployment().toString())&&scope.get("stage").equals(p.stage())&&scope.get("geometry").equals(p.geometry())&&scope.get("packset").equals(p.packset());}
 private Frame decode(byte[] bytes)throws Exception{
  var o=JsonParser.parseString(new String(bytes,StandardCharsets.US_ASCII)).getAsJsonObject();if(!Arrays.equals(bytes,canonical(o)))throw new IllegalArgumentException("noncanonical DROP control envelope");var signed=wire(o,500000);if(!java.security.MessageDigest.isEqual(CorrectedDropQuoteTransport.auth(CONTROL,control,signed.raw),signed.tag))throw new IllegalArgumentException("foreign DROP control");
  var x=JsonParser.parseString(new String(signed.raw,StandardCharsets.US_ASCII)).getAsJsonObject();if(!Arrays.equals(signed.raw,canonical(x))||!x.keySet().equals(Set.of("schema","scope","boot","sequence","issued","expires","demand","rows"))||!CONTROL.equals(str(x,"schema"))||!boot.toString().equals(str(x,"boot"))||!new Gson().toJsonTree(scope).equals(x.get("scope")))throw new IllegalArgumentException("wrong DROP control scope");
  long seq=num(x,"sequence"),issued=num(x,"issued"),expires=num(x,"expires"),now=nativeTick;if(seq<1||issued>now||expires<now||expires-issued!=10)throw new IllegalArgumentException("stale DROP control");
  var demand=new HashSet<UUID>();for(var v:x.getAsJsonArray("demand")){var a=UUID.fromString(v.getAsString());if(!a.toString().equals(v.getAsString())||a.equals(new UUID(0,0))||!demand.add(a)||demand.size()>50)throw new IllegalArgumentException("DROP demand roster");}
  var rows=new LinkedHashMap<UUID,Row>();var owners=new HashSet<UUID>();for(var value:x.getAsJsonArray("rows")){var v=value.getAsJsonObject();if(!v.keySet().equals(Set.of("owner","session","nonce","profileSha","previousPlan","state","quote","permit"))||rows.size()>=32)throw new IllegalArgumentException("DROP row schema");UUID owner=id(v,"owner"),session=id(v,"session"),nonce=id(v,"nonce");String profile=str(v,"profileSha"),state=str(v,"state"),prev=v.get("previousPlan").isJsonNull()?null:str(v,"previousPlan");if(!CorrectedDropInventory.h(profile)||prev!=null&&!CorrectedDropInventory.h(prev)||!Set.of("QUOTED","PROJECTED","RESERVED","STARTED","QUARANTINED","COMMITTED","EXPIRED").contains(state)||!owners.add(owner)||owner.equals(session)||owner.equals(nonce)||session.equals(nonce))throw new IllegalArgumentException("DROP owner row");
   var q=wire(v.getAsJsonObject("quote"),16384);var qs=JsonParser.parseString(new String(q.raw,StandardCharsets.US_ASCII)).getAsJsonObject().getAsJsonObject("scope");if(!owner.equals(id(qs,"owner"))||!session.equals(id(qs,"session"))||!nonce.equals(id(qs,"nonce"))||!scope.get("runtime").equals(str(qs,"runtime")))throw new IllegalArgumentException("quote row identity");
   Wire p=v.get("permit").isJsonNull()?null:wire(v.getAsJsonObject("permit"),8192);var permit=p==null?null:CorrectedOwnerPermit.verify(p.raw,p.tag,coordinator);
   if(p!=null&&(permit==null||!scopePlan(permit.plan())||!permit.plan().owner().equals(owner)||!permit.plan().session().equals(session)||!permit.plan().nonce().equals(nonce)))throw new IllegalArgumentException("DROP common permit identity");
   String phase=permit==null?null:permit.phase();boolean legal=switch(state){case "QUOTED","PROJECTED"->phase==null;case "RESERVED"->"RESERVED".equals(phase);case "STARTED","QUARANTINED"->"STARTED".equals(phase)||"QUARANTINED".equals(phase);case "COMMITTED"->"SETTLED".equals(phase);case "EXPIRED"->phase==null||"EXPIRED".equals(phase);default->false;};if(!legal||rows.put(nonce,new Row(owner,session,nonce,profile,prev,state,q,p,permit))!=null)throw new IllegalArgumentException("DROP state/permit mismatch");
  }return new Frame(seq,issued,expires,Map.copyOf(rows),Set.copyOf(demand));
 }
 private void refresh(){if(closed||nativeTick<0)return;try{var f=decode(read(root.resolve("current.drop-control"),1100000));var old=latest.get();if(old==null||f.seq>old.seq&&f.issued>=old.issued)latest.set(f);var frame=current();var h=host;if(frame==null||h==null)return;if(frame.seq!=sentSeq){sentSeq=frame.seq;offered.clear();}for(var row:frame.rows.values()){if(Set.of("QUOTED","PROJECTED").contains(row.state)){String k=CorrectedDropBook.hash(row.quote.raw);if(!offered.contains(k)&&h.offerQuote(row.quote.raw,row.quote.tag))offered.add(k);}if(row.permit!=null&&!row.state.equals("QUARANTINED")){String k=CorrectedDropBook.hash(row.permit.raw);if(!offered.contains(k)&&h.offerPermit(row.permit.raw,row.permit.tag))offered.add(k);}}}catch(Exception|LinkageError denied){/* exact current expires, no fabricated frame */}}
 private void write(Path p,byte[] raw,boolean replace)throws Exception{if(closed||Thread.currentThread()==game||!dir())throw new IllegalStateException("closed DROP native ingress");if(Files.exists(p,LinkOption.NOFOLLOW_LINKS)){byte[] old=read(p,65536);if(Arrays.equals(raw,old))return;if(!replace)throw new IllegalStateException("changed immutable DROP event");}
  Path tmp=Files.createTempFile(root,".drop-ingress-", ".tmp",PosixFilePermissions.asFileAttribute(FILE));try{try(var c=FileChannel.open(tmp,StandardOpenOption.WRITE)){var b=ByteBuffer.wrap(raw);while(b.hasRemaining())c.write(b);c.force(true);}if(!dir())throw new IllegalStateException("changed DROP directory");if(replace)Files.move(tmp,p,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);else Files.move(tmp,p,StandardCopyOption.ATOMIC_MOVE);try(var d=FileChannel.open(root,StandardOpenOption.READ)){d.force(true);}}finally{Files.deleteIfExists(tmp);}}
 public boolean publish(String kind,long observed,Map<String,Object> detail,UUID owner,boolean profile){
  if(closed||observed<0||kind==null||detail==null||owner==null)return false;try{var raw=canonical(Map.of("schema",INGRESS,"scope",scope,"boot",boot.toString(),"kind",kind,"observed",observed,"detail",detail));var envelope=canonical(Map.of("raw",HexFormat.of().formatHex(raw),"tag",HexFormat.of().formatHex(CorrectedDropQuoteTransport.auth(INGRESS,ingress,raw))));Path path=root.resolve(profile?owner+".drop-profile":CorrectedDropBook.hash(raw)+".drop-in");
   if(Thread.currentThread()!=game){write(path,envelope,profile);return true;}if(!profile)return false;output.execute(()->{try{write(path,envelope,true);}catch(Exception|LinkageError denied){}});return true;
  }catch(Exception|LinkageError denied){return false;}
 }
 @Override public void close(){closed=true;latest.set(null);reader.shutdownNow();output.shutdown();}
}
