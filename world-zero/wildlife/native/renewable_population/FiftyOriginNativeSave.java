package origins.nativeproof;
import java.io.ByteArrayInputStream;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.*;
import java.util.*;
import javax.crypto.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
/** Explicit same-player initial origin marker write and actual saved-file verification.
 * The marker may only follow a private actual native transition observation.
 * No scoreboard writes, automatic registration or live default. */
public final class FiftyOriginNativeSave{
 static final int MAX=8*1024*1024;
 public interface Host{
   default boolean exactFrozen(class_3218 w,class_3222 a,FiftyOriginNativeObserver.Observation o){return false;}
   default Path playerdata(class_3218 w){return null;}
   default class_2487 exactInventoryNbt(class_3218 w,class_3222 a){return null;}
   default boolean stillFrozen(Ticket t){return false;}
   default boolean noEarnedHuntProfile(class_3218 w,class_3222 a,DurableProof proof){return false;}
   default boolean exactCurrentDurableProfile(class_3218 w,class_3222 a,DurableProof proof,long t){return false;}
 }
 public static final class Ticket{
   private final FiftyOriginMarker marker;private final Path dir;private final class_7225.class_7874 registry;private final Thread game;private final class_2487 inventory;
   private Ticket(FiftyOriginMarker m,Path d,class_7225.class_7874 r,Thread g,class_2487 i){marker=m;dir=d;registry=r;game=g;inventory=i.method_10553();}
   public FiftyOriginMarker marker(){return marker;}
 }
 public static final class DurableProof{
   private final FiftyOriginMarker marker;private final String fileSha;private final class_2487 originWitness;
   private DurableProof(FiftyOriginMarker m,String file,class_2487 o){marker=m;fileSha=file;originWitness=o.method_10553();}
   public class_2487 originWitness(){return originWitness.method_10553();}
   public FiftyOriginMarker marker(){return marker;}public String fileSha(){return fileSha;}
   /** External projection reviewer must independently verify exact actual saved
    * marker provenance; only typed private-constructor proof may sign. */
   public Map<String,Object> profileFields(){return Map.of("marker",marker.wire(),"markerSha",marker.digest(),"playerFileSha",fileSha);}
   public byte[] seal(SecretKey key)throws GeneralSecurityException{
     if(key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32)throw new GeneralSecurityException("independent actual origin profile key");
     var mac=Mac.getInstance("HmacSHA256");mac.init(key);return mac.doFinal(FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-DURABLE-ORIGIN-PROFILE-V1",profileFields())));
   }
 }
 public static final class CurrentProof{
   private final Map<String,Object> fields;private CurrentProof(Map<String,Object> f){fields=Map.copyOf(f);}
   public Map<String,Object> fields(){return fields;}
   public byte[] seal(SecretKey key)throws GeneralSecurityException{
     if(key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32)throw new GeneralSecurityException("independent native current profile key");
     var mac=Mac.getInstance("HmacSHA256");mac.init(key);return mac.doFinal(FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CURRENT-CHARACTER-PROFILE-V1",fields)));
   }
 }
 /** Real current actor/session and persisted marker read; historical session is not
  * silently reused after reconnect. A separately reviewed same-file proof is required. */
 public CurrentProof currentRead(class_3218 w,class_3222 a,DurableProof proof){
   if(w==null||a==null||proof==null)return null;try{
     var s=w.method_8503();var m=proof.marker;long t=w.method_8510();
     if(!FiftyRegionalAdmission.runtime(s,w)||!m.valid()||m.phase().equals("HOME")||!m.owner().equals(a.method_5667())||t<m.savedTick()||!m.equals(((AttachmentTarget)a).getAttached(type))||!host.exactCurrentDurableProfile(w,a,proof,t)||a.field_13987==null)return null;
     var f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible())return null;
     var session=a.method_45163();var conn=(class_2535)f.get(a.field_13987);
     if(!FiftyRegionalAdmission.actorIdentity(s,w,a,session,conn)||!host.exactCurrentDurableProfile(w,a,proof,t)||w.method_8510()!=t)return null;
     var scope=new FiftyRegionalAdmission.Scope(m.deployment(),m.world(),m.archive(),m.policy(),m.stage(),m.packset());
     Map<String,Object> v=new TreeMap<>();v.put("scope",scope.fields());v.put("actor",FiftyRegionalAdmission.hex(m.owner()));v.put("session",FiftyRegionalAdmission.hex(session.comp_1085()));v.put("realm",List.of("Articuno","Zapdos","Moltres").get(m.realm()-1));v.put("role",m.role());v.put("characterLevel",m.level());v.put("xp",m.xp());v.put("profileRevision",m.revision());v.put("phase",m.phase());v.put("observed",t);v.put("nativeProfileSha",m.digest());v.put("playerFileSha",proof.fileSha);
     return new CurrentProof(v);
   }catch(Exception|LinkageError denied){return null;}
 }
 /** Actual current PAID origin and independent absence of shared earned marker.
  * Corrected scope selection must be authorized separately, never by this read. */
 public CurrentProof currentFirstService(class_3218 w,class_3222 a,DurableProof proof){
   var c=currentRead(w,a,proof);if(c==null||!proof.marker().phase().equals("PAID")||!host.noEarnedHuntProfile(w,a,proof))return null;
   var fresh=currentRead(w,a,proof);return fresh!=null&&fresh.fields().equals(c.fields())&&host.noEarnedHuntProfile(w,a,proof)?fresh:null;
 }
 public record RewardProfileWire(byte[] raw,String mac){public RewardProfileWire{raw=raw.clone();}@Override public byte[] raw(){return raw.clone();}}
 /** First-service PAID is the only exact origin permitted to seed reward revision one.
  * Requires actual current authenticated origin, durable same-file proof and independent absence of earned attachment. */
 public RewardProfileWire rewardFirstServiceProfile(class_3218 w,class_3222 a,DurableProof proof,SecretKey key)throws GeneralSecurityException{
   if(key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))return null;
   var current=currentRead(w,a,proof);if(current==null||!proof.marker().phase().equals("PAID")||!host.noEarnedHuntProfile(w,a,proof))return null;
   var m=proof.marker();var fields=new TreeMap<String,Object>();
   for(String k:List.of("scope","actor","session","role","xp","observed","nativeProfileSha"))fields.put(k,current.fields().get(k));
   fields.put("realm",List.of("articuno","zapdos","moltres").get(m.realm()-1));fields.put("level",m.level());fields.put("points",m.points());fields.put("talents",m.talents());fields.put("milestones",0);fields.put("revision",0);fields.put("originRevision",m.revision());fields.put("nativeFileSha",proof.fileSha());
   var raw=FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-DUNGEON-REWARD-PROFILE-V1",fields));var mac=Mac.getInstance("HmacSHA256");mac.init(key);
   if(currentRead(w,a,proof)==null||!host.noEarnedHuntProfile(w,a,proof))return null;
   return new RewardProfileWire(raw,HexFormat.of().formatHex(mac.doFinal(raw)));
 }
 private final Host host;private final AttachmentType<FiftyOriginMarker> type;private final Method save;
 private FiftyOriginNativeSave(Host host,AttachmentType<FiftyOriginMarker> type,Method save){this.host=host;this.type=type;this.save=save;}
 static boolean descriptor(AttachmentType<FiftyOriginMarker> t){return t!=null&&t.identifier().toString().equals(FiftyOriginMarker.ID)&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==FiftyOriginMarker.CODEC;}
 public static FiftyOriginNativeSave candidate(boolean requested,Host h,AttachmentType<FiftyOriginMarker> t)throws ReflectiveOperationException{
   if(!requested)return null;if(h==null||!descriptor(t))throw new IllegalArgumentException("exact independently reviewed origin save authority");
   var method=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);
   if(method.getReturnType()!=Void.TYPE||!method.trySetAccessible())throw new IllegalStateException("native save ABI changed");
   return new FiftyOriginNativeSave(h,t,method);
 }
 private static class_1799[] liveInventory(class_3222 p){var a=new class_1799[41];for(int i=0;i<41;i++)a[i]=p.method_31548().method_5438(i).method_7972();return a;}
 private static boolean safe(Path p)throws Exception{return p!=null&&p.isAbsolute()&&p.equals(p.normalize())&&p.getFileName().toString().equals("playerdata")&&p.equals(p.toRealPath())&&Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS);}
 public Ticket beginNativeSave(class_3218 w,class_3222 a,FiftyOriginNativeObserver.Observation o)throws Exception{
   if(w==null||a==null||o==null||o.actor()!=a||o.session()!=a.method_45163()||!o.after().follows(o.before())||!o.after().owner().equals(a.method_5667()))return null;
   var s=w.method_8503();if(!FiftyRegionalAdmission.runtime(s,w)||!host.exactFrozen(w,a,o)||!FiftyOriginNativeObserver.sameInventory(o.inventory(),liveInventory(a)))return null;
   var actor=(AttachmentTarget)a;if(!Objects.equals(actor.getAttached(type),o.before()))return null;
   Path dir=host.playerdata(w);var inv=host.exactInventoryNbt(w,a);if(!safe(dir)||inv==null||!inv.method_10573("Inventory",9)||!inv.method_10573("SelectedItemSlot",3))return null;
   var ticket=new Ticket(o.after(),dir,w.method_30349(),Thread.currentThread(),inv);
   if(!host.stillFrozen(ticket)||!host.exactFrozen(w,a,o))return null;
   actor.setAttached(type,o.after());if(!o.after().equals(actor.getAttached(type))||!host.stillFrozen(ticket))throw new IllegalStateException("uncertain origin marker write; keep held");
   save.invoke(s.method_3760(),a);return ticket;
 }
 static FiftyOriginMarker extract(class_2487 root,AttachmentType<FiftyOriginMarker> t,class_7225.class_7874 reg){
   if(root==null||!descriptor(t)||reg==null||!root.method_10573("fabric:attachments",10))return null;
   var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(FiftyOriginMarker.ID,10))return null;
   var one=new class_2487();one.method_10566(FiftyOriginMarker.ID,holder.method_10580(FiftyOriginMarker.ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",one);
   var decoded=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object value=decoded==null?null:decoded.get(t);return value instanceof FiftyOriginMarker p&&p.valid()?p:null;
 }
 static boolean exactSaved(class_2487 root,FiftyOriginMarker marker,class_2487 inventory){
   return root!=null&&marker!=null&&inventory!=null&&root.method_10573("DataVersion",3)&&root.method_10550("DataVersion")==3955&&root.method_25928("UUID")&&root.method_25926("UUID").equals(marker.owner())
     &&root.method_10573("Inventory",9)&&inventory.method_10573("Inventory",9)&&root.method_10580("Inventory").equals(inventory.method_10580("Inventory"))
     &&root.method_10573("SelectedItemSlot",3)&&inventory.method_10573("SelectedItemSlot",3)&&root.method_10550("SelectedItemSlot")==inventory.method_10550("SelectedItemSlot");
 }
 public DurableProof verifyOffThread(Ticket ticket)throws Exception{
   if(ticket==null||Thread.currentThread()==ticket.game||!host.stillFrozen(ticket)||!safe(ticket.dir))return null;
   Path p=ticket.dir.resolve(ticket.marker.owner()+".dat");if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||!p.equals(p.toRealPath())||((Number)Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)).longValue()!=1)return null;
   var before=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(before.fileKey()==null||before.size()<1||before.size()>MAX)return null;
   byte[] raw;try(var ch=FileChannel.open(p,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);if(ch.size()!=before.size())return null;var b=ByteBuffer.allocate((int)before.size());while(b.hasRemaining())if(ch.read(b)<0)return null;raw=b.array();}
   try(var dir=FileChannel.open(ticket.dir,StandardOpenOption.READ)){dir.force(true);}
   var after=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!before.fileKey().equals(after.fileKey())||before.size()!=after.size()||!before.lastModifiedTime().equals(after.lastModifiedTime())||!Arrays.equals(raw,Files.readAllBytes(p)))return null;
   var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(MAX));
   if(!exactSaved(root,ticket.marker,ticket.inventory)||!ticket.marker.equals(extract(root,type,ticket.registry))||!host.stillFrozen(ticket))return null;
   return new DurableProof(ticket.marker,FiftyStage33NativeInventory.sha(raw),root.method_10562("fabric:attachments").method_10562(FiftyOriginMarker.ID));
 }
}
