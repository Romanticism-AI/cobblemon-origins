package origins.workshop;
import java.io.ByteArrayInputStream;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.*;
import origins.iceglass.CorrectedCommercialProjection;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Actual native commercial issue/harvest/forge exchange with independent corrected proof. */
final class CorrectedFrostironCommercialWriter{
 record Ticket(CorrectedFrostironCommercialReceipt.Mark mark,CorrectedOwnerPermit.Plan plan,CorrectedCommercialProjection.Snapshot before,CorrectedFrostironCommercialReceipt.Mark prior,Path directory,class_7225.class_7874 registry,Thread nativeThread,CorrectedFrostironNativeObserver.Observation observation){Ticket(CorrectedFrostironCommercialReceipt.Mark m,CorrectedOwnerPermit.Plan p,CorrectedCommercialProjection.Snapshot b,CorrectedFrostironCommercialReceipt.Mark prior,Path d,class_7225.class_7874 r,Thread t){this(m,p,b,prior,d,r,t,null);}}
 interface Host{
  boolean exactNativeCommercialQualificationAndSource(class_3218 w,class_3222 p,Ticket t);
  boolean sealedSharedStarted(class_3218 w,class_3222 p,Ticket t);
  boolean stillFrozen(Ticket t);Path directory(class_3218 w);
  void quarantine(class_3218 w,class_3222 p,Ticket t);
 }
 private final CorrectedProfessionEconomyUnit.Seat seat;private final Host host;private final AttachmentType<CorrectedFrostironCommercialReceipt.Mark> type;private final Method save;
 private CorrectedFrostironCommercialWriter(CorrectedProfessionEconomyUnit.Seat seat,Host host,AttachmentType<CorrectedFrostironCommercialReceipt.Mark> type,Method save){this.seat=seat;this.host=host;this.type=type;this.save=save;}
 static CorrectedFrostironCommercialWriter composed(CorrectedProfessionEconomyUnit.Seat seat,Host h,AttachmentType<CorrectedFrostironCommercialReceipt.Mark> t)throws ReflectiveOperationException{
  if(seat==null||!seat.current()||h==null||!CorrectedFrostironCommercialReceipt.descriptor(t))return null;var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);return m.getReturnType()==Void.TYPE&&m.trySetAccessible()?new CorrectedFrostironCommercialWriter(seat,h,t,m):null;
 }
 static boolean exact(Ticket t){return t!=null&&CorrectedFrostironCommercialReceipt.previous(t.prior,t.mark)&&CorrectedFrostironCommercialReceipt.expected(t.mark,t.plan,t.before)!=null;}
 Ticket commit(class_3218 w,class_3222 p,Ticket t){
  if(w==null||p==null||!seat.current()||!exact(t))return null;boolean claimed=false,done=false;
  try{var m=t.mark.body();var server=w.method_8503();boolean harvest="harvest".equals(CorrectedFrostironCommercialReceipt.s(m,"action"));
   if(!seat.acceptsActor(w,p,seat.scope().runtime())||!(p instanceof AttachmentTarget a)||server.method_30002()!=w||p.method_37908()!=w||!p.method_5667().toString().equals(t.plan.owner().toString())||p.method_31548().field_7545!=t.before.selected()||w.method_8510()!=CorrectedFrostironCommercialReceipt.l(m,"tick")||t.nativeThread!=Thread.currentThread()||t.registry!=w.method_30349()||!CorrectedStarterHarvestWriter.oldOff(w)||!CorrectedWorkshopPaidWriter.oldOff(w)||!CorrectedFrostironShape.exact(w,p,harvest)||p.field_13974.method_14257().method_8379()!=2||NativeGatherCallback.score(w,class_9015.method_55422("#armed"),"owic_gate")!=0||NativeGatherCallback.score(w,class_9015.method_55422("#native_host"),"owic_host")!=0||!Objects.equals(a.getAttached(type),t.prior)||!host.exactNativeCommercialQualificationAndSource(w,p,t)||!host.sealedSharedStarted(w,p,t))return null;
   claimed=true;var dir=host.directory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(t.directory)||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!host.stillFrozen(t))return null;
   var orig=CorrectedRecurringToolWriter.inventory(p);var next=CorrectedCommercialProjection.prepare(CorrectedFrostironCommercialReceipt.order(t.mark),t.before,orig,w.method_30349());if(next==null||!Objects.equals(a.getAttached(type),t.prior)||!host.exactNativeCommercialQualificationAndSource(w,p,t)||!host.stillFrozen(t))return null;
   var inv=p.method_31548();for(int j=0;j<41;j++)if(!class_1799.method_7973(orig[j],next[j]))inv.method_5447(j,next[j]);inv.method_5431();
   if(!CorrectedFrostironCommercialReceipt.expected(t.mark,t.plan,t.before).cells().equals(CorrectedCommercialProjection.read(CorrectedRecurringToolWriter.inventory(p),t.before.selected(),w.method_30349())))throw new IllegalStateException("native commercial exact grade exchange changed");a.setAttached(type,t.mark);if(!t.mark.equals(a.getAttached(type)))throw new IllegalStateException("native commercial progression marker changed");
   save.invoke(server.method_3760(),p);if(!host.stillFrozen(t))throw new IllegalStateException("native commercial freeze lost");done=true;return t;
  }catch(Exception|LinkageError refused){return null;}finally{if(claimed&&!done)host.quarantine(w,p,t);}
 }
 static boolean sameRoot(class_2487 root,Ticket t,AttachmentType<CorrectedFrostironCommercialReceipt.Mark> type){
  if(root==null||!exact(t))return false;var m=t.mark.body();
  if(root.method_10550("DataVersion")!=3955||!root.method_25928("UUID")||!root.method_25926("UUID").toString().equals(t.plan.owner().toString())||root.method_10550("SelectedItemSlot")!=t.before.selected()||!Objects.equals(CorrectedFrostironCommercialReceipt.extract(root,type,t.registry),t.mark))return false;
  try{if(!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return false;var slots=new class_1799[41];Arrays.fill(slots,class_1799.field_8037);var seen=new boolean[41];var ops=t.registry.method_57093(class_2509.field_11560);for(var e:list){if(!(e instanceof class_2487 n)||!n.method_10573("Slot",1))return false;int raw=Byte.toUnsignedInt(n.method_10571("Slot")),k=raw<36?raw:raw>=100&&raw<=103?raw-64:raw==150?40:-1;if(k<0||seen[k])return false;seen[k]=true;slots[k]=class_1799.field_24671.parse(ops,n).getOrThrow();if(slots[k].method_7960())return false;}return CorrectedFrostironCommercialReceipt.expected(t.mark,t.plan,t.before).cells().equals(CorrectedCommercialProjection.read(slots,t.before.selected(),t.registry));}catch(RuntimeException|LinkageError refused){return false;}
 }
 static final class Proof{private final CorrectedFrostironCommercialReceipt.Mark mark;private final String file;private Proof(CorrectedFrostironCommercialReceipt.Mark m,String f){mark=m;file=f;}byte[] canonical(){return CorrectedFrostironCommercialReceipt.wire(mark,file);}}
 static Proof readback(Ticket t,AttachmentType<CorrectedFrostironCommercialReceipt.Mark> type,Host h)throws Exception{
  if(!exact(t)||h==null||Thread.currentThread()==t.nativeThread||!CorrectedFrostironCommercialReceipt.descriptor(type)||!h.stillFrozen(t))return null;var d=t.directory;
  if(d==null||!d.isAbsolute()||!d.equals(d.normalize())||!d.toRealPath().equals(d)||!Files.isDirectory(d,LinkOption.NOFOLLOW_LINKS)||!"playerdata".equals(d.getFileName().toString()))return null;
  Path f=d.resolve(t.plan.owner().toString()+".dat");if(!Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS)||!f.toRealPath().equals(f)||!Integer.valueOf(1).equals(Files.getAttribute(f,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var a=Files.readAttributes(f,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(a.fileKey()==null||a.size()<1||a.size()>8*1024*1024)return null;byte[] bytes;
  try(var ch=FileChannel.open(f,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)a.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=a.size())return null;bytes=b.array();}
  try(var parent=FileChannel.open(d,StandardOpenOption.READ)){parent.force(true);}var b=Files.readAttributes(f,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!a.fileKey().equals(b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(f))||!h.stillFrozen(t))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(bytes),class_2505.method_53899(8*1024*1024));return sameRoot(root,t,type)&&h.stillFrozen(t)?new Proof(t.mark,FinalPhysicalStageScope.digest(bytes)):null;
 }
 Proof verifyOffThread(Ticket t){try{return seat.worker()?readback(t,type,host):null;}catch(Exception|LinkageError refused){return null;}}
 origins.qa.lifecycle.CorrectedNativeOwnerFence.WriteToken commonToken(Ticket t){return host instanceof CorrectedFrostironCommercialCommonHost h?h.heldToken(t):null;}
 boolean retireCommon(Ticket t){return host instanceof CorrectedFrostironCommercialCommonHost h&&h.retireReleased(t);}

}
