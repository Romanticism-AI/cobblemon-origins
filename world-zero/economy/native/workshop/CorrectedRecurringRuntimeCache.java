package origins.workshop;
import java.util.*;
import java.util.concurrent.atomic.AtomicReference;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.security.MessageDigest;
import javax.crypto.*;
import com.google.gson.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Read-only independent unspent repair receipt. Native callbacks never read
 * disk. Exact bounded scope, boot, source, expiry and canonical worker HMAC. */
final class CorrectedRecurringRuntimeCache{
 static final String DOMAIN="origins/corrected-recurring-runtime-frame/1";
 record Part(int grade,String partSha,String partIssue){}
 record Owner(UUID owner,int realm,UUID serial,String toolSha,String issueSha,int wear,int xp,List<Integer> stock,long revision,String prior,String service,String craft,Map<Integer,Part> parts){Owner{stock=List.copyOf(stock);parts=Map.copyOf(parts);}}
 private record Frame(long sequence,long observed,long expires,Map<UUID,Owner> owners){}
 private final CorrectedNativeOwnerFence.Scope scope;private final UUID boot;private final Thread nativeThread;private final SecretKey key;private final AtomicReference<Frame> view=new AtomicReference<>();
 CorrectedRecurringRuntimeCache(CorrectedNativeOwnerFence.Scope scope,UUID boot,Thread nativeThread,SecretKey key){
  if(scope==null||!scope.valid()||boot==null||boot.equals(new UUID(0,0))||nativeThread==null||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))throw new IllegalArgumentException("exact recurring read authority");
  this.scope=scope;this.boot=boot;this.nativeThread=nativeThread;this.key=key;
 }
 private static String s(JsonObject x,String k){return CorrectedRecurringToolReceipt.s(x,k);}private static long l(JsonObject x,String k){return CorrectedRecurringToolReceipt.l(x,k);}private static int n(JsonObject x,String k){return CorrectedRecurringToolReceipt.n(x,k);}
 private static UUID u(JsonObject x,String k){String v=s(x,k);UUID id=UUID.fromString(v);if(!id.toString().equals(v)||id.equals(new UUID(0,0)))throw new IllegalArgumentException("UUID");return id;}
 private static boolean h(String v){return NativeCaptureStockReceipt.hash(v)&&!v.equals("0".repeat(64));}
 boolean install(byte[] raw,byte[] tag){
  if(Thread.currentThread()==nativeThread||raw==null||raw.length<1||raw.length>128000||tag==null||tag.length!=32)return false;
  try{raw=raw.clone();tag=tag.clone();var mac=Mac.getInstance("HmacSHA256");mac.init(key);if(!MessageDigest.isEqual(tag,mac.doFinal(raw)))return false;
   var x=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(x.size()!=2||!DOMAIN.equals(x.get(0).getAsString())||!Arrays.equals(raw,CorrectedFrostironCommercialReceipt.canonical(x)))return false;
   var b=x.get(1).getAsJsonObject();if(!b.keySet().equals(Set.of("scope","boot","sequence","observed","expires","source","owners"))||!boot.equals(u(b,"boot"))||!CorrectedRecurringToolReceipt.SOURCE.equals(s(b,"source")))return false;
   var a=b.getAsJsonObject("scope");if(!a.keySet().equals(Set.of("stage","geometry","packset","world","deployment","runtime"))||!scope.equals(new CorrectedNativeOwnerFence.Scope(u(a,"world"),u(a,"deployment"),s(a,"stage"),s(a,"geometry"),s(a,"packset"),s(a,"runtime"))))return false;
   long seq=l(b,"sequence"),observed=l(b,"observed"),expires=l(b,"expires");if(seq<1||observed<0||expires-observed!=20)return false;
   var rows=b.getAsJsonArray("owners");if(rows.size()>64)return false;var owners=new HashMap<UUID,Owner>();var receipts=new HashSet<String>();
   for(var e:rows){var o=e.getAsJsonObject();if(!o.keySet().equals(Set.of("head","service","craft","parts")))return false;
    var he=o.getAsJsonObject("head");if(!he.keySet().equals(Set.of("owner","realm","serial","toolSha","issueSha","uses","xp","stock","revision","prior")))return false;
    UUID owner=u(he,"owner"),serial=u(he,"serial");int realm=n(he,"realm"),uses=n(he,"uses"),xp=n(he,"xp");long rev=l(he,"revision");String tool=s(he,"toolSha"),issue=s(he,"issueSha"),prior=s(he,"prior"),service=s(o,"service"),craft=o.get("craft").isJsonNull()?null:s(o,"craft");
    if(realm<1||realm>3||uses<0||uses>12||xp<0||rev<1||!h(tool)||!h(issue)||!h(service)||!u(he,"prior").toString().equals(prior)||craft!=null&&(realm!=1||!h(craft)))return false;
    var stock=new ArrayList<Integer>();for(var q:he.getAsJsonArray("stock"))stock.add(Math.toIntExact(CorrectedRecurringToolReceipt.integer(q)));if(stock.size()!=3)return false;
    var parts=new HashMap<Integer,Part>();for(var j:o.getAsJsonArray("parts")){var p=j.getAsJsonObject();if(!p.keySet().equals(Set.of("grade","partSha","partIssue")))return false;int grade=n(p,"grade");String sha=s(p,"partSha"),receipt=s(p,"partIssue");if(realm==1?grade!=0:grade<1||grade>3)return false;
     if(!h(receipt)||!h(sha)||!sha.equals(WorkshopNativeProjection.digest(CorrectedRecurringToolReceipt.part(realm,grade)))||!receipts.add(receipt)||parts.put(grade,new Part(grade,sha,receipt))!=null)return false;
    }
    if(owners.put(owner,new Owner(owner,realm,serial,tool,issue,uses,xp,stock,rev,prior,service,craft,parts))!=null)return false;
   }
   var next=new Frame(seq,observed,expires,Map.copyOf(owners));while(true){var old=view.get();if(old!=null&&(seq<=old.sequence||observed<old.observed))return false;if(view.compareAndSet(old,next))return true;}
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
