package origins.huntxp;
import java.io.ByteArrayInputStream;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
/** Actual same-file talent attachment, stock per-player save and durable readback.
 * Off until an independent authenticated current profile, frozen TALENT seat and legacy OFF host. */
final class Stage33NineTalentSave {
 static final String ACTIVE_RUNTIME=null;
 static final int LIMIT=8*1024*1024;
 record Ticket(Stage33NineTalentBudget.Mark mark,FiftyHuntXpPersistentProfile base,class_2487 witness,Path directory,class_7225.class_7874 registry,Thread gameThread,long committedTick){
  Ticket{witness=witness.method_10553();}public class_2487 witness(){return witness.method_10553();}
 }
 static final class Durable {
  private final Stage33NineTalentBudget.Mark mark;private final String sha;private final long committedTick;
  private Durable(Stage33NineTalentBudget.Mark m,String s,long t){mark=m;sha=s;committedTick=t;}
  Stage33NineTalentBudget.Mark mark(){return mark;}String sha(){return sha;}long committedTick(){return committedTick;}
 }
 interface Host{
  boolean exactFrozenStarted(class_3218 w,class_3222 p,Stage33NineTalentBudget.Mark m,FiftyHuntXpPersistentProfile base,String runtime);
  boolean legacyTalentWriterOff(class_3218 w,class_3222 p);
  boolean priorSettled(class_3218 w,class_3222 p,Stage33NineTalentBudget.Mark previous);
  boolean stillFrozen(Ticket ticket);
  class_2487 witness(class_3218 w,class_3222 p);
  Path playerdata(class_3218 w);
  void quarantine(class_3218 w,class_3222 p,Stage33NineTalentBudget.Mark m);
 }
 private final Host host;private final AttachmentType<Stage33NineTalentBudget.Mark> type;private final AttachmentType<FiftyHuntXpPersistentProfile> profileType;private final Stage33NineTalentBudget.Book book;private final Method save;
 private Stage33NineTalentSave(Host h,AttachmentType<Stage33NineTalentBudget.Mark> t,AttachmentType<FiftyHuntXpPersistentProfile> p,Stage33NineTalentBudget.Book b,Method s){host=h;type=t;profileType=p;book=b;save=s;}
 static Stage33NineTalentSave candidate(boolean on,Host h,AttachmentType<Stage33NineTalentBudget.Mark> type,AttachmentType<FiftyHuntXpPersistentProfile> profile,Stage33NineTalentBudget.Book book)throws Exception{
  if(!on)return new Stage33NineTalentSave(null,null,null,null,null);
  if(ACTIVE_RUNTIME==null||h==null||!descriptor(type)||!FiftyHuntXpNativeSave.descriptor(profile)||book==null)throw new IllegalStateException("no independently reviewed nine-talent host");
  var save=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(save.getReturnType()!=Void.TYPE||!save.trySetAccessible())throw new IllegalStateException("native player save ABI");
  return new Stage33NineTalentSave(h,type,profile,book,save);
 }
 static boolean descriptor(AttachmentType<Stage33NineTalentBudget.Mark> t){return t!=null&&Stage33NineTalentBudget.ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==Stage33NineTalentBudget.CODEC;}
 static Stage33NineTalentBudget.Mark extract(class_2487 root,AttachmentType<Stage33NineTalentBudget.Mark> t,class_7225.class_7874 reg){
  if(root==null||reg==null||!descriptor(t)||!root.method_10573("fabric:attachments",10))return null;var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(Stage33NineTalentBudget.ID,10))return null;
  var only=new class_2487();only.method_10566(Stage33NineTalentBudget.ID,holder.method_10580(Stage33NineTalentBudget.ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);
  var decoded=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object value=decoded==null?null:decoded.get(t);
  return value instanceof Stage33NineTalentBudget.Mark m&&Stage33NineTalentBudget.valid(m)?m:null;
 }
 static class_2487 fixture(class_2487 root,Stage33NineTalentBudget.Mark m,AttachmentType<Stage33NineTalentBudget.Mark> t,class_7225.class_7874 reg){
  if(!descriptor(t)||!Stage33NineTalentBudget.valid(m))throw new IllegalArgumentException("exact fixture");
  var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(t,m);var temp=new class_2487();AttachmentSerializingImpl.serializeAttachmentData(temp,reg,map);
  var holder=temp.method_10562("fabric:attachments");if(!holder.method_10573(Stage33NineTalentBudget.ID,10))throw new IllegalStateException("serializer omitted talent");
  var copy=root.method_10553();var all=copy.method_10562("fabric:attachments");all.method_10566(Stage33NineTalentBudget.ID,holder.method_10580(Stage33NineTalentBudget.ID));copy.method_10566("fabric:attachments",all);
  if(!m.equals(extract(copy,t,reg)))throw new IllegalStateException("native talent roundtrip");return copy;
 }
 static Durable readback(Ticket t,AttachmentType<Stage33NineTalentBudget.Mark> type,AttachmentType<FiftyHuntXpPersistentProfile> profile,Stage33NineTalentBudget.Book book,Host host)throws Exception{
  if(t==null||host==null||Thread.currentThread()==t.gameThread||t.committedTick<t.mark.choice().tick()||t.committedTick-t.mark.choice().tick()>40||!descriptor(type)||!FiftyHuntXpNativeSave.descriptor(profile)||!Stage33NineTalentBudget.base(t.mark,t.base,Stage33NineTalentBudget.profileSha(t.base),true,book)||!host.stillFrozen(t))return null;
  var d=t.directory;if(d==null||!d.isAbsolute()||!d.equals(d.normalize())||!"playerdata".equals(d.getFileName().toString())||!d.toRealPath().equals(d)||!Files.isDirectory(d,LinkOption.NOFOLLOW_LINKS))return null;
  var file=d.resolve(t.mark.scope().owner()+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var pre=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(pre.fileKey()==null||pre.size()<1||pre.size()>LIMIT)return null;byte[] raw;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);if(ch.size()!=pre.size())return null;var buf=ByteBuffer.allocate((int)pre.size());while(buf.hasRemaining())if(ch.read(buf)<0)return null;if(ch.size()!=pre.size())return null;raw=buf.array();}
  try(var dir=FileChannel.open(d,StandardOpenOption.READ)){dir.force(true);}
  var post=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!pre.fileKey().equals(post.fileKey())||pre.size()!=post.size()||!pre.lastModifiedTime().equals(post.lastModifiedTime())||!Arrays.equals(raw,Files.readAllBytes(file))||!host.stillFrozen(t))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(LIMIT));
  return FiftyHuntXpNativeSave.ownAndInventory(root,t.base,t.witness)&&t.base.equals(FiftyHuntXpNativeSave.extract(root,profile,t.registry))&&t.mark.equals(extract(root,type,t.registry))&&host.stillFrozen(t)?new Durable(t.mark,Stage33NineTalentBudget.sha(raw),t.committedTick):null;
 }
 Ticket begin(class_3218 w,class_3222 p,Stage33NineTalentBudget.Mark mark)throws Exception{
  if(host==null||w==null||p==null||!Stage33NineTalentBudget.valid(mark)||!p.method_5667().equals(mark.scope().owner()))return null;var s=w.method_8503();
  if(!s.method_18854()||!s.method_3828()||!s.method_43500()||s.method_3724()||p.method_37908()!=w||!p.method_5805()||p.method_31481()||s.method_3760().method_14602(p.method_5667())!=p)return null;
  var session=p.method_45163();if(session==null||session.method_51466()||!mark.scope().session().equals(session.comp_1085())||w.method_8510()<mark.choice().tick()||w.method_8510()-mark.choice().tick()>40)return null;
  var actor=(AttachmentTarget)p;var base=actor.getAttached(profileType);var before=actor.getAttached(type);
  if(!Stage33NineTalentBudget.previous(before,mark)||!Stage33NineTalentBudget.base(mark,base,Stage33NineTalentBudget.profileSha(base),host.legacyTalentWriterOff(w,p),book)||!host.priorSettled(w,p,before))return null;
  var witness=host.witness(w,p);var d=host.playerdata(w);if(witness==null||d==null||!FiftyHuntXpNativeSave.ownAndInventory(witness,base,witness))return null;
  var ticket=new Ticket(mark,base,witness,d,w.method_30349(),Thread.currentThread(),w.method_8510());
  if(!host.exactFrozenStarted(w,p,mark,base,ACTIVE_RUNTIME))return null;
  if(!host.stillFrozen(ticket)||!host.legacyTalentWriterOff(w,p)||!base.equals(actor.getAttached(profileType))||!Objects.equals(before,actor.getAttached(type))){host.quarantine(w,p,mark);return null;}
  try{actor.setAttached(type,mark);if(!mark.equals(actor.getAttached(type))||!base.equals(actor.getAttached(profileType))||!host.stillFrozen(ticket))throw new IllegalStateException("uncertain native talent attachment");save.invoke(s.method_3760(),p);return ticket;}
  catch(Exception|LinkageError uncertain){host.quarantine(w,p,mark);throw uncertain;}
 }
 Durable verify(Ticket ticket)throws Exception{return host==null?null:readback(ticket,type,profileType,book,host);}
 static byte[] seal(Durable exact,SecretKey key)throws Exception{
  if(exact==null||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))return null;
  var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update("origins/stage33-nine-talent/1\0".getBytes(java.nio.charset.StandardCharsets.US_ASCII));return mac.doFinal(Stage33NineTalentBudget.wire(exact.mark,exact.sha,exact.committedTick));
 }
}
