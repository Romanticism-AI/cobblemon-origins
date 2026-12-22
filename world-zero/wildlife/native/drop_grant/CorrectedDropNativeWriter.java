package origins.wilddrops;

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
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;

/** OFF exact selected ordinary corrected DROP native writer, independent terminal/roll host,
 * one common owner token, actual item template placement and durable same-file inventory proof. */
final class CorrectedDropNativeWriter{
 interface Host{
  boolean exactReviewedDropWriter(CorrectedNativeOwnerFence.Scope scope,Full43RuntimeCodeWitness.Witness code,String bookSha,String policy);
  /** Actual immutable broker-selected terminal source and independently reviewed exact rolled entitlement. */
  boolean exactDropSource(class_3218 w,class_3222 p,CorrectedDropReceipt.Mark mark,String intent);
  boolean priorSettled(class_3218 w,class_3222 p,CorrectedDropReceipt.Mark previous,CorrectedDropReceipt.Mark next);
  /** Independently computed current native corrected virtual gear/other paid attachments, not caller metadata. */
  String otherCustody(class_3218 w,class_3222 p);
  /** Same actual primary file, exact other custody, worker-safe. */
  String savedOtherCustody(class_2487 root,class_7225.class_7874 registry,UUID owner);
  Path playerdata(class_3218 w);
  boolean durableStillFrozen(CorrectedDropReceipt.Mark mark,String intent);
  boolean commitNativeDrop(Proof proof);
  void quarantine(CorrectedDropReceipt.Mark mark);
 }
 private final CorrectedNativeOwnerFence fence;private final Host host;private final CorrectedDropBook book;private final AttachmentType<CorrectedDropReceipt.Mark> receipt;private final SecretKey key;private final java.lang.reflect.Method save;
 private CorrectedDropNativeWriter(CorrectedNativeOwnerFence f,Host h,CorrectedDropBook b,AttachmentType<CorrectedDropReceipt.Mark> r,SecretKey k,java.lang.reflect.Method save){fence=f;host=h;book=b;receipt=r;key=k;this.save=save;}
 static CorrectedDropNativeWriter candidate(boolean requested,CorrectedNativeOwnerFence fence,Host host,Full43RuntimeCodeWitness.Witness code,CorrectedDropBook book,AttachmentType<CorrectedDropReceipt.Mark> receipt,SecretKey key)throws ReflectiveOperationException{
  if(!requested)return null;if(fence==null||host==null||book==null||code==null||!code.matchesActualClassOrigin(CorrectedDropNativeWriter.class)||!CorrectedDropBook.STAGE.equals(fence.scope().stage())||!host.exactReviewedDropWriter(fence.scope(),code,CorrectedDropBook.INDEX,CorrectedDropBook.POLICY)||!CorrectedDropReceipt.descriptor(receipt)||!validKey(key))return null;
  var save=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(!save.trySetAccessible()||save.getReturnType()!=Void.TYPE)return null;return new CorrectedDropNativeWriter(fence,host,book,receipt,key,save);
 }
 static boolean validKey(SecretKey key){return key!=null&&"HmacSHA256".equals(key.getAlgorithm())&&key.getEncoded()!=null&&key.getEncoded().length==32&&!Arrays.equals(key.getEncoded(),new byte[32]);}
 private static class_1799[] capture(class_3222 p){var i=p.method_31548();var a=new class_1799[41];for(int n=0;n<41;n++)a[n]=i.method_5438(n).method_7972();return a;}
 private boolean held(CorrectedNativeOwnerFence.WriteToken t,CorrectedDropReceipt.Mark m,String intent){return fence.stillFrozen(t)&&host.durableStillFrozen(m,intent);}
 private void denied(CorrectedNativeOwnerFence.WriteToken t,CorrectedDropReceipt.Mark m){fence.quarantine(t);host.quarantine(m);}
 static final class Work{
  private final CorrectedDropNativeWriter writer;private final CorrectedDropReceipt.Mark mark;private final class_1799[] expected;private final CorrectedNativeOwnerFence.WriteToken token;private final String intent,other;private final Path dir;private final class_7225.class_7874 registry;private final Thread nativeThread;private final long committed;private boolean used;
  Work(CorrectedDropNativeWriter w,CorrectedDropReceipt.Mark m,class_1799[] expected,CorrectedNativeOwnerFence.WriteToken t,String i,String other,Path dir,class_7225.class_7874 reg,long tick){writer=w;mark=m;this.expected=Arrays.stream(expected).map(class_1799::method_7972).toArray(class_1799[]::new);token=t;intent=i;this.other=other;this.dir=dir;registry=reg;committed=tick;nativeThread=Thread.currentThread();}
  synchronized boolean begin(){if(used)return false;used=true;return true;}
 }
 record Proof(CorrectedDropReceipt.Mark mark,String nativeFile,byte[] payload,byte[] tag){Proof{payload=payload.clone();tag=tag.clone();}@Override public byte[] payload(){return payload.clone();}@Override public byte[] tag(){return tag.clone();}}
 Work dispatch(class_3218 w,class_3222 p,CorrectedDropReceipt.Mark m)throws Exception{
  if(w==null||p==null||!CorrectedDropReceipt.valid(m)||!m.scope().deployment(fence.scope())||!m.scope().owner().equals(p.method_5667())||p.method_37908()!=w||!p.method_5805()||p.method_45163()==null||!m.scope().session().equals(p.method_45163().comp_1085())||p.method_31548().field_7545!=m.detail().selected())return null;
  var server=w.method_8503();long now=w.method_8510();if(!server.method_18854()||!Stage33OwnerFreezeHooks.installedCorrectedExact(server,fence)||server.method_3760().method_14602(p.method_5667())!=p||now<m.scope().observed()||now>m.scope().expires()||now-m.scope().observed()>40)return null;
  String intent=CorrectedDropReceipt.planSha(m);if(intent==null||!host.exactDropSource(w,p,m,intent)||!host.durableStillFrozen(m,intent))return null;var t=fence.claim(p,"DROP",m.scope().nonce(),intent);if(t==null)return null;
  try{if(!m.scope().matches(t.plan(),intent)){denied(t,m);return null;}var actor=(AttachmentTarget)p;var previous=actor.getAttached(receipt);if(!CorrectedDropReceipt.previous(previous,m)||!host.priorSettled(w,p,previous,m)){denied(t,m);return null;}
   var before=capture(p);String other=host.otherCustody(w,p);var expected=CorrectedDropReceipt.project(m,before,book,w.method_30349());var again=CorrectedDropReceipt.project(m,capture(p),book,w.method_30349());var dir=host.playerdata(w);
   if(expected==null||again==null||!CorrectedDropInventory.same(expected,again)||!CorrectedDropInventory.same(before,capture(p))||!CorrectedDropInventory.h(other)||!other.equals(host.otherCustody(w,p))||dir==null||!held(t,m,intent)||!host.exactDropSource(w,p,m,intent)||p.method_31548().field_7545!=m.detail().selected()){denied(t,m);return null;}
   var inv=p.method_31548();for(var slot:m.detail().placements())inv.method_5447(slot.slot(),expected[slot.slot()].method_7972());inv.method_5431();
   if(!CorrectedDropInventory.same(capture(p),expected)||!other.equals(host.otherCustody(w,p))||!held(t,m,intent))throw new IllegalStateException("corrected DROP native conservation uncertain");
   actor.setAttached(receipt,m);if(!m.equals(actor.getAttached(receipt))||!held(t,m,intent))throw new IllegalStateException("corrected DROP marker uncertain");
   save.invoke(server.method_3760(),p);long committed=w.method_8510();if(committed<m.scope().observed()||committed>m.scope().expires()||committed-m.scope().observed()>40)throw new IllegalStateException("corrected DROP save clock uncertain");return new Work(this,m,expected,t,intent,other,dir,w.method_30349(),committed);
  }catch(Exception|LinkageError failure){denied(t,m);throw failure;}
 }
 private byte[] force(Work w)throws Exception{
  Path dir=w.dir;if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  Path file=dir.resolve(w.mark.scope().owner()+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var before=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(before.fileKey()==null||before.size()<1||before.size()>8*1024*1024)return null;byte[] raw;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)before.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=before.size())return null;raw=b.array();}
  try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}var after=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);return before.fileKey().equals(after.fileKey())&&before.size()==after.size()&&before.lastModifiedTime().equals(after.lastModifiedTime())&&Arrays.equals(raw,Files.readAllBytes(file))&&held(w.token,w.mark,w.intent)?raw:null;
 }
 boolean release(Work w,byte[] raw,byte[] seal){return w!=null&&w.writer==this&&fence.releaseExact(w.token,raw,seal);}
 void quarantine(Work w){if(w!=null&&w.writer==this)denied(w.token,w.mark);}
 boolean still(Work w){return w!=null&&w.writer==this&&held(w.token,w.mark,w.intent);}
 boolean verifyAndCommit(Work w)throws Exception{
  if(w==null||w.writer!=this||Thread.currentThread()==w.nativeThread||!w.begin())return false;try{if(!held(w.token,w.mark,w.intent)){denied(w.token,w.mark);return false;}byte[] raw=force(w);if(raw==null){denied(w.token,w.mark);return false;}
   var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(8*1024*1024));if(!CorrectedDropReceipt.readback(w.mark,root,w.expected,w.registry)||!w.other.equals(host.savedOtherCustody(root,w.registry,w.mark.scope().owner()))){denied(w.token,w.mark);return false;}
   String file=CorrectedDropBook.hash(raw);byte[] payload=CorrectedDropReceipt.canonical(w.mark,file,w.committed);var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update((CorrectedDropReceipt.SCHEMA+"\0").getBytes(StandardCharsets.US_ASCII));if(!held(w.token,w.mark,w.intent)||!host.commitNativeDrop(new Proof(w.mark,file,payload,mac.doFinal(payload)))){denied(w.token,w.mark);return false;}return true;
  }catch(Exception|LinkageError failure){denied(w.token,w.mark);throw failure;}
 }
}
