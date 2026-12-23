package origins.workshop;
import java.util.*;
import java.util.concurrent.atomic.AtomicReference;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.security.MessageDigest;
import javax.crypto.*;
import javax.crypto.spec.SecretKeySpec;
import com.google.gson.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Independent durable released tool/marker view. No native or SQLite access
 * on game callbacks. No marker insertion or starter issuance authority. */
final class CorrectedStarterCustodyCache {
 static final String DOMAIN="origins/corrected-starter-custody-frame/1";
 record Head(UUID owner,int realm,UUID serial,String toolSha,String issueSha,String issueFileSha,int uses,int xp,List<Integer> stock,int revision,String prior){Head{stock=List.copyOf(stock);}}
 record Marker(CorrectedResourceMarkerHost.Seat seat,byte[] tag,String proof){Marker{tag=tag.clone();}@Override public byte[] tag(){return tag.clone();}}
 private record View(long sequence,long observed,long expires,Map<UUID,Head> heads,Map<String,Marker> markers){}
 private final CorrectedNativeOwnerFence.Scope scope;private final UUID boot;private final Thread nativeThread;private final SecretKey key;private final AtomicReference<View> view=new AtomicReference<>();
 CorrectedStarterCustodyCache(CorrectedNativeOwnerFence.Scope scope,UUID boot,Thread nativeThread,SecretKey key){
  if(scope==null||!scope.valid()||boot==null||boot.equals(new UUID(0,0))||nativeThread==null||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))throw new IllegalArgumentException("exact independent starter custody cache");
  this.scope=scope;this.boot=boot;this.nativeThread=nativeThread;this.key=new SecretKeySpec(key.getEncoded(),"HmacSHA256");
 }
 private static String s(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isString())throw new IllegalArgumentException("string");return v.getAsString();}
 private static long n(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isNumber()||!v.getAsString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException("number");return Long.parseLong(v.getAsString());}
 private static UUID u(JsonObject o,String k){String x=s(o,k);UUID a=UUID.fromString(x);if(!x.equals(a.toString())||a.equals(new UUID(0,0)))throw new IllegalArgumentException("UUID");return a;}
 private boolean exact(JsonObject o){return o.keySet().equals(Set.of("stage","geometry","packset","world","deployment","runtime"))&&scope.stage().equals(s(o,"stage"))&&scope.geometry().equals(s(o,"geometry"))&&scope.packset().equals(s(o,"packset"))&&scope.world().equals(u(o,"world"))&&scope.deployment().equals(u(o,"deployment"))&&scope.runtime().equals(s(o,"runtime"));}
 boolean install(byte[] raw,byte[] tag){
  if(Thread.currentThread()==nativeThread||raw==null||raw.length<1||raw.length>128000||tag==null||tag.length!=32)return false;
  try{
   raw=raw.clone();tag=tag.clone();var m=Mac.getInstance("HmacSHA256");m.init(key);if(!MessageDigest.isEqual(tag,m.doFinal(raw)))return false;
   var x=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(x.size()!=2||!DOMAIN.equals(x.get(0).getAsString())||!Arrays.equals(raw,CorrectedFrostironCommercialReceipt.canonical(x)))return false;
   var b=x.get(1).getAsJsonObject();if(!b.keySet().equals(Set.of("scope","boot","sequence","observed","expires","heads","markers"))||!exact(b.getAsJsonObject("scope"))||!boot.equals(u(b,"boot")))return false;
   long seq=n(b,"sequence"),observed=n(b,"observed"),expires=n(b,"expires");if(seq<1||expires-observed!=20)return false;
   var hs=b.getAsJsonArray("heads");var ms=b.getAsJsonArray("markers");if(hs.size()>64||ms.size()>9)return false;
   var heads=new HashMap<UUID,Head>();var markers=new HashMap<String,Marker>();
   for(var e:hs){var o=e.getAsJsonObject();if(!o.keySet().equals(Set.of("owner","realm","serial","toolSha","issueSha","issueFileSha","uses","xp","stock","revision","prior")))return false;
    UUID owner=u(o,"owner"),serial=u(o,"serial");int realm=Math.toIntExact(n(o,"realm")),uses=Math.toIntExact(n(o,"uses")),xp=Math.toIntExact(n(o,"xp")),revision=Math.toIntExact(n(o,"revision"));
    var stock=new ArrayList<Integer>();for(var cell:o.getAsJsonArray("stock")){if(!cell.isJsonPrimitive()||!cell.getAsJsonPrimitive().isNumber()||!cell.getAsString().matches("0|[1-9][0-9]{0,9}"))return false;stock.add(Integer.parseInt(cell.getAsString()));}String tool=s(o,"toolSha"),issue=s(o,"issueSha"),issueFile=s(o,"issueFileSha"),prior=o.get("prior").isJsonNull()?null:s(o,"prior");
    if(realm<1||realm>3||uses<0||uses>12||xp<0||stock.size()!=3||stock.stream().anyMatch(v->v<0)||!NativeCaptureStockReceipt.hash(issue)||!NativeCaptureStockReceipt.hash(issueFile)||!tool.equals(WorkshopNativeProjection.digest(CorrectedStarterToolReceipt.tool(realm,owner.toString(),serial.toString())))||(revision==0?prior!=null:!NativeCaptureStockReceipt.uuid(prior)))return false;
    if(heads.put(owner,new Head(owner,realm,serial,tool,issue,issueFile,uses,xp,stock,revision,prior))!=null)return false;
   }
   for(var e:ms){var o=e.getAsJsonObject();if(!o.keySet().equals(Set.of("seat","tag","proof")))return false;var a=o.getAsJsonObject("seat");
    if(!a.keySet().equals(Set.of("schema","stage","geometry","packset","world","deployment","runtime","source","kind","site","marker","nonce","generation","issued","expires"))||!CorrectedResourceMarkerHost.DOMAIN.equals(s(a,"schema")))return false;
    var sc=new CorrectedNativeOwnerFence.Scope(u(a,"world"),u(a,"deployment"),s(a,"stage"),s(a,"geometry"),s(a,"packset"),s(a,"runtime"));
    var seat=new CorrectedResourceMarkerHost.Seat(sc,s(a,"source"),s(a,"kind"),s(a,"site"),u(a,"marker"),u(a,"nonce"),n(a,"generation"),n(a,"issued"),n(a,"expires"));String proof=s(o,"proof");byte[] seal=HexFormat.of().parseHex(s(o,"tag"));
    if(!scope.equals(sc)||!seat.valid()||!"STARTER".equals(seat.kind())||!NativeCaptureStockReceipt.hash(proof)||seal.length!=32||markers.put(seat.site(),new Marker(seat,seal,proof))!=null)return false;
   }
   var next=new View(seq,observed,expires,Map.copyOf(heads),Map.copyOf(markers));
   while(true){var old=view.get();if(old!=null&&(seq<=old.sequence||observed<old.observed))return false;if(view.compareAndSet(old,next))return true;}
  }catch(Exception|LinkageError refused){return false;}
 }
 /** Off-thread immutable private cache mailbox. No native filesystem read. */
 boolean refresh(Path path,Path world){
  if(Thread.currentThread()==nativeThread||path==null||world==null||!path.isAbsolute()||!world.isAbsolute())return false;
  try{
   var dir=path.getParent();if(dir==null||!dir.equals(dir.toRealPath())||dir.startsWith(world.toRealPath())||Files.isSymbolicLink(path))return false;
   var d=Files.readAttributes(dir,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);var f=Files.readAttributes(path,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   if(!d.isDirectory()||d.fileKey()==null||!d.permissions().equals(PosixFilePermissions.fromString("rwx------"))||!f.isRegularFile()||f.fileKey()==null||!f.permissions().equals(PosixFilePermissions.fromString("rw-------"))||!d.owner().equals(f.owner())||!Integer.valueOf(1).equals(Files.getAttribute(path,"unix:nlink",LinkOption.NOFOLLOW_LINKS))||f.size()<33||f.size()>128032)return false;
   byte[] raw;try(var in=Files.newInputStream(path,LinkOption.NOFOLLOW_LINKS)){raw=in.readNBytes((int)f.size()+1);}
   var d2=Files.readAttributes(dir,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);var f2=Files.readAttributes(path,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   return raw.length==f.size()&&d.fileKey().equals(d2.fileKey())&&f.fileKey().equals(f2.fileKey())&&f.lastModifiedTime().equals(f2.lastModifiedTime())&&f.size()==f2.size()&&d.permissions().equals(d2.permissions())&&f.permissions().equals(f2.permissions())&&install(Arrays.copyOfRange(raw,32,raw.length),Arrays.copyOf(raw,32));
  }catch(Exception|LinkageError denied){return false;}
 }
 private View current(long tick){var v=view.get();return Thread.currentThread()==nativeThread&&v!=null&&v.observed<=tick&&tick<=v.expires?v:null;}
 Head head(UUID owner,long tick){var v=current(tick);return v==null?null:v.heads.get(owner);}
 Marker marker(UUID id,long tick){var v=current(tick);if(v==null)return null;for(var m:v.markers.values())if(m.seat.marker().equals(id))return m;return null;}
 Marker marker(String site,long tick){var v=current(tick);return v==null?null:v.markers.get(site);}
}
