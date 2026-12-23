package origins.workshop;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.atomic.AtomicReference;
import javax.crypto.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Exact worker-signed current FOOD marker and independently released frontier. */
final class CorrectedFoodRuntimeCache{
 static final String DOMAIN="origins/corrected-food-runtime-frame/1";
 record Head(UUID owner,String prior,long revision,String receipt){}
 record Marker(CorrectedResourceMarkerHost.Seat seat,byte[] tag,String proof){Marker{tag=tag.clone();}@Override public byte[] tag(){return tag.clone();}}
 private record View(long sequence,long observed,long expires,Map<UUID,Head> heads,Map<UUID,Marker> markers){}
 private final CorrectedNativeOwnerFence.Scope scope;private final UUID boot;private final Thread nativeThread;private final SecretKey key;private final AtomicReference<View> view=new AtomicReference<>();
 CorrectedFoodRuntimeCache(CorrectedNativeOwnerFence.Scope s,UUID boot,Thread thread,SecretKey key){if(s==null||!s.valid()||boot==null||boot.equals(new UUID(0,0))||thread==null||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))throw new IllegalArgumentException("exact actual FOOD cache");scope=s;this.boot=boot;nativeThread=thread;this.key=key;}
 private static String s(JsonObject o,String k){return CorrectedRecurringToolReceipt.s(o,k);}private static long l(JsonObject o,String k){return CorrectedRecurringToolReceipt.l(o,k);}
 private static UUID u(JsonObject o,String k){String v=s(o,k);UUID id=UUID.fromString(v);if(!v.equals(id.toString())||id.equals(new UUID(0,0)))throw new IllegalArgumentException("UUID");return id;}
 private static boolean h(String v){return NativeCaptureStockReceipt.hash(v)&&!v.equals("0".repeat(64));}
 boolean install(byte[] raw,byte[] tag){
  if(Thread.currentThread()==nativeThread||raw==null||raw.length<1||raw.length>128000||tag==null||tag.length!=32)return false;
  try{raw=raw.clone();tag=tag.clone();var mac=Mac.getInstance("HmacSHA256");mac.init(key);if(!MessageDigest.isEqual(tag,mac.doFinal(raw)))return false;
   var x=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(x.size()!=2||!DOMAIN.equals(x.get(0).getAsString())||!Arrays.equals(raw,CorrectedFrostironCommercialReceipt.canonical(x)))return false;
   var b=x.get(1).getAsJsonObject();if(!b.keySet().equals(Set.of("scope","boot","sequence","observed","expires","source","heads","markers"))||!boot.equals(u(b,"boot")))return false;
   var sc=b.getAsJsonObject("scope");if(!sc.keySet().equals(Set.of("stage","geometry","packset","world","deployment","runtime"))||!scope.equals(new CorrectedNativeOwnerFence.Scope(u(sc,"world"),u(sc,"deployment"),s(sc,"stage"),s(sc,"geometry"),s(sc,"packset"),s(sc,"runtime"))))return false;
   String source=s(b,"source");long seq=l(b,"sequence"),observed=l(b,"observed"),expires=l(b,"expires");if(seq<1||observed<0||expires-observed!=20||!new CorrectedFoodHarvestReceipt.Scope(scope.stage(),scope.geometry(),scope.packset(),source,"f".repeat(64)).valid())return false;
   var hs=b.getAsJsonArray("heads");var ms=b.getAsJsonArray("markers");if(hs.size()>64||ms.size()>9)return false;var heads=new HashMap<UUID,Head>();var marks=new HashMap<UUID,Marker>();var sites=new HashSet<String>();
   for(var e:hs){var o=e.getAsJsonObject();if(!o.keySet().equals(Set.of("owner","prior","revision","receipt")))return false;UUID owner=u(o,"owner");String prior=s(o,"prior");long revision=l(o,"revision");String receipt=o.get("receipt").isJsonNull()?null:s(o,"receipt");if(revision==0?(!prior.isEmpty()||receipt!=null):(!u(o,"prior").toString().equals(prior)||!h(receipt)))return false;if(heads.put(owner,new Head(owner,prior,revision,receipt))!=null)return false;}
   for(var e:ms){var o=e.getAsJsonObject();if(!o.keySet().equals(Set.of("seat","tag","proof")))return false;var a=o.getAsJsonObject("seat");var ss=new CorrectedNativeOwnerFence.Scope(u(a,"world"),u(a,"deployment"),s(a,"stage"),s(a,"geometry"),s(a,"packset"),s(a,"runtime"));
    if(!a.keySet().equals(Set.of("schema","stage","geometry","packset","world","deployment","runtime","source","kind","site","marker","nonce","generation","issued","expires"))||!CorrectedResourceMarkerHost.DOMAIN.equals(s(a,"schema"))||!scope.equals(ss)||!source.equals(s(a,"source"))||!"FOOD".equals(s(a,"kind")))return false;
    var seat=new CorrectedResourceMarkerHost.Seat(ss,source,"FOOD",s(a,"site"),u(a,"marker"),u(a,"nonce"),l(a,"generation"),l(a,"issued"),l(a,"expires"));String proof=s(o,"proof");byte[] seal=HexFormat.of().parseHex(s(o,"tag"));if(!seat.valid()||!CorrectedFoodHarvestReceipt.SITES.containsKey(seat.site())||!sites.add(seat.site())||!h(proof)||seal.length!=32||marks.put(seat.marker(),new Marker(seat,seal,proof))!=null)return false;
   }
   var v=new View(seq,observed,expires,Map.copyOf(heads),Map.copyOf(marks));while(true){var old=view.get();if(old!=null&&(seq<=old.sequence||observed<old.observed))return false;if(view.compareAndSet(old,v))return true;}
  }catch(Exception|LinkageError denied){return false;}
 }
 private View current(long t){var v=view.get();return Thread.currentThread()==nativeThread&&v!=null&&v.observed<=t&&t<=v.expires?v:null;}
 Head head(UUID owner,long t){var v=current(t);return v==null?null:v.heads.get(owner);}
 Marker marker(UUID id,long t){var v=current(t);return v==null?null:v.markers.get(id);}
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
}
