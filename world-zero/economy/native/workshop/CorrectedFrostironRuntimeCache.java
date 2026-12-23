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
/** Independent corrected commercial rank, qualification and durable native
 * marker cache, worker-only install; read-only game callbacks. */
final class CorrectedFrostironRuntimeCache{
 static final String DOMAIN="origins/corrected-frostiron-runtime-frame/1";
 record Owner(UUID owner,int miner,int smith,List<String> qualification,UUID serial,int uses,long revision,List<Integer> credits){Owner{qualification=List.copyOf(qualification);credits=List.copyOf(credits);}}
 record Marker(CorrectedResourceMarkerHost.Seat seat,byte[] tag,String proof){Marker{tag=tag.clone();}@Override public byte[] tag(){return tag.clone();}}
 private record Frame(long sequence,long observed,long expires,Map<UUID,Owner> owners,Map<UUID,Marker> markers){}
 private final CorrectedNativeOwnerFence.Scope scope;private final UUID boot;private final Thread nativeThread;private final SecretKey key;private final AtomicReference<Frame> frame=new AtomicReference<>();
 CorrectedFrostironRuntimeCache(CorrectedNativeOwnerFence.Scope sc,UUID boot,Thread thread,SecretKey key){if(sc==null||!sc.valid()||boot==null||boot.equals(new UUID(0,0))||thread==null||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))throw new IllegalArgumentException("independent Frostiron cache");scope=sc;this.boot=boot;nativeThread=thread;this.key=new SecretKeySpec(key.getEncoded(),"HmacSHA256");}
 private static String s(JsonObject o,String k){return CorrectedFrostironCommercialReceipt.s(o,k);}
 private static long l(JsonObject o,String k){return CorrectedFrostironCommercialReceipt.l(o,k);}
 private static UUID u(JsonObject o,String k){String v=s(o,k);UUID id=UUID.fromString(v);if(!v.equals(id.toString())||id.equals(new UUID(0,0)))throw new IllegalArgumentException("UUID");return id;}
 private static List<String> hashes(JsonArray a){var r=new ArrayList<String>();for(var e:a)r.add(e.getAsString());if(!(r.isEmpty()||r.size()==3&&new HashSet<>(r).size()==3&&r.stream().allMatch(NativeCaptureStockReceipt::hash)))throw new IllegalArgumentException("qualification");return r;}
 boolean install(byte[] raw,byte[] tag){
  if(Thread.currentThread()==nativeThread||raw==null||raw.length<1||raw.length>128000||tag==null||tag.length!=32)return false;
  try{raw=raw.clone();tag=tag.clone();var m=Mac.getInstance("HmacSHA256");m.init(key);if(!MessageDigest.isEqual(tag,m.doFinal(raw)))return false;
   var x=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(x.size()!=2||!DOMAIN.equals(x.get(0).getAsString())||!Arrays.equals(raw,CorrectedFrostironCommercialReceipt.canonical(x)))return false;
   var b=x.get(1).getAsJsonObject();if(!b.keySet().equals(Set.of("scope","boot","sequence","observed","expires","ranks","markers"))||!boot.equals(u(b,"boot")))return false;
   var sc=b.getAsJsonObject("scope");if(!sc.keySet().equals(Set.of("stage","geometry","packset","world","deployment","runtime"))||!scope.equals(new CorrectedNativeOwnerFence.Scope(u(sc,"world"),u(sc,"deployment"),s(sc,"stage"),s(sc,"geometry"),s(sc,"packset"),s(sc,"runtime"))))return false;
   long sequence=l(b,"sequence"),observed=l(b,"observed"),expires=l(b,"expires");if(sequence<1||observed<0||expires-observed!=20)return false;
   var rr=b.getAsJsonArray("ranks");var mm=b.getAsJsonArray("markers");if(rr.size()>64||mm.size()>4)return false;
   var owners=new HashMap<UUID,Owner>();var markers=new HashMap<UUID,Marker>();
   for(var e:rr){var o=e.getAsJsonObject();if(!o.keySet().equals(Set.of("owner","miner","smith","qualification","head")))return false;UUID owner=u(o,"owner");int miner=Math.toIntExact(l(o,"miner")),smith=Math.toIntExact(l(o,"smith"));var q=hashes(o.getAsJsonArray("qualification"));if(miner<0||miner>720||smith<0||smith>576)return false;
    UUID serial=null;int uses=0;long revision=0;List<Integer> credits=List.of(0,0,0,0,0,0);
    if(!o.get("head").isJsonNull()){var head=o.getAsJsonObject("head");if(!head.keySet().equals(Set.of("owner","serial","qualification","uses","credits","miner","smith","revision","last"))||!owner.equals(u(head,"owner"))||q.size()!=3||!q.equals(hashes(head.getAsJsonArray("qualification")))||!NativeCaptureStockReceipt.uuid(s(head,"last")))return false;
     serial=u(head,"serial");uses=Math.toIntExact(l(head,"uses"));revision=l(head,"revision");credits=CorrectedFrostironCommercialReceipt.nums(head,"credits");if(uses<0||uses>18||revision<1||credits.size()!=6||credits.stream().anyMatch(v->v<0))return false;}
    if(owners.put(owner,new Owner(owner,miner,smith,q,serial,uses,revision,credits))!=null)return false;
   }
   for(var e:mm){var o=e.getAsJsonObject();if(!o.keySet().equals(Set.of("seat","tag","proof")))return false;var a=o.getAsJsonObject("seat");var ss=new CorrectedNativeOwnerFence.Scope(u(a,"world"),u(a,"deployment"),s(a,"stage"),s(a,"geometry"),s(a,"packset"),s(a,"runtime"));
    if(!a.keySet().equals(Set.of("schema","stage","geometry","packset","world","deployment","runtime","source","kind","site","marker","nonce","generation","issued","expires"))||!CorrectedResourceMarkerHost.DOMAIN.equals(s(a,"schema"))||!scope.equals(ss))return false;
    var seat=new CorrectedResourceMarkerHost.Seat(ss,s(a,"source"),s(a,"kind"),s(a,"site"),u(a,"marker"),u(a,"nonce"),l(a,"generation"),l(a,"issued"),l(a,"expires"));
    String proof=s(o,"proof");byte[] seal=HexFormat.of().parseHex(s(o,"tag"));if(!seat.valid()||!seat.kind().startsWith("FROSTIRON_")||!NativeCaptureStockReceipt.hash(proof)||seal.length!=32||markers.put(seat.marker(),new Marker(seat,seal,proof))!=null)return false;}
   var next=new Frame(sequence,observed,expires,Map.copyOf(owners),Map.copyOf(markers));while(true){var old=frame.get();if(old!=null&&(sequence<=old.sequence||observed<old.observed))return false;if(frame.compareAndSet(old,next))return true;}
  }catch(Exception|LinkageError denied){return false;}
 }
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
 private Frame current(long tick){var f=frame.get();return Thread.currentThread()==nativeThread&&f!=null&&f.observed<=tick&&tick<=f.expires?f:null;}
 Owner owner(UUID id,long tick){var f=current(tick);return f==null?null:f.owners.get(id);}
 Marker marker(UUID id,long tick){var f=current(tick);return f==null?null:f.markers.get(id);}
}
