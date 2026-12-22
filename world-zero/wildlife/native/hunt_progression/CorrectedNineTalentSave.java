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
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
/** Actual same-file talent attachment, stock per-player save and durable readback.
 * Off until an independent authenticated current profile, frozen TALENT seat and legacy OFF host. */
final class CorrectedNineTalentSave {

 static final int LIMIT=8*1024*1024;
 record Ticket(CorrectedNineTalentBudget.Mark mark,FiftyHuntXpPersistentProfile base,class_2487 witness,Path directory,class_7225.class_7874 registry,Thread gameThread,long committedTick,CorrectedNativeOwnerFence.WriteToken token){
  Ticket{witness=witness.method_10553();}public class_2487 witness(){return witness.method_10553();}
 }
 static final class Durable {
  private final CorrectedNineTalentBudget.Mark mark;private final String sha;private final long committedTick;
  private Durable(CorrectedNineTalentBudget.Mark m,String s,long t){mark=m;sha=s;committedTick=t;}
  CorrectedNineTalentBudget.Mark mark(){return mark;}String sha(){return sha;}long committedTick(){return committedTick;}
 }
 interface Host{
  boolean independentlyExactCurrentProfile(class_3218 w,class_3222 p,CorrectedNineTalentBudget.Mark m,FiftyHuntXpPersistentProfile base);
  boolean legacyTalentWriterOff(class_3218 w,class_3222 p);
  boolean priorSettled(class_3218 w,class_3222 p,CorrectedNineTalentBudget.Mark previous);
  boolean stillFrozen(Ticket ticket);
  class_2487 witness(class_3218 w,class_3222 p);
  Path playerdata(class_3218 w);
  void quarantine(class_3218 w,class_3222 p,CorrectedNineTalentBudget.Mark m);
 }
 private final CorrectedNativeOwnerFence fence;private final Host host;private final AttachmentType<CorrectedNineTalentBudget.Mark> type;private final AttachmentType<FiftyHuntXpPersistentProfile> profileType;private final CorrectedNineTalentBudget.Book book;private final Method save;
 private CorrectedNineTalentSave(CorrectedNativeOwnerFence f,Host h,AttachmentType<CorrectedNineTalentBudget.Mark> t,AttachmentType<FiftyHuntXpPersistentProfile> p,CorrectedNineTalentBudget.Book b,Method s){fence=f;host=h;type=t;profileType=p;book=b;save=s;}
 static CorrectedNineTalentSave candidate(boolean on,CorrectedNativeOwnerFence f,Host h,AttachmentType<CorrectedNineTalentBudget.Mark> type,AttachmentType<FiftyHuntXpPersistentProfile> profile,CorrectedNineTalentBudget.Book book)throws Exception{
  if(!on)return new CorrectedNineTalentSave(null,null,null,null,null,null);
  if(f==null||h==null||!descriptor(type)||!FiftyHuntXpNativeSave.descriptor(profile)||book==null)throw new IllegalStateException("no independently reviewed nine-talent host");
  var save=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(save.getReturnType()!=Void.TYPE||!save.trySetAccessible())throw new IllegalStateException("native player save ABI");
  return new CorrectedNineTalentSave(f,h,type,profile,book,save);
 }
 static boolean descriptor(AttachmentType<CorrectedNineTalentBudget.Mark> t){return t!=null&&CorrectedNineTalentBudget.ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CorrectedNineTalentBudget.CODEC;}
 static CorrectedNineTalentBudget.Mark extract(class_2487 root,AttachmentType<CorrectedNineTalentBudget.Mark> t,class_7225.class_7874 reg){
  if(root==null||reg==null||!descriptor(t)||!root.method_10573("fabric:attachments",10))return null;var holder=root.method_10562("fabric:attachments");if(holder.method_10541().contains(Stage33NineTalentBudget.ID)||!holder.method_10573(CorrectedNineTalentBudget.ID,10))return null;
  var only=new class_2487();only.method_10566(CorrectedNineTalentBudget.ID,holder.method_10580(CorrectedNineTalentBudget.ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);
  var decoded=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object value=decoded==null?null:decoded.get(t);
  return value instanceof CorrectedNineTalentBudget.Mark m&&CorrectedNineTalentBudget.valid(m)?m:null;
 }
 static class_2487 fixture(class_2487 root,CorrectedNineTalentBudget.Mark m,AttachmentType<CorrectedNineTalentBudget.Mark> t,class_7225.class_7874 reg){
  if(!descriptor(t)||!CorrectedNineTalentBudget.valid(m))throw new IllegalArgumentException("exact fixture");
  var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(t,m);var temp=new class_2487();AttachmentSerializingImpl.serializeAttachmentData(temp,reg,map);
  var holder=temp.method_10562("fabric:attachments");if(!holder.method_10573(CorrectedNineTalentBudget.ID,10))throw new IllegalStateException("serializer omitted talent");
  var copy=root.method_10553();var all=copy.method_10562("fabric:attachments");all.method_10566(CorrectedNineTalentBudget.ID,holder.method_10580(CorrectedNineTalentBudget.ID));copy.method_10566("fabric:attachments",all);
  if(!m.equals(extract(copy,t,reg)))throw new IllegalStateException("native talent roundtrip");return copy;
 }
 static Durable readback(Ticket t,AttachmentType<CorrectedNineTalentBudget.Mark> type,AttachmentType<FiftyHuntXpPersistentProfile> profile,CorrectedNineTalentBudget.Book book,Host host)throws Exception{
  if(t==null||host==null||Thread.currentThread()==t.gameThread||t.committedTick<t.mark.choice().tick()||t.committedTick-t.mark.choice().tick()>40||!descriptor(type)||!FiftyHuntXpNativeSave.descriptor(profile)||!CorrectedNineTalentBudget.base(t.mark,t.base,CorrectedNineTalentBudget.profileSha(t.base),true,book)||!host.stillFrozen(t))return null;
  var d=t.directory;if(d==null||!d.isAbsolute()||!d.equals(d.normalize())||!"playerdata".equals(d.getFileName().toString())||!d.toRealPath().equals(d)||!Files.isDirectory(d,LinkOption.NOFOLLOW_LINKS))return null;
  var file=d.resolve(t.mark.scope().owner()+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var pre=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(pre.fileKey()==null||pre.size()<1||pre.size()>LIMIT)return null;byte[] raw;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);if(ch.size()!=pre.size())return null;var buf=ByteBuffer.allocate((int)pre.size());while(buf.hasRemaining())if(ch.read(buf)<0)return null;if(ch.size()!=pre.size())return null;raw=buf.array();}
  try(var dir=FileChannel.open(d,StandardOpenOption.READ)){dir.force(true);}
  var post=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!pre.fileKey().equals(post.fileKey())||pre.size()!=post.size()||!pre.lastModifiedTime().equals(post.lastModifiedTime())||!Arrays.equals(raw,Files.readAllBytes(file))||!host.stillFrozen(t))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(LIMIT));
  var actualOther=root.method_10562("fabric:attachments").method_10553();var beforeOther=t.witness.method_10562("fabric:attachments").method_10553();actualOther.method_10551(CorrectedNineTalentBudget.ID);beforeOther.method_10551(CorrectedNineTalentBudget.ID);
  return actualOther.equals(beforeOther)&&FiftyHuntXpNativeSave.ownAndInventory(root,t.base,t.witness)&&t.base.equals(FiftyHuntXpNativeSave.extract(root,profile,t.registry))&&t.mark.equals(extract(root,type,t.registry))&&host.stillFrozen(t)?new Durable(t.mark,CorrectedNineTalentBudget.sha(raw),t.committedTick):null;
 }
 Ticket begin(class_3218 w,class_3222 p,CorrectedNineTalentBudget.Mark mark)throws Exception{
  if(host==null||w==null||p==null||!CorrectedNineTalentBudget.valid(mark)||!p.method_5667().equals(mark.scope().owner()))return null;var s=w.method_8503();
  if(!s.method_18854()||!s.method_3828()||!s.method_43500()||s.method_3724()||p.method_37908()!=w||!p.method_5805()||p.method_31481()||s.method_3760().method_14602(p.method_5667())!=p)return null;
  var session=p.method_45163();if(session==null||session.method_51466()||!mark.scope().session().equals(session.comp_1085())||w.method_8510()<mark.choice().tick()||w.method_8510()-mark.choice().tick()>40)return null;
  var actor=(AttachmentTarget)p;var base=actor.getAttached(profileType);var before=actor.getAttached(type);
  if(!CorrectedNineTalentBudget.previous(before,mark)||!CorrectedNineTalentBudget.base(mark,base,CorrectedNineTalentBudget.profileSha(base),host.legacyTalentWriterOff(w,p),book)||!host.priorSettled(w,p,before))return null;
  var witness=host.witness(w,p);var d=host.playerdata(w);if(witness==null||d==null||!FiftyHuntXpNativeSave.ownAndInventory(witness,base,witness)||witness.method_10562("fabric:attachments").method_10541().contains(Stage33NineTalentBudget.ID)||!Stage33OwnerFreezeHooks.installedCorrectedExact(s,fence)||!host.independentlyExactCurrentProfile(w,p,mark,base)||!host.independentlyExactCurrentProfile(w,p,mark,base))return null;
  var token=fence.claim(p,"TALENT",mark.scope().nonce(),CorrectedNineTalentBudget.sha(CorrectedNineTalentBudget.wire(mark,null)));
  if(token==null)return null;var plan=token.plan();
  if(!plan.stage().equals(mark.scope().stage())||!plan.geometry().equals(mark.scope().geometry())||!plan.packset().equals(mark.scope().packset())||!plan.world().equals(mark.scope().world())||!plan.deployment().equals(mark.scope().deployment())||!plan.session().equals(mark.scope().session())||plan.observed()!=mark.choice().tick()){fence.quarantine(token);return null;}
  var ticket=new Ticket(mark,base,witness,d,w.method_30349(),Thread.currentThread(),w.method_8510(),token);
  if(!fence.stillFrozen(token)||!host.stillFrozen(ticket)||!host.legacyTalentWriterOff(w,p)||!base.equals(actor.getAttached(profileType))||!Objects.equals(before,actor.getAttached(type))){fence.quarantine(token);host.quarantine(w,p,mark);return null;}
  try{actor.setAttached(type,mark);if(!mark.equals(actor.getAttached(type))||!base.equals(actor.getAttached(profileType))||(!fence.stillFrozen(token)||!host.stillFrozen(ticket)))throw new IllegalStateException("uncertain native talent attachment");save.invoke(s.method_3760(),p);return ticket;}
  catch(Exception|LinkageError uncertain){fence.quarantine(token);host.quarantine(w,p,mark);throw uncertain;}
 }
 Durable verify(Ticket ticket)throws Exception{if(host==null||ticket==null||!fence.stillFrozen(ticket.token()))return null;var result=readback(ticket,type,profileType,book,host);return result!=null&&fence.stillFrozen(ticket.token())?result:null;}
 static byte[] seal(Durable exact,SecretKey key)throws Exception{
  if(exact==null||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))return null;
  var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update("origins/corrected-woodland-nine-talent/1\0".getBytes(java.nio.charset.StandardCharsets.US_ASCII));return mac.doFinal(CorrectedNineTalentBudget.wire(exact.mark,exact.sha,exact.committedTick));
 }
}
