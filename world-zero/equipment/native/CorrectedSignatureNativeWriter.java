package origins.equipment;

import java.io.ByteArrayInputStream;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.*;
import origins.nativeproof.Full43RuntimeCodeWitness;
import origins.partybond.root.CorrectedSignatureAffinityWitness;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;

/** Corrected signature pilot atomic native debit + output. No old signature paid escrow,
 * legacy title migration, active registration, or issuance beyond four implemented routes. */
final class CorrectedSignatureNativeWriter{
 interface Host{
  boolean exactReviewedSignatureWriter(CorrectedNativeOwnerFence.Scope scope,Full43RuntimeCodeWitness.Witness code);
  boolean exactRequest(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m,String intent);
  boolean legacyMetadataAbsent(class_3218 w,class_3222 p);
  boolean priorSettled(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark ordinary,CorrectedSignatureCraftReceipt.Mark signature,CorrectedSignatureCraftReceipt.Mark next);
  boolean freshVirtualInventory(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m);
  CorrectedSignatureAffinityWitness affinity(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m);
  default CorrectedSignatureAffinityWitness retainedAffinity(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m,CorrectedNativeOwnerFence.WriteToken claim){return null;}
  CorrectedSignaturePaymentProof.Signed exactPaidSource(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m);
  String reviewedSignatureVisualProfile(CorrectedNativeOwnerFence.Scope scope);
  Stage33CompleteSignatureVisualFactory.Seat visualSeat(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m);
  Path playerdata(class_3218 w);
  boolean durableStillFrozen(CorrectedSignatureCraftReceipt.Mark m,String intent);
  boolean commitSignature(Proof proof);
  void quarantine(CorrectedSignatureCraftReceipt.Mark m);
 }
 private final CorrectedNativeOwnerFence fence;private final Host host;private final AttachmentType<Map<String,class_1799>> virtual;private final AttachmentType<CorrectedGearReceipt.Mark> ordinary;private final AttachmentType<CorrectedSignatureCraftReceipt.Mark> receipt;private final SecretKey paymentKey,receiptKey;private final java.lang.reflect.Method save;
 private CorrectedSignatureNativeWriter(CorrectedNativeOwnerFence f,Host h,AttachmentType<Map<String,class_1799>> v,AttachmentType<CorrectedGearReceipt.Mark> o,AttachmentType<CorrectedSignatureCraftReceipt.Mark> r,SecretKey pay,SecretKey receiptKey,java.lang.reflect.Method save){fence=f;host=h;virtual=v;ordinary=o;receipt=r;paymentKey=pay;this.receiptKey=receiptKey;this.save=save;}
 static boolean descriptor(AttachmentType<CorrectedSignatureCraftReceipt.Mark> t){return t!=null&&CorrectedSignatureCraftReceipt.ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CorrectedSignatureCraftReceipt.CODEC;}
 static CorrectedSignatureNativeWriter candidate(boolean requested,CorrectedNativeOwnerFence f,Host h,Full43RuntimeCodeWitness.Witness code,AttachmentType<Map<String,class_1799>> v,AttachmentType<CorrectedGearReceipt.Mark> o,AttachmentType<CorrectedSignatureCraftReceipt.Mark> r,SecretKey pay,SecretKey receiptKey)throws ReflectiveOperationException{
  if(!requested)return null;
  if(f==null||h==null||code==null||!code.matchesActualClassOrigin(CorrectedSignatureNativeWriter.class)||!CorrectedGearScope.STAGE.equals(f.scope().stage())||!h.exactReviewedSignatureWriter(f.scope(),code)||!CorrectedGearNativeWriter.virtualDescriptor(v)||!CorrectedGearNativeWriter.receiptDescriptor(o)||!descriptor(r)||!CorrectedGearAdmissionProof.key(pay)||!CorrectedGearAdmissionProof.key(receiptKey)||MessageDigest.isEqual(pay.getEncoded(),receiptKey.getEncoded()))return null;
  var save=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(!save.trySetAccessible()||save.getReturnType()!=Void.TYPE)return null;return new CorrectedSignatureNativeWriter(f,h,v,o,r,pay,receiptKey,save);
 }
 private Stage33GearSlotProjection.Snapshot capture(class_3222 p,boolean fresh){try{var map=((AttachmentTarget)p).getAttached(virtual);if(map==null&&!fresh)return null;var v=new EnumMap<Stage33GearSlotProjection.Slot,class_1799>(Stage33GearSlotProjection.Slot.class);if(map!=null)map.forEach((k,s)->v.put(Stage33GearSlotProjection.Slot.valueOf(k),s));var a=new class_1799[41];for(int i=0;i<41;i++)a[i]=p.method_31548().method_5438(i);return new Stage33GearSlotProjection.Snapshot(p.method_5667(),p.method_31548().field_7545,a,v);}catch(RuntimeException|LinkageError denied){return null;}}
 private record Admission(CorrectedSignatureAffinityWitness affinity,CorrectedSignaturePaymentProof payment,Stage33CompleteSignatureVisualFactory.Seat visual){}
 private Admission admission(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m,CorrectedNativeOwnerFence.WriteToken claim){
  var d=m.craft();var r=CorrectedSignaturePilotPolicy.rule(d.recipe());var affinity=host.retainedAffinity(w,p,m,claim);if(!CorrectedSignaturePilotPolicy.affinity(r,affinity,w,p)||!d.specimen().equals(affinity.specimen())||!d.profileSha().equals(affinity.nativeProfileSha())||d.profileRevision()!=affinity.profileRevision()||d.characterLevel()!=affinity.level()||!m.loadedVisualProfile().equals(host.reviewedSignatureVisualProfile(fence.scope())))return null;
  var payment=CorrectedSignaturePaymentProof.verify(host.exactPaidSource(w,p,m),m,paymentKey,w.method_8510());var visual=host.visualSeat(w,p,m);return payment==null||visual==null||!visual.matches(m.scope().owner(),m.scope().session(),w.method_30349())?null:new Admission(affinity,payment,visual);
 }
 private boolean held(CorrectedNativeOwnerFence.WriteToken t,CorrectedSignatureCraftReceipt.Mark m,String i){return fence.stillFrozen(t)&&host.durableStillFrozen(m,i);}
 private void denied(CorrectedNativeOwnerFence.WriteToken t,CorrectedSignatureCraftReceipt.Mark m){fence.quarantine(t);host.quarantine(m);}
 static final class Work{
  private final CorrectedSignatureNativeWriter writer;private final CorrectedSignatureCraftReceipt.Mark mark;private final CorrectedGearReceipt.Mark ordinary;private final CorrectedSignatureCraftProjection.Result expected;private final CorrectedNativeOwnerFence.WriteToken token;private final String intent;private final Path directory;private final class_7225.class_7874 registry;private final Thread nativeThread;private final long committed;private boolean used;
  private Work(CorrectedSignatureNativeWriter writer,CorrectedSignatureCraftReceipt.Mark mark,CorrectedGearReceipt.Mark ordinary,CorrectedSignatureCraftProjection.Result expected,CorrectedNativeOwnerFence.WriteToken token,String intent,Path directory,class_7225.class_7874 registry,long committed){this.writer=writer;this.mark=mark;this.ordinary=ordinary;this.expected=expected;this.token=token;this.intent=intent;this.directory=directory;this.registry=registry;this.committed=committed;nativeThread=Thread.currentThread();}
  synchronized boolean begin(){if(used)return false;used=true;return true;}
 }
 record Proof(CorrectedSignatureCraftReceipt.Mark mark,String nativeFile,byte[] payload,byte[] tag){Proof{payload=payload.clone();tag=tag.clone();}@Override public byte[] payload(){return payload.clone();}@Override public byte[] tag(){return tag.clone();}}
 Work dispatch(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m)throws Exception{
  if(w==null||p==null||!CorrectedSignatureCraftReceipt.valid(m)||!m.scope().deployment(fence.scope())||!m.scope().owner().equals(p.method_5667())||p.method_37908()!=w||!p.method_5805()||p.method_45163()==null||!m.scope().session().equals(p.method_45163().comp_1085()))return null;
  var server=w.method_8503();long now=w.method_8510();var rule=CorrectedSignaturePilotPolicy.rule(m.craft().recipe());if(!server.method_18854()||!Stage33OwnerFreezeHooks.installedCorrectedExact(server,fence)||server.method_3760().method_14602(p.method_5667())!=p||now<m.scope().observed()||now>m.scope().expires()||now-m.scope().observed()>40||!CorrectedGearCraftCourt.current(w,p,rule.realm())||!host.legacyMetadataAbsent(w,p))return null;
  String intent=CorrectedSignatureCraftReceipt.planSha(m);if(intent==null||!host.exactRequest(w,p,m,intent)||!host.durableStillFrozen(m,intent))return null;var token=fence.claim(p,CorrectedSignatureCraftReceipt.LANE,m.scope().nonce(),intent);if(token==null)return null;
  try{if(!m.scope().matches(token.plan(),CorrectedSignatureCraftReceipt.LANE,intent)){denied(token,m);return null;}var actor=(AttachmentTarget)p;var oldOrd=actor.getAttached(ordinary);var oldSig=actor.getAttached(receipt);
   if(!CorrectedSignatureCraftReceipt.previous(oldSig,m)||oldOrd!=null&&(!CorrectedGearReceipt.valid(oldOrd)||!m.scope().sameOwnerDeployment(oldOrd.scope())||oldOrd.scope().revision()>=m.scope().revision())||!host.priorSettled(w,p,oldOrd,oldSig,m)){denied(token,m);return null;}
   boolean fresh=actor.getAttached(virtual)==null&&oldOrd==null&&oldSig==null&&host.freshVirtualInventory(w,p,m);var before=capture(p,fresh);var first=admission(w,p,m,token);var expected=first==null?null:CorrectedSignatureCraftReceipt.project(m,before,first.visual(),w.method_30349());var second=admission(w,p,m,token);var again=second==null?null:CorrectedSignatureCraftReceipt.project(m,before,second.visual(),w.method_30349());var dir=host.playerdata(w);
   if(expected==null||again==null||dir==null||!first.affinity().same(second.affinity())||!first.payment().same(second.payment())||!CorrectedGearSavedProjection.same(expected.expected(),again.expected())||!CorrectedGearSavedProjection.same(before,capture(p,fresh))||!held(token,m,intent)||!CorrectedGearCraftCourt.current(w,p,rule.realm())||!host.legacyMetadataAbsent(w,p)||!host.exactRequest(w,p,m,intent)){denied(token,m);return null;}
   var inv=p.method_31548();var after=expected.expected();for(int i=0;i<41;i++)if(!class_1799.method_7973(before.stack(i),after.stack(i)))inv.method_5447(i,after.stack(i));
   if(fresh)actor.setAttached(virtual,Map.of());inv.method_5431();if(!CorrectedGearSavedProjection.same(after,capture(p,false))||!held(token,m,intent))throw new IllegalStateException("native signature conservation uncertain");
   actor.setAttached(receipt,m);if(!m.equals(actor.getAttached(receipt))||!Objects.equals(oldOrd,actor.getAttached(ordinary))||!held(token,m,intent))throw new IllegalStateException("native signature marker uncertain");
   save.invoke(server.method_3760(),p);long tick=w.method_8510();if(tick<m.scope().observed()||tick>m.scope().expires()||tick-m.scope().observed()>40)throw new IllegalStateException("native signature save clock uncertain");return new Work(this,m,oldOrd,expected,token,intent,dir,w.method_30349(),tick);
  }catch(Exception|LinkageError e){denied(token,m);throw e;}
 }
 private byte[] force(Work work)throws Exception{
  Path dir=work.directory;if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  Path file=dir.resolve(work.mark.scope().owner()+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var before=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(before.fileKey()==null||before.size()<1||before.size()>8*1024*1024)return null;byte[] raw;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)before.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=before.size())return null;raw=b.array();}
  try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}var after=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);return before.fileKey().equals(after.fileKey())&&before.size()==after.size()&&before.lastModifiedTime().equals(after.lastModifiedTime())&&Arrays.equals(raw,Files.readAllBytes(file))&&held(work.token,work.mark,work.intent)?raw:null;
 }
 boolean verifyAndCommit(Work work)throws Exception{
  if(work==null||work.writer!=this||Thread.currentThread()==work.nativeThread||!work.begin())return false;try{if(!held(work.token,work.mark,work.intent)){denied(work.token,work.mark);return false;}byte[] raw=force(work);if(raw==null){denied(work.token,work.mark);return false;}
   var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(8*1024*1024));var attachments=root.method_10562("fabric:attachments");if(!CorrectedSignatureCraftReceipt.readback(work.mark,root,work.expected,work.registry)||!Objects.equals(work.ordinary,CorrectedGearReceipt.read(root,work.registry))||work.ordinary==null&&attachments.method_10541().contains(CorrectedGearReceipt.ID)){denied(work.token,work.mark);return false;}
   String file=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));byte[] payload=CorrectedSignatureCraftReceipt.canonical(work.mark,file,work.committed);var mac=Mac.getInstance("HmacSHA256");mac.init(receiptKey);mac.update((CorrectedSignatureCraftReceipt.SCHEMA+"\0").getBytes(StandardCharsets.US_ASCII));
   if(!held(work.token,work.mark,work.intent)||!host.commitSignature(new Proof(work.mark,file,payload,mac.doFinal(payload)))){denied(work.token,work.mark);return false;}return true;
  }catch(Exception|LinkageError e){denied(work.token,work.mark);throw e;}
 }
}
