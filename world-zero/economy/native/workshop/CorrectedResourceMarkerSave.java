package origins.workshop;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.util.*;
import com.google.gson.Gson;
import net.minecraft.*;
/** Actual exact interaction entity-region true flush + immutable readback. OFF. */
final class CorrectedResourceMarkerSave{
 static final String NATIVE="origins/corrected-native-resource-marker-saved/1";

 interface Host{
  boolean exactObservedInsertionStillFrozen(class_3218 w,CorrectedResourceMarkerHost.Seat s,long inserted,class_8150 m);
  Path exactEntityDirectory(class_3218 w);
  boolean stillFrozen(Ticket ticket);
 }
 static final class Ticket{
  private final CorrectedResourceMarkerHost.Seat seat;private final long inserted;private final Path dir;private final Thread nativeThread;
  private Ticket(CorrectedResourceMarkerHost.Seat s,long i,Path d){seat=s;inserted=i;dir=d;nativeThread=Thread.currentThread();}
 }
 static Ticket flush(CorrectedResourceMarkerHost marker,Host host,class_3218 w,CorrectedResourceMarkerHost.Seat s,byte[] tag,long inserted,class_8150 m){
  if(marker==null||host==null||w==null||s==null||m==null)return null;
  try{
   if(!w.method_8503().method_18854()||inserted<s.issued()||inserted>w.method_8510()||w.method_8510()>s.expires()||!marker.currentInserted(w,s,tag,m)||!host.exactObservedInsertionStillFrozen(w,s,inserted,m))return null;
   Path dir=host.exactEntityDirectory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"entities".equals(dir.getFileName().toString()))return null;
   w.method_14176(null,true,false);
   if(!marker.currentInserted(w,s,tag,m)||!host.exactObservedInsertionStillFrozen(w,s,inserted,m))return null;
   return new Ticket(s,inserted,dir);
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 static String sha(byte[] b){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}catch(Exception e){throw new IllegalStateException(e);}}
 static final class Proof{
  private final Ticket t;private final String file,entity;
  private Proof(Ticket t,String f,String e){this.t=t;file=f;entity=e;}
  byte[] canonical(){return wire(t.seat,t.inserted,file,entity);}
  byte[] seal(byte[] key)throws Exception{return sign(canonical(),key);}
 }
 static byte[] wire(CorrectedResourceMarkerHost.Seat s,long inserted,String file,String entity){var m=new TreeMap<String,Object>();m.put("schema",NATIVE);m.put("source",s.source());m.put("seatSha",sha(s.canonical()));m.put("marker",s.marker().toString());var g=CorrectedResourceMarkerHost.shape(s.kind(),s.site());m.put("kind",s.kind());m.put("site",s.site());m.put("tag",g.tag());m.put("position",g.food()?List.of(g.x(),(int)g.y(),g.z()):List.of(g.x(),g.y(),g.z()));m.put("width",g.width());m.put("height",g.height());m.put("response",true);m.put("inserted",inserted);m.put("entityFileSha",file);m.put("entitySha",entity);return new Gson().toJson(m).getBytes(StandardCharsets.US_ASCII);}
 static byte[] sign(byte[] raw,byte[] key)throws Exception{if(key==null||key.length!=32||Arrays.equals(key,new byte[32]))throw new IllegalArgumentException("independent saved marker key");var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(key,"HmacSHA256"));mac.update((NATIVE+"\0").getBytes(StandardCharsets.US_ASCII));return mac.doFinal(raw);}
 static Proof readback(Ticket t,Host h)throws Exception{
  if(t==null||h==null||Thread.currentThread()==t.nativeThread||!h.stillFrozen(t))return null;var dir=t.dir;if(!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  var g=CorrectedResourceMarkerHost.shape(t.seat.kind(),t.seat.site());Path file=dir.resolve("r."+Math.floorDiv(g.cx(),32)+"."+Math.floorDiv(g.cz(),32)+".mca");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var a=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(a.fileKey()==null||a.size()<8192||a.size()>64L*1024*1024)return null;byte[] bytes;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)a.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=a.size())return null;bytes=b.array();}
  try(var ch=FileChannel.open(dir,StandardOpenOption.READ)){ch.force(true);}var b=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!a.fileKey().equals(b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(file))||!h.stillFrozen(t))return null;
  var e=readImmutable(bytes,t.seat);return e==null||!h.stillFrozen(t)?null:new Proof(t,sha(bytes),sha(e.toString().getBytes(StandardCharsets.UTF_8)));
 }
 static boolean atSite(class_2487 m,CorrectedResourceMarkerHost.Shape g){var p=m.method_10580("Pos");if(!(p instanceof class_2499 l)||l.size()!=3||l.method_10601()!=6)return false;double x=l.method_10611(0)-g.x(),y=l.method_10611(1)-g.y(),z=l.method_10611(2)-g.z();return x*x+y*y+z*z<=.04*.04;}
 static boolean marker(class_2487 m,UUID id,CorrectedResourceMarkerHost.Shape g){
  if(!"minecraft:interaction".equals(m.method_10558("id"))||!m.method_25928("UUID")||!id.equals(m.method_25926("UUID"))||!atSite(m,g)||!m.method_10573("width",5)||m.method_10583("width")!=g.width()||!m.method_10573("height",5)||m.method_10583("height")!=g.height()||!m.method_10573("response",1)||!m.method_10577("response")||m.method_10545("attack")||m.method_10545("interaction"))return false;
  return m.method_10580("Tags") instanceof class_2499 l&&l.size()==1&&g.tag().equals(l.method_10608(0));
 }
 static boolean conflicting(class_2487 m,CorrectedResourceMarkerHost.Shape g){if(!"minecraft:interaction".equals(m.method_10558("id")))return false;if(atSite(m,g))return true;if(!(m.method_10580("Tags") instanceof class_2499 l))return false;for(int i=0;i<l.size();i++)if(g.tag().equals(l.method_10608(i)))return true;return false;}
 static class_2487 readImmutable(byte[] bytes,CorrectedResourceMarkerHost.Seat seat)throws Exception{
  if(seat==null||!seat.valid())return null;UUID id=seat.marker();var g=CorrectedResourceMarkerHost.shape(seat.kind(),seat.site());int CX=g.cx(),CZ=g.cz();
  if(bytes==null||bytes.length<8192||!CorrectedResourceMarkerHost.uuid(id))return null;int i=Math.floorMod(CX,32)+32*Math.floorMod(CZ,32);int loc=ByteBuffer.wrap(bytes).getInt(i*4);long offset=4096L*(loc>>>8);if(offset<8192||offset+5>bytes.length||(bytes[(int)offset+4]&128)!=0)return null;
  var tmp=Files.createTempDirectory("origins-corrected-lockbank-immutable-");Path copy=tmp.resolve("r."+Math.floorDiv(CX,32)+"."+Math.floorDiv(CZ,32)+".mca");class_2487 found=null;
  try{Files.write(copy,bytes,StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE);try(var region=new class_2861(new class_9240("origins-corrected-lockbank-readonly",class_1937.field_25179,"entities"),copy,tmp,false)){
   var pos=new class_1923(CX,CZ);if(!region.method_21879(pos))return null;try(var stream=region.method_21873(pos)){if(stream==null)return null;var root=class_2507.method_10625(stream,class_2505.method_53899(8*1024*1024));if(root.method_10550("DataVersion")!=3955||!root.method_10573("Position",11)||!Arrays.equals(root.method_10561("Position"),new int[]{CX,CZ})||!(root.method_10580("Entities") instanceof class_2499 list)||list.size()>4096)return null;
    for(var n:list){if(!(n instanceof class_2487 m))return null;if(m.method_25928("UUID")&&id.equals(m.method_25926("UUID"))){if(found!=null||!marker(m,id,g))return null;found=m;}else if(conflicting(m,g))return null;}
   }}return found;
  }finally{Files.deleteIfExists(copy);Files.deleteIfExists(tmp);}
 }
 private CorrectedResourceMarkerSave(){}
}
