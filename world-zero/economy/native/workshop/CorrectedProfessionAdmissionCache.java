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
/** Complete independently authorized 22-marker roster + real first/latest
 * released repair evidence. Signed worker frame is read only. */
final class CorrectedProfessionAdmissionCache{
 static final String DOMAIN="origins/corrected-profession-admission-frame/1";
 record Marker(CorrectedResourceMarkerHost.Seat seat,byte[] tag,String phase,Long started,String proof){Marker{tag=tag.clone();}@Override public byte[] tag(){return tag.clone();}}
 record Service(String proof,String file,long tick,int before,int after,long revision,boolean routine){}
 record Workshop(long revision,String prior,WorkshopProgress progress,String receipt){}
 record Actor(UUID owner,Service first,Service latest,Workshop workshop){}
 record View(long sequence,long observed,long expires,Map<UUID,Marker> markers,Map<UUID,Actor> actors){View{markers=Map.copyOf(markers);actors=Map.copyOf(actors);}}
 private final CorrectedNativeOwnerFence.Scope scope;private final UUID boot;private final Thread nativeThread;private final SecretKey key;private final byte[] markerKey;private final AtomicReference<View> view=new AtomicReference<>();
 CorrectedProfessionAdmissionCache(CorrectedNativeOwnerFence.Scope scope,UUID boot,Thread thread,SecretKey key,SecretKey markerKey){
  if(scope==null||!scope.valid()||boot==null||boot.equals(new UUID(0,0))||thread==null||!valid(key)||!valid(markerKey)||MessageDigest.isEqual(key.getEncoded(),markerKey.getEncoded()))throw new IllegalArgumentException("exact marker control scope/keys");this.scope=scope;this.boot=boot;nativeThread=thread;this.key=key;this.markerKey=markerKey.getEncoded().clone();
 }
 private static boolean valid(SecretKey k){return k!=null&&"HmacSHA256".equals(k.getAlgorithm())&&k.getEncoded()!=null&&k.getEncoded().length==32&&!Arrays.equals(k.getEncoded(),new byte[32]);}
 private static String s(JsonObject o,String k){return CorrectedRecurringToolReceipt.s(o,k);}private static long l(JsonObject o,String k){return CorrectedRecurringToolReceipt.l(o,k);}
 private static UUID u(JsonObject o,String k){String v=s(o,k);UUID id=UUID.fromString(v);if(!v.equals(id.toString())||id.equals(new UUID(0,0)))throw new IllegalArgumentException("UUID");return id;}
 private static boolean h(String v){return NativeCaptureStockReceipt.hash(v)&&!v.equals("0".repeat(64));}
 private static Service service(JsonElement x){
  if(x.isJsonNull())return null;var a=x.getAsJsonArray();if(a.size()!=6&&a.size()!=7)throw new IllegalArgumentException("exact service edge");String proof=a.get(0).getAsString(),file=a.get(1).getAsString();long tick=CorrectedRecurringToolReceipt.integer(a.get(2)),rev=CorrectedRecurringToolReceipt.integer(a.get(5));int before=Math.toIntExact(CorrectedRecurringToolReceipt.integer(a.get(3))),after=Math.toIntExact(CorrectedRecurringToolReceipt.integer(a.get(4)));boolean routine=a.size()==7;
  if(!h(proof)||!h(file)||tick<0||rev<1||before<0||after<=before||after>12||routine&&!"ROUTINE".equals(a.get(6).getAsString()))throw new IllegalArgumentException("service durable scope");return new Service(proof,file,tick,before,after,rev,routine);
 }
 private static List<Integer> ints(JsonArray a){var out=new ArrayList<Integer>();for(var t:a)out.add(Math.toIntExact(CorrectedRecurringToolReceipt.integer(t)));return List.copyOf(out);}
 private static Workshop workshop(JsonElement e){
  if(e.isJsonNull())return null;var o=e.getAsJsonObject();if(!o.keySet().equals(Set.of("revision","prior","progress","receipt")))throw new IllegalArgumentException("Workshop frontier");long rev=l(o,"revision");String prior=o.get("prior").isJsonNull()?null:s(o,"prior"),receipt=o.get("receipt").isJsonNull()?null:s(o,"receipt");var p=o.getAsJsonObject("progress");if(!p.keySet().equals(Set.of("rank","practice","xp","first_paid")))throw new IllegalArgumentException("Workshop progress");
  var rank=ints(p.getAsJsonArray("rank"));var practice=ints(p.getAsJsonArray("practice"));var xp=ints(p.getAsJsonArray("xp"));var first=ints(p.getAsJsonArray("first_paid"));var progress=new WorkshopProgress(rank,practice,xp,first);
  if(!progress.valid()||rev==0&&(prior!=null||receipt!=null||rank.stream().anyMatch(n->n!=0)||practice.stream().anyMatch(n->n!=0)||xp.stream().anyMatch(n->n!=0)||!first.isEmpty())||rev>0&&(prior==null||!u(o,"prior").toString().equals(prior)||!h(receipt)))throw new IllegalArgumentException("Workshop paid frontier");
  return new Workshop(rev,prior,progress,receipt);
 }
 boolean install(byte[] raw,byte[] tag){
  if(Thread.currentThread()==nativeThread||raw==null||raw.length<1||raw.length>128000||tag==null||tag.length!=32)return false;
  try{raw=raw.clone();tag=tag.clone();var mac=Mac.getInstance("HmacSHA256");mac.init(key);if(!MessageDigest.isEqual(tag,mac.doFinal(raw)))return false;
   var x=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(x.size()!=2||!DOMAIN.equals(x.get(0).getAsString())||!Arrays.equals(raw,CorrectedFrostironCommercialReceipt.canonical(x)))return false;
   var b=x.get(1).getAsJsonObject();if(!b.keySet().equals(Set.of("scope","boot","sequence","observed","expires","markers","owners"))||!boot.equals(u(b,"boot")))return false;
   var sc=b.getAsJsonObject("scope");if(!sc.keySet().equals(Set.of("stage","geometry","packset","world","deployment","runtime"))||!scope.equals(new CorrectedNativeOwnerFence.Scope(u(sc,"world"),u(sc,"deployment"),s(sc,"stage"),s(sc,"geometry"),s(sc,"packset"),s(sc,"runtime"))))return false;
   long seq=l(b,"sequence"),observed=l(b,"observed"),expires=l(b,"expires");if(seq<1||observed<0||expires-observed!=20)return false;
   var rows=b.getAsJsonArray("markers");var users=b.getAsJsonArray("owners");if(rows.size()!=22||users.size()>64)return false;
   var byId=new HashMap<UUID,Marker>();var bySite=new HashSet<String>();var ids=new HashSet<UUID>(List.of(scope.world(),scope.deployment(),boot));
   for(var e:rows){var o=e.getAsJsonObject();if(!o.keySet().equals(Set.of("seat","tag","phase","started","proof")))return false;var a=o.getAsJsonObject("seat");var ss=new CorrectedNativeOwnerFence.Scope(u(a,"world"),u(a,"deployment"),s(a,"stage"),s(a,"geometry"),s(a,"packset"),s(a,"runtime"));
    if(!a.keySet().equals(Set.of("schema","stage","geometry","packset","world","deployment","runtime","source","kind","site","marker","nonce","generation","issued","expires"))||!CorrectedResourceMarkerHost.DOMAIN.equals(s(a,"schema"))||!ss.equals(scope))return false;
    var seat=new CorrectedResourceMarkerHost.Seat(ss,s(a,"source"),s(a,"kind"),s(a,"site"),u(a,"marker"),u(a,"nonce"),l(a,"generation"),l(a,"issued"),l(a,"expires"));byte[] seal=HexFormat.of().parseHex(s(o,"tag"));String phase=s(o,"phase"),proof=o.get("proof").isJsonNull()?null:s(o,"proof");Long start=o.get("started").isJsonNull()?null:l(o,"started");
    if(!seat.valid()||!CorrectedResourceMarkerHost.seal(seat,seal,markerKey)||!ids.add(seat.marker())||!ids.add(seat.nonce())||!bySite.add(seat.kind()+":"+seat.site())||!Set.of("AUTHORIZED","STARTED","DURABLE","HELD").contains(phase)||("STARTED".equals(phase)?start==null||start<seat.issued()||start>seat.expires():start!=null)||("DURABLE".equals(phase)?!h(proof):proof!=null)||byId.put(seat.marker(),new Marker(seat,seal,phase,start,proof))!=null)return false;
   }
   var expected=new HashSet<String>();for(String k:CorrectedStarterHarvestSites.SITES.keySet())expected.add("STARTER:"+k);for(String k:CorrectedFoodHarvestReceipt.SITES.keySet())expected.add("FOOD:"+k);for(String k:CorrectedFrostironNativeObserver.FACES.keySet())expected.add((k.equals("commercial")?"FROSTIRON_COMMERCIAL:":"FROSTIRON_SAMPLE:")+k);if(!expected.equals(bySite))return false;
   var actors=new HashMap<UUID,Actor>();for(var e:users){var o=e.getAsJsonObject();if(!o.keySet().equals(Set.of("owner","first","latest","workshop")))return false;UUID owner=u(o,"owner");Service first=service(o.get("first")),latest=service(o.get("latest"));if(!ids.add(owner)||(first==null)!=(latest==null)||first!=null&&(first.routine()||latest.tick()<first.tick()||!latest.routine()&&!latest.equals(first))||actors.put(owner,new Actor(owner,first,latest,workshop(o.get("workshop"))))!=null)return false;}
   var v=new View(seq,observed,expires,byId,actors);while(true){var old=view.get();if(old!=null&&(seq<=old.sequence||observed<old.observed))return false;if(view.compareAndSet(old,v))return true;}
  }catch(Exception|LinkageError denied){return false;}
 }
 View current(long t){var v=view.get();return Thread.currentThread()==nativeThread&&v!=null&&v.observed<=t&&t<=v.expires?v:null;}
 Marker marker(UUID id,long t){var v=current(t);return v==null?null:v.markers.get(id);}
 Actor actor(UUID id,long t){var v=current(t);return v==null?null:v.actors.get(id);}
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
