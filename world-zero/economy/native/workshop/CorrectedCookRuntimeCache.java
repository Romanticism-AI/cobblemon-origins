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
/** Independently earned actual per-grade edible credits and current Cook head. */
final class CorrectedCookRuntimeCache{
 static final String DOMAIN="origins/corrected-cook-runtime-frame/1";
 record Owner(UUID owner,List<Integer> units,String custody,long revision,String prior,CorrectedCookPaidReceipt.Progress progress,String receipt){Owner{units=List.copyOf(units);}int count(int realm,int grade){int ix=realm==1&&grade==1?0:realm==2&&grade>=1&&grade<=2?grade:realm==3&&grade>=1&&grade<=3?grade+2:-1;return ix<0?0:units.get(ix);}}
 private record View(long seq,long observed,long expires,Map<UUID,Owner> owners){}
 private final CorrectedNativeOwnerFence.Scope scope;private final UUID boot;private final Thread nativeThread;private final SecretKey key;private final AtomicReference<View> view=new AtomicReference<>();
 CorrectedCookRuntimeCache(CorrectedNativeOwnerFence.Scope s,UUID boot,Thread thread,SecretKey key){if(s==null||!s.valid()||boot==null||boot.equals(new UUID(0,0))||thread==null||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))throw new IllegalArgumentException("actual Cook custody key");scope=s;this.boot=boot;nativeThread=thread;this.key=key;}
 private static String s(JsonObject o,String k){return CorrectedRecurringToolReceipt.s(o,k);}private static long l(JsonObject o,String k){return CorrectedRecurringToolReceipt.l(o,k);}
 private static UUID u(JsonObject o,String k){String v=s(o,k);UUID id=UUID.fromString(v);if(!v.equals(id.toString())||id.equals(new UUID(0,0)))throw new IllegalArgumentException("UUID");return id;}
 private static boolean h(String v){return NativeCaptureStockReceipt.hash(v)&&!v.equals("0".repeat(64));}
 private static List<Integer> ints(JsonArray x){var a=new ArrayList<Integer>();for(var e:x)a.add(Math.toIntExact(CorrectedRecurringToolReceipt.integer(e)));return a;}
 boolean install(byte[] raw,byte[] tag){
  if(Thread.currentThread()==nativeThread||raw==null||raw.length<1||raw.length>128000||tag==null||tag.length!=32)return false;
  try{raw=raw.clone();tag=tag.clone();var mac=Mac.getInstance("HmacSHA256");mac.init(key);if(!MessageDigest.isEqual(tag,mac.doFinal(raw)))return false;
   var x=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(x.size()!=2||!DOMAIN.equals(x.get(0).getAsString())||!Arrays.equals(raw,CorrectedFrostironCommercialReceipt.canonical(x)))return false;
   var b=x.get(1).getAsJsonObject();if(!b.keySet().equals(Set.of("scope","boot","sequence","observed","expires","source","owners"))||!boot.equals(u(b,"boot")))return false;
   var sc=b.getAsJsonObject("scope");if(!sc.keySet().equals(Set.of("stage","geometry","packset","world","deployment","runtime"))||!scope.equals(new CorrectedNativeOwnerFence.Scope(u(sc,"world"),u(sc,"deployment"),s(sc,"stage"),s(sc,"geometry"),s(sc,"packset"),s(sc,"runtime"))))return false;
   long seq=l(b,"sequence"),observed=l(b,"observed"),expires=l(b,"expires");if(seq<1||observed<0||expires-observed!=20||!new CorrectedCookPaidReceipt.Scope(scope.stage(),scope.geometry(),scope.packset(),s(b,"source")).valid())return false;
   var rows=b.getAsJsonArray("owners");if(rows.size()>64)return false;var owners=new HashMap<UUID,Owner>();for(var e:rows){var o=e.getAsJsonObject();if(!o.keySet().equals(Set.of("owner","units","custody","revision","prior","progress","receipt")))return false;
    UUID id=u(o,"owner");long rev=l(o,"revision");String prior=o.get("prior").isJsonNull()?null:s(o,"prior"),receipt=o.get("receipt").isJsonNull()?null:s(o,"receipt"),custody=s(o,"custody");var units=ints(o.getAsJsonArray("units"));var p=o.getAsJsonObject("progress");if(!p.keySet().equals(Set.of("xp","first","practice"))||units.size()!=6||!h(custody))return false;
    var progress=new CorrectedCookPaidReceipt.Progress(Math.toIntExact(l(p,"xp")),ints(p.getAsJsonArray("first")),ints(p.getAsJsonArray("practice")));if(!progress.valid()||(rev==0?prior!=null||receipt!=null||!progress.equals(CorrectedCookPaidReceipt.FRESH):prior==null||!u(o,"prior").toString().equals(prior)||!h(receipt)))return false;
    if(owners.put(id,new Owner(id,units,custody,rev,prior,progress,receipt))!=null)return false;
   }
   var v=new View(seq,observed,expires,Map.copyOf(owners));while(true){var old=view.get();if(old!=null&&(seq<=old.seq||observed<old.observed))return false;if(view.compareAndSet(old,v))return true;}
  }catch(Exception|LinkageError denied){return false;}
 }
 Owner owner(UUID id,long tick){var v=view.get();return Thread.currentThread()==nativeThread&&v!=null&&v.observed<=tick&&tick<=v.expires?v.owners.get(id):null;}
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
