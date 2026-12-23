package origins.qa.lifecycle;
import java.util.*;
import java.util.concurrent.atomic.AtomicReference;
import java.time.Instant;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import javax.crypto.*;
import com.google.gson.*;

/** Worker-only immutable exact durable coordinator frames. No native I/O or
 * caller-authored permit can become authority through this cache. */
public final class CorrectedOwnerCoordinatorCache {
 public static final String DOMAIN="origins/corrected-owner-coordinator-cache/2";
 private record Signed(CorrectedOwnerPermit.Permit permit,byte[] payload,byte[] tag){
  Signed{payload=payload.clone();tag=tag.clone();}
 }
 private record Snapshot(long sequence,long issued,long expires,Map<UUID,Signed> active,Map<UUID,Signed> releases,Set<UUID> deathHeld){}
 private final CorrectedNativeOwnerFence.Scope scope;
 private final UUID boot;
 private final Thread nativeThread;
 private final SecretKey frameKey,permitKey;
 private final AtomicReference<Snapshot> current=new AtomicReference<>();
 public CorrectedOwnerCoordinatorCache(CorrectedNativeOwnerFence.Scope scope,UUID boot,Thread nativeThread,SecretKey frameKey,SecretKey permitKey){
  if(scope==null||!scope.valid()||boot==null||boot.equals(new UUID(0,0))||boot.equals(scope.world())||boot.equals(scope.deployment())||nativeThread==null||!key(frameKey)||!key(permitKey)||MessageDigest.isEqual(frameKey.getEncoded(),permitKey.getEncoded()))throw new IllegalArgumentException("distinct boot-scoped cache authority");
  this.scope=scope;this.boot=boot;this.nativeThread=nativeThread;this.frameKey=frameKey;this.permitKey=permitKey;
 }
 private static boolean key(SecretKey k){return k!=null&&"HmacSHA256".equals(k.getAlgorithm())&&k.getEncoded()!=null&&k.getEncoded().length==32&&!Arrays.equals(k.getEncoded(),new byte[32]);}
 public boolean exact(CorrectedNativeOwnerFence.Scope s,UUID epoch,Thread thread){return scope.equals(s)&&boot.equals(epoch)&&nativeThread==thread;}
 private static long number(JsonObject o,String k){var z=o.get(k);if(z==null||!z.isJsonPrimitive()||!z.getAsJsonPrimitive().isNumber()||!z.getAsString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException("number");return Long.parseLong(z.getAsString());}
 private static String string(JsonObject o,String k){var z=o.get(k);if(z==null||!z.isJsonPrimitive()||!z.getAsJsonPrimitive().isString())throw new IllegalArgumentException("string");return z.getAsString();}
 private boolean scope(CorrectedOwnerPermit.Plan p){return scope.world().equals(p.world())&&scope.deployment().equals(p.deployment())&&scope.stage().equals(p.stage())&&scope.geometry().equals(p.geometry())&&scope.packset().equals(p.packset());}
 private static boolean fresh(Snapshot s,long now){return s!=null&&s.issued<=now&&now<=s.expires;}
 private Map<UUID,Signed> rows(JsonArray list,boolean active){
  if(list==null||list.size()>1024)throw new IllegalArgumentException("row limit");
  var result=new LinkedHashMap<UUID,Signed>();
  for(var e:list){
   var o=e.getAsJsonObject();if(!o.keySet().equals(Set.of("payload","tag")))throw new IllegalArgumentException("signed row shape");
   String b=string(o,"payload"),tag=string(o,"tag");if(!tag.matches("[a-f0-9]{64}")||b.length()>5464)throw new IllegalArgumentException("row encoding");
   byte[] payload=Base64.getDecoder().decode(b),seal=HexFormat.of().parseHex(tag);
   var p=CorrectedOwnerPermit.verify(payload,seal,permitKey);
   if(!Base64.getEncoder().encodeToString(payload).equals(b)||p==null||!scope(p.plan())||!(active?Set.of("RESERVED","STARTED"):Set.of("SETTLED","EXPIRED")).contains(p.phase()))throw new IllegalArgumentException("foreign row");
   UUID id=active?p.plan().owner():p.plan().nonce();if(result.putIfAbsent(id,new Signed(p,payload,seal))!=null)throw new IllegalArgumentException("duplicate row");
  }
  return Map.copyOf(result);
 }
 public boolean install(byte[] payload,byte[] tag){
  // Never decode/verify a cache frame on the game thread.
  if(Thread.currentThread()==nativeThread||payload==null||payload.length<1||payload.length>8_000_000||tag==null||tag.length!=32)return false;
  try{
   byte[] raw=payload.clone(),seal=tag.clone();var mac=Mac.getInstance("HmacSHA256");mac.init(frameKey);mac.update((DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));if(!MessageDigest.isEqual(seal,mac.doFinal(raw)))return false;
   var o=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();
   if(!o.keySet().equals(Set.of("schema","scope","boot","sequence","issued","expires","active","releases","deathHeld"))||!DOMAIN.equals(string(o,"schema"))||!boot.toString().equals(string(o,"boot"))||!new Gson().toJson(new TreeMap<>(scope.fields())).equals(new Gson().toJson(o.get("scope"))))return false;
   var ordered=new TreeMap<String,JsonElement>();o.entrySet().forEach(e->ordered.put(e.getKey(),e.getValue()));
   if(!Arrays.equals(raw,new GsonBuilder().disableHtmlEscaping().create().toJson(ordered).getBytes(StandardCharsets.US_ASCII)))return false;
   long seq=number(o,"sequence"),issued=number(o,"issued"),expires=number(o,"expires"),now=Instant.now().getEpochSecond();
   if(seq<=0||issued>now||expires<now||expires-issued!=10)return false;
   var a=rows(o.getAsJsonArray("active"),true);var r=rows(o.getAsJsonArray("releases"),false);
   for(var x:a.values())if(r.containsKey(x.permit.plan().nonce()))return false;
   var death=new HashSet<UUID>();for(var v:o.getAsJsonArray("deathHeld")){if(!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isString()||death.size()>=1024)return false;String text=v.getAsString();var id=UUID.fromString(text);if(!id.toString().equals(text)||id.equals(new UUID(0,0))||Set.of(scope.world(),scope.deployment(),boot).contains(id)||!death.add(id))return false;}
   var snap=new Snapshot(seq,issued,expires,a,r,Set.copyOf(death));
   while(true){var old=current.get();if(old!=null){
     if(seq<=old.sequence||issued<old.issued)return false;
     for(var prior:old.active.values()){
      var next=a.get(prior.permit.plan().owner());
      if(next!=null&&next.permit.plan().nonce().equals(prior.permit.plan().nonce())&&(!next.permit.plan().equals(prior.permit.plan())||"STARTED".equals(prior.permit.phase())&&!"STARTED".equals(next.permit.phase())))return false;
     }
    }if(current.compareAndSet(old,snap))return true;}
  }catch(Exception|LinkageError invalid){return false;}
 }
 /** Explicit worker-only private mailbox reader. Exact owner-only regular
  * file and same directory identity before/after read. Invalid file leaves
  * old snapshot to naturally expire, never trusts a partially written frame. */
 public boolean refresh(Path path,Path actualWorld){
  if(Thread.currentThread()==nativeThread||path==null||actualWorld==null||!path.isAbsolute()||!actualWorld.isAbsolute())return false;
  try{
   var dir=path.getParent();if(dir==null||!dir.equals(dir.toRealPath())||dir.startsWith(actualWorld.toRealPath())||Files.isSymbolicLink(path))return false;
   var d=Files.readAttributes(dir,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   var f=Files.readAttributes(path,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   if(!d.isDirectory()||d.fileKey()==null||!privateMode(d.permissions())||!f.isRegularFile()||f.fileKey()==null||!privateMode(f.permissions())||!d.owner().equals(f.owner())||!Integer.valueOf(1).equals(Files.getAttribute(path,"unix:nlink",LinkOption.NOFOLLOW_LINKS))||f.size()<33||f.size()>8_000_032)return false;
   byte[] raw;
   try(var in=Files.newInputStream(path,LinkOption.NOFOLLOW_LINKS)){raw=in.readNBytes((int)f.size()+1);}
   if(raw.length!=f.size())return false;
   var d2=Files.readAttributes(dir,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);var f2=Files.readAttributes(path,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   if(!d.fileKey().equals(d2.fileKey())||!f.fileKey().equals(f2.fileKey())||!f.lastModifiedTime().equals(f2.lastModifiedTime())||f.size()!=f2.size()||!privateMode(d2.permissions())||!privateMode(f2.permissions())||!d.owner().equals(d2.owner())||!f.owner().equals(f2.owner()))return false;
   return install(Arrays.copyOfRange(raw,32,raw.length),Arrays.copyOf(raw,32));
  }catch(Exception|LinkageError invalid){return false;}
 }
 private static boolean privateMode(Set<PosixFilePermission> mode){return mode.stream().noneMatch(p->p.name().startsWith("GROUP_")||p.name().startsWith("OTHERS_"));}
 private Snapshot frame(){var s=current.get();return fresh(s,Instant.now().getEpochSecond())?s:null;}
 public boolean ready(){return frame()!=null;}
 /** Exact signed complete durable death roster; unknown/expired is held. */
 public boolean deathHeld(UUID owner){var f=frame();return f==null||owner==null||owner.equals(new UUID(0,0))||f.deathHeld.contains(owner);}
 public boolean active(CorrectedOwnerPermit.Permit p){var f=frame();if(f==null||p==null)return false;var s=f.active.get(p.plan().owner());return s!=null&&s.permit.equals(p);}
 public boolean active(CorrectedOwnerPermit.Plan p,String phase){var f=frame();if(f==null||p==null)return false;var s=f.active.get(p.owner());return s!=null&&s.permit.plan().equals(p)&&s.permit.phase().equals(phase);}
 public record Wire(byte[] raw,byte[] tag){public Wire{raw=raw.clone();tag=tag.clone();}@Override public byte[] raw(){return raw.clone();}@Override public byte[] tag(){return tag.clone();}}
 public CorrectedOwnerPermit.Plan activePlan(UUID owner,UUID nonce,String phase){var f=frame();if(f==null||owner==null||nonce==null||!Set.of("RESERVED","STARTED").contains(phase))return null;var s=f.active.get(owner);return s!=null&&s.permit.plan().nonce().equals(nonce)&&s.permit.phase().equals(phase)?s.permit.plan():null;}
 public Wire retainedActive(CorrectedOwnerPermit.Plan p,String phase){var f=frame();if(f==null||p==null||!Set.of("RESERVED","STARTED").contains(phase))return null;var s=f.active.get(p.owner());return s!=null&&s.permit.plan().equals(p)&&s.permit.phase().equals(phase)?new Wire(s.payload,s.tag):null;}
 public Wire retainedRelease(CorrectedOwnerPermit.Plan p,String phase){var f=frame();if(f==null||p==null||!Set.of("EXPIRED","SETTLED").contains(phase))return null;var s=f.releases.get(p.nonce());return s!=null&&s.permit.plan().equals(p)&&s.permit.phase().equals(phase)?new Wire(s.payload,s.tag):null;}
 public boolean released(CorrectedOwnerPermit.Permit p){var f=frame();if(f==null||p==null)return false;var s=f.releases.get(p.plan().nonce());return s!=null&&s.permit.equals(p);}
 /** Before accepting clients, recover every open lock in the exact current
  * complete frame; failure cannot be silently treated as empty. */
 public boolean recoverAll(CorrectedNativeOwnerFence fence){
  var f=frame();if(Thread.currentThread()!=nativeThread||fence==null||!scope.equals(fence.scope())||f==null)return false;
  for(var x:f.active.values())if(!fence.hydrate(x.payload.clone(),x.tag.clone()))return false;
  return frame()==f;
 }
}
