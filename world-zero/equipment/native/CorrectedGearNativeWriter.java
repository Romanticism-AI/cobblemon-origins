package origins.equipment;

import java.io.ByteArrayInputStream;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_1799;
import net.minecraft.class_2505;
import net.minecraft.class_2507;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3324;
import net.minecraft.class_7225;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
import origins.nativeproof.Full43RuntimeCodeWitness;
import origins.partybond.root.CorrectedSignatureAffinityWitness;

/** Concrete corrected Woodland craft/equip writer, not registered. One corrected owner token,
 * native-thread mutation+save, off-thread forced primary readback, distinct receipt/profile. */
final class CorrectedGearNativeWriter{
 interface Host{
  boolean exactWriterDeployment(CorrectedNativeOwnerFence.Scope scope,Full43RuntimeCodeWitness.Witness code);
  /** Independent durable host has enabled exact frame-debit journal and atomically forwards companion. */
  default boolean exactFrameDebitJournal(CorrectedNativeOwnerFence.Scope scope,String recipeIndex,String schema){return false;}
  /** Recheck actual settled profession/source credits for the projected exact per-grade debit before write. */
  default boolean exactCreditedFrameDebit(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m,CorrectedGearFrameDebit.Detail materials){return false;}
  boolean exactCorrectedRequest(class_3218 world,class_3222 p,CorrectedGearReceipt.Mark m,String intent);
  boolean legacyMetadataAbsent(class_3218 world,class_3222 p);
  boolean priorSettled(class_3218 world,class_3222 p,CorrectedGearReceipt.Mark prior,CorrectedGearReceipt.Mark next);
  default boolean priorAllSettled(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark prior,CorrectedSignatureCraftReceipt.Mark signature,CorrectedGearReceipt.Mark next){return signature==null&&priorSettled(w,p,prior,next);}
  default CorrectedSignatureAffinityWitness signatureAffinity(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m){return null;}
  default CorrectedSignatureAffinityWitness retainedSignatureMoveAffinity(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m,CorrectedNativeOwnerFence.WriteToken claim){return null;}
  default Stage33CompleteSignatureVisualFactory.Seat completeSignatureSeat(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m){return null;}
  boolean freshVirtualInventory(class_3218 world,class_3222 p,CorrectedGearReceipt.Mark mark);
  Stage33GearSlotProjection.Authority correctedTitles(class_3218 world,class_3222 p,CorrectedGearReceipt.Mark mark);
  default Stage33GearSlotProjection.Authority retainedTitles(class_3218 world,class_3222 p,CorrectedGearReceipt.Mark mark,CorrectedNativeOwnerFence.WriteToken claimed){return null;}
  CorrectedGearAdmissionProof.Signed earnedRank(class_3218 world,class_3222 p,CorrectedGearReceipt.Mark mark);
  CorrectedGearAdmissionProof.Signed exactCurrentTitle(class_3218 world,class_3222 p,CorrectedGearReceipt.Mark mark);
  default CorrectedGearEquipAdmission.Context exactCurrentEquipProfile(class_3218 world,class_3222 p,CorrectedGearReceipt.Mark mark){return null;}
  /** Distinct actual claimed GEAR owner token. Ordinary preview profile is never reused after freeze. */
  default CorrectedGearEquipAdmission.Context retainedEquipProfile(class_3218 world,class_3222 p,CorrectedGearReceipt.Mark mark,CorrectedNativeOwnerFence.WriteToken claimed){return null;}
  /** Separate independently configured expanded loaded visual profile approval; core packset alone is never enough. */
  default String reviewedLoadedVisualProfile(CorrectedNativeOwnerFence.Scope scope){return null;}
  default String reviewedSignatureVisualProfile(CorrectedNativeOwnerFence.Scope scope){return null;}
  default CorrectedGearAdmissionProof.Signed loadedVisualProof(class_3218 world,class_3222 p,CorrectedGearReceipt.Mark mark){return null;}
  default Stage33BasicVisualStackFactory.Seat completeVisualSeat(class_3218 world,class_3222 p,CorrectedGearReceipt.Mark mark){return null;}
  Path playerdata(class_3218 world);
  /** Worker-safe exact durable STARTED observation; cannot touch a native actor from verification worker. */
  boolean durableStillFrozen(CorrectedGearReceipt.Mark mark,String intent);
  boolean commitNativeGear(Proof proof);
  void quarantine(CorrectedGearReceipt.Mark mark);
 }
 private final CorrectedNativeOwnerFence fence;private final Host host;private final AttachmentType<Map<String,class_1799>> virtual;private final AttachmentType<CorrectedGearReceipt.Mark> receipt;private final AttachmentType<CorrectedSignatureCraftReceipt.Mark> signature;
 private final CorrectedGearRolePolicy equipRoles;private final Stage33BasicCraftProjection.Index recipes;private final Stage33BasicNativeGear.Index gear;private final SecretKey quality,receiptKey,rankKey,titleKey,visualKey;private final Method save;
 private CorrectedGearNativeWriter(CorrectedNativeOwnerFence f,Host h,AttachmentType<Map<String,class_1799>> v,AttachmentType<CorrectedGearReceipt.Mark> r,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,SecretKey q,SecretKey rc,SecretKey rank,SecretKey title,SecretKey visual,Method save,CorrectedGearRolePolicy equipRoles,AttachmentType<CorrectedSignatureCraftReceipt.Mark> signature){this.signature=signature;this.equipRoles=equipRoles;fence=f;host=h;virtual=v;receipt=r;this.recipes=recipes;this.gear=gear;quality=q;receiptKey=rc;rankKey=rank;titleKey=title;visualKey=visual;this.save=save;}
 static boolean changedStack(class_1799 before,class_1799 after){return !class_1799.method_7973(before,after);}
 static boolean virtualDescriptor(AttachmentType<Map<String,class_1799>> t){return t!=null&&CorrectedGearSavedProjection.VIRTUAL.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==Stage33GearSlotProjection.VIRTUAL_CODEC;}
 static boolean receiptDescriptor(AttachmentType<CorrectedGearReceipt.Mark> t){return t!=null&&CorrectedGearReceipt.ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CorrectedGearReceipt.CODEC;}
 private static boolean keys(SecretKey... keys){var set=new HashSet<String>();for(var k:keys){if(k==null||!CorrectedGearAdmissionProof.key(k)||!set.add(HexFormat.of().formatHex(k.getEncoded())))return false;}return true;}
 private static boolean codeScope(CorrectedNativeOwnerFence.Scope s,Full43RuntimeCodeWitness.Witness code){
  if(s==null||!s.valid()||!CorrectedGearScope.STAGE.equals(s.stage())||code==null||!code.matchesActualClassOrigin(CorrectedGearNativeWriter.class))return false;
  var f=code.fields();if(!(f.get("scope") instanceof Map<?,?> m))return false;return "WOODLAND_43_CORE_OFF".equals(f.get("profile"))&&s.world().toString().replace("-","").equals(m.get("world"))&&s.deployment().toString().replace("-","").equals(m.get("deployment"))&&s.stage().equals(m.get("reviewStage"))&&s.geometry().equals(m.get("geometry"))&&s.packset().equals(m.get("providerPackset"))&&s.runtime().equals(f.get("runtimeJarSha"));
 }
 static CorrectedGearNativeWriter candidate(boolean requested,CorrectedNativeOwnerFence fence,Host host,Full43RuntimeCodeWitness.Witness code,AttachmentType<Map<String,class_1799>> virtual,AttachmentType<CorrectedGearReceipt.Mark> receipt,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,SecretKey quality,SecretKey receiptKey,SecretKey rank,SecretKey title,SecretKey visual)throws Exception{
  return candidate(requested,fence,host,code,virtual,receipt,recipes,gear,quality,receiptKey,rank,title,visual,null);
 }
 static CorrectedGearNativeWriter candidate(boolean requested,CorrectedNativeOwnerFence fence,Host host,Full43RuntimeCodeWitness.Witness code,AttachmentType<Map<String,class_1799>> virtual,AttachmentType<CorrectedGearReceipt.Mark> receipt,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,SecretKey quality,SecretKey receiptKey,SecretKey rank,SecretKey title,SecretKey visual,CorrectedGearRolePolicy equipRoles)throws Exception{return candidate(requested,fence,host,code,virtual,receipt,recipes,gear,quality,receiptKey,rank,title,visual,equipRoles,null);}
 static CorrectedGearNativeWriter candidate(boolean requested,CorrectedNativeOwnerFence fence,Host host,Full43RuntimeCodeWitness.Witness code,AttachmentType<Map<String,class_1799>> virtual,AttachmentType<CorrectedGearReceipt.Mark> receipt,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,SecretKey quality,SecretKey receiptKey,SecretKey rank,SecretKey title,SecretKey visual,CorrectedGearRolePolicy equipRoles,AttachmentType<CorrectedSignatureCraftReceipt.Mark> signature)throws Exception{
  if(!requested)return null;
  if(fence==null||host==null||!codeScope(fence.scope(),code)||!host.exactWriterDeployment(fence.scope(),code)||!host.exactFrameDebitJournal(fence.scope(),Stage33BasicCraftProjection.INDEX,CorrectedGearFrameDebit.SCHEMA)||!virtualDescriptor(virtual)||!receiptDescriptor(receipt)||signature!=null&&!CorrectedSignatureNativeWriter.descriptor(signature)||recipes==null||gear==null||equipRoles==null||!(visual==null?keys(quality,receiptKey,rank,title):keys(quality,receiptKey,rank,title,visual)))throw new IllegalStateException("no independently reviewed corrected gear writer deployment");
  var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(!m.trySetAccessible()||m.getReturnType()!=Void.TYPE)throw new IllegalStateException("native player save ABI changed");return new CorrectedGearNativeWriter(fence,host,virtual,receipt,recipes,gear,quality,receiptKey,rank,title,visual,m,equipRoles,signature);
 }
 private Stage33GearSlotProjection.Snapshot capture(class_3222 p,boolean fresh){var actor=(AttachmentTarget)p;var map=actor.getAttached(virtual);if(map==null&&!fresh)return null;try{var v=new EnumMap<Stage33GearSlotProjection.Slot,class_1799>(Stage33GearSlotProjection.Slot.class);if(map!=null)map.forEach((k,s)->v.put(Stage33GearSlotProjection.Slot.valueOf(k),s));var inv=p.method_31548();var items=new class_1799[41];for(int i=0;i<41;i++)items[i]=inv.method_5438(i);return new Stage33GearSlotProjection.Snapshot(p.method_5667(),inv.field_7545,items,v);}catch(RuntimeException|LinkageError refused){return null;}}
 private static Map<String,class_1799> packed(Stage33GearSlotProjection.Snapshot s){var m=new TreeMap<String,class_1799>();s.virtual().forEach((k,v)->m.put(k.name(),v));return Collections.unmodifiableMap(m);}
 private record Admission(CorrectedGearAdmissionProof required,CorrectedGearAdmissionProof visual,CorrectedGearEquipAdmission.Context equip,CorrectedSignatureAffinityWitness signatureAffinity){}
 private Admission admission(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m,CorrectedGearReceipt.Projection projection,CorrectedNativeOwnerFence.WriteToken claimed){
  long now=w.method_8510();String kind=CorrectedGearReceipt.CRAFT.equals(m.lane())?CorrectedGearAdmissionProof.RANK:CorrectedGearAdmissionProof.TITLE;
  var required=CorrectedGearAdmissionProof.verify(CorrectedGearReceipt.CRAFT.equals(m.lane())?host.earnedRank(w,p,m):host.exactCurrentTitle(w,p,m),m,kind,now,CorrectedGearReceipt.CRAFT.equals(m.lane())?rankKey:titleKey,projection.legacyTitle(),null);
  if(required==null)return null;CorrectedGearAdmissionProof v=null;
  if(!CorrectedGearReceipt.NONE.equals(m.loadedVisualProfile())&&!(m.move().isPresent()&&!m.move().get().equip())){String reviewed=CorrectedSignatureTitle.valid(projection.title())?host.reviewedSignatureVisualProfile(fence.scope()):host.reviewedLoadedVisualProfile(fence.scope());v=CorrectedGearAdmissionProof.verify(host.loadedVisualProof(w,p,m),m,CorrectedGearAdmissionProof.VISUAL,now,visualKey,false,reviewed);if(v==null)return null;}
  CorrectedGearEquipAdmission.Context e=null;CorrectedSignatureAffinityWitness affinity=null;
  if(CorrectedGearEquipAdmission.required(m)){e=host.retainedEquipProfile(w,p,m,claimed);boolean sig=CorrectedSignatureTitle.valid(projection.title());if(sig)affinity=host.retainedSignatureMoveAffinity(w,p,m,claimed);if(!CorrectedGearEquipAdmission.current(e,w,p,m,projection.title(),equipRoles,affinity,sig?host.completeSignatureSeat(w,p,m):null))return null;}
  return new Admission(required,v,e,affinity);
 }
 private static boolean same(Admission a,Admission b){return a!=null&&b!=null&&a.required.same(b.required)&&(a.visual==null?b.visual==null:a.visual.same(b.visual))&&(a.equip==null?b.equip==null:CorrectedGearEquipAdmission.same(a.equip,b.equip))&&(a.signatureAffinity==null?b.signatureAffinity==null:a.signatureAffinity.same(b.signatureAffinity));}
 private boolean held(CorrectedNativeOwnerFence.WriteToken t,CorrectedGearReceipt.Mark m,String intent){return fence.stillFrozen(t)&&host.durableStillFrozen(m,intent);}
 private void quarantine(CorrectedNativeOwnerFence.WriteToken t,CorrectedGearReceipt.Mark m){fence.quarantine(t);host.quarantine(m);}
 static final class Work{
  private final CorrectedGearNativeWriter writer;private final CorrectedGearReceipt.Mark mark;private final CorrectedSignatureCraftReceipt.Mark previousSignature;private final CorrectedGearReceipt.Projection expected;private final CorrectedNativeOwnerFence.WriteToken token;private final String intent;private final Path directory;private final class_7225.class_7874 registry;private final Thread nativeThread;private final long committedTick;private final CorrectedGearFrameDebit.Detail materials;private boolean checked;
  private Work(CorrectedGearNativeWriter w,CorrectedGearReceipt.Mark m,CorrectedGearReceipt.Projection p,CorrectedNativeOwnerFence.WriteToken t,String i,Path d,class_7225.class_7874 r,long tick,CorrectedGearFrameDebit.Detail materials,CorrectedSignatureCraftReceipt.Mark previousSignature){this.previousSignature=previousSignature;this.materials=materials;writer=w;mark=m;expected=p;token=t;intent=i;directory=d;registry=r;nativeThread=Thread.currentThread();committedTick=tick;}
  private synchronized boolean begin(){if(checked)return false;checked=true;return true;}
 }
 static final class Proof{
  private final CorrectedGearReceipt.Mark mark;private final String nativeFile;private final byte[] payload,tag;private final CorrectedGearFrameDebit.Signed frameDebit;
  private Proof(CorrectedGearReceipt.Mark m,String f,byte[] p,byte[] t,CorrectedGearFrameDebit.Signed frameDebit){this.frameDebit=frameDebit;mark=m;nativeFile=f;payload=p.clone();tag=t.clone();}
  CorrectedGearFrameDebit.Signed frameDebit(){return frameDebit;}
  CorrectedGearReceipt.Mark mark(){return mark;}String nativeFile(){return nativeFile;}byte[] payload(){return payload.clone();}byte[] tag(){return tag.clone();}
 }
 Work dispatch(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m)throws Exception{
  if(w==null||p==null||!host.exactFrameDebitJournal(fence.scope(),Stage33BasicCraftProjection.INDEX,CorrectedGearFrameDebit.SCHEMA)||!CorrectedGearReceipt.valid(m)||!m.scope().deployment(fence.scope())||!m.scope().owner().equals(p.method_5667())||p.method_37908()!=w||!p.method_5805()||p.method_45163()==null||!m.scope().session().equals(p.method_45163().comp_1085()))return null;
  var server=w.method_8503();long now=w.method_8510();if(!server.method_18854()||!Stage33OwnerFreezeHooks.installedCorrectedExact(server,fence)||server.method_3760().method_14602(p.method_5667())!=p||now<m.scope().observed()||now>m.scope().expires()||now-m.scope().observed()>40||!host.legacyMetadataAbsent(w,p))return null;
  if(CorrectedGearReceipt.CRAFT.equals(m.lane())&&!CorrectedGearCraftCourt.current(w,p,m.craft().get().realm()))return null;
  String intent=CorrectedGearReceipt.planSha(m);if(intent==null||!host.exactCorrectedRequest(w,p,m,intent)||!host.durableStillFrozen(m,intent))return null;
  var token=fence.claim(p,m.lane(),m.scope().nonce(),intent);if(token==null)return null;
  try{
   if(!m.scope().matches(token.plan(),m.lane(),intent)){quarantine(token,m);return null;}var actor=(AttachmentTarget)p;var previous=actor.getAttached(receipt);var oldSig=signature==null?null:actor.getAttached(signature);
   if(!CorrectedGearReceipt.previous(previous,m)||oldSig!=null&&(!CorrectedSignatureCraftReceipt.valid(oldSig)||!m.scope().sameOwnerDeployment(oldSig.scope())||oldSig.scope().revision()>=m.scope().revision())||!host.priorAllSettled(w,p,previous,oldSig,m)){quarantine(token,m);return null;}
   boolean fresh=actor.getAttached(virtual)==null&&previous==null&&oldSig==null&&host.freshVirtualInventory(w,p,m);var before=capture(p,fresh);var titles=CorrectedGearReceipt.MOVE.equals(m.lane())?host.retainedTitles(w,p,m,token):null;
   var visuals=CorrectedGearTitle.VISUAL.equals(m.appearance())?host.completeVisualSeat(w,p,m):null;
   var projected=CorrectedGearReceipt.project(m,before,recipes,gear,titles,w.method_30349(),quality,visuals);Path dir=host.playerdata(w);
   if(projected==null||dir==null){quarantine(token,m);return null;}var a=admission(w,p,m,projected,token);
   var repeat=CorrectedGearReceipt.project(m,before,recipes,gear,CorrectedGearReceipt.MOVE.equals(m.lane())?host.retainedTitles(w,p,m,token):null,w.method_30349(),quality,CorrectedGearTitle.VISUAL.equals(m.appearance())?host.completeVisualSeat(w,p,m):null);
   if(a==null||repeat==null||!CorrectedGearSavedProjection.same(projected.expected(),repeat.expected())||!same(a,admission(w,p,m,repeat,token))||!CorrectedGearSavedProjection.same(before,capture(p,fresh))||!held(token,m,intent)||!host.legacyMetadataAbsent(w,p)||!host.exactCorrectedRequest(w,p,m,intent)){quarantine(token,m);return null;}
   var inv=p.method_31548();var after=projected.expected();
   var materials=CorrectedGearReceipt.CRAFT.equals(m.lane())?CorrectedGearFrameDebit.project(m,recipes,before,after,w.method_30349()):null;
   if(CorrectedGearReceipt.CRAFT.equals(m.lane())&&(!CorrectedGearCraftCourt.current(w,p,m.craft().get().realm())||materials==null||!materials.equals(CorrectedGearFrameDebit.project(m,recipes,before,repeat.expected(),w.method_30349()))||!host.exactCreditedFrameDebit(w,p,m,materials)||!held(token,m,intent)||!host.exactCreditedFrameDebit(w,p,m,materials))){quarantine(token,m);return null;}
   // Clear physical source cells before filling destinations; remove virtual source before bag fill.
   if(CorrectedGearReceipt.MOVE.equals(m.lane())&&!m.move().get().equip()&&CorrectedGearReceipt.slot(m).virtual())actor.setAttached(virtual,packed(after));
   for(int n=0;n<41;n++)if(!before.stack(n).method_7960()&&after.stack(n).method_7960())inv.method_5447(n,after.stack(n));
   for(int n=0;n<41;n++)if(!after.stack(n).method_7960()&&changedStack(before.stack(n),after.stack(n)))inv.method_5447(n,after.stack(n));
   actor.setAttached(virtual,packed(after));inv.method_5431();
   if(!CorrectedGearSavedProjection.same(after,capture(p,false))||!held(token,m,intent))throw new IllegalStateException("corrected native gear conservation uncertain");
   actor.setAttached(receipt,m);if(!m.equals(actor.getAttached(receipt))||signature!=null&&!Objects.equals(oldSig,actor.getAttached(signature))||!held(token,m,intent))throw new IllegalStateException("corrected gear marker uncertain");
   save.invoke(server.method_3760(),p);long committed=w.method_8510();if(committed<m.scope().observed()||committed>m.scope().expires()||committed-m.scope().observed()>40)throw new IllegalStateException("corrected native save clock uncertain");
   return new Work(this,m,projected,token,intent,dir,w.method_30349(),committed,materials,oldSig);
  }catch(Exception|LinkageError failure){quarantine(token,m);throw failure;}
 }
 private byte[] durableRead(Work w)throws Exception{
  Path dir=w.directory;if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  Path file=dir.resolve(w.mark.scope().owner()+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var before=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(before.fileKey()==null||before.size()<1||before.size()>8*1024*1024)return null;byte[] raw;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)before.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=before.size())return null;raw=b.array();}
  try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}var after=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  return before.fileKey().equals(after.fileKey())&&before.size()==after.size()&&before.lastModifiedTime().equals(after.lastModifiedTime())&&Arrays.equals(raw,Files.readAllBytes(file))&&held(w.token,w.mark,w.intent)?raw:null;
 }
 boolean verifyAndCommit(Work w)throws Exception{
  if(w==null||w.writer!=this||Thread.currentThread()==w.nativeThread||!w.begin())return false;
  try{if(!held(w.token,w.mark,w.intent)){quarantine(w.token,w.mark);return false;}byte[] raw=durableRead(w);if(raw==null){quarantine(w.token,w.mark);return false;}var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(8*1024*1024));if(!CorrectedGearReceipt.readback(w.mark,root,w.expected,w.registry)||!Objects.equals(w.previousSignature,CorrectedSignatureCraftReceipt.read(root,w.registry))||w.previousSignature==null&&root.method_10562("fabric:attachments").method_10541().contains(CorrectedSignatureCraftReceipt.ID)){quarantine(w.token,w.mark);return false;}
   String h=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));byte[] payload=CorrectedGearReceipt.canonical(w.mark,h,w.committedTick);var mac=Mac.getInstance("HmacSHA256");mac.init(receiptKey);mac.update((CorrectedGearReceipt.SCHEMA+"\0").getBytes(java.nio.charset.StandardCharsets.US_ASCII));var tag=mac.doFinal(payload);var frame=w.materials==null?null:CorrectedGearFrameDebit.sign(w.materials,w.mark,h,w.committedTick,payload,receiptKey);var proof=new Proof(w.mark,h,payload,tag,frame);
   if(!held(w.token,w.mark,w.intent)||!host.exactFrameDebitJournal(fence.scope(),Stage33BasicCraftProjection.INDEX,CorrectedGearFrameDebit.SCHEMA)||!host.commitNativeGear(proof)){quarantine(w.token,w.mark);return false;}return true;
  }catch(Exception|LinkageError failure){quarantine(w.token,w.mark);throw failure;}
 }
}
