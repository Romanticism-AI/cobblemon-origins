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
import net.minecraft.class_1799;
import net.minecraft.class_1937;
import net.minecraft.class_2505;
import net.minecraft.class_2507;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3324;
import net.minecraft.class_7225;
import net.minecraft.class_9015;

/** Separate closed Stage33 localized profession paid CAS, single native
 * inventory/progress save. Old Workshop receipt and old mutation path stay OFF. */
final class CorrectedWorkshopPaidWriter{
 private static final String ACTIVE_RUNTIME=null;
 private CorrectedProfessionEconomyUnit.Seat composition;
 record Ticket(CorrectedWorkshopPaidReceipt.Mark mark,WorkshopNativeProjection.Plan plan,CorrectedWorkshopPaidReceipt.Mark prior,Path directory,class_7225.class_7874 registry,Thread nativeThread,CorrectedProfessionNativeTransport.WorkshopWitness witness){Ticket(CorrectedWorkshopPaidReceipt.Mark m,WorkshopNativeProjection.Plan p,CorrectedWorkshopPaidReceipt.Mark old,Path d,class_7225.class_7874 r,Thread t){this(m,p,old,d,r,t,null);}}
 interface Host{
  String independentlyActivatedRuntime(class_3218 w,class_3222 p);
  /** Exact signed final stage/native authenticated seat, shared WORKSHOP
   * STARTED and complete freeze, actual current paid recipe checks and input
   * custody, independently authorized progress/profile + basic contribution. */
  boolean sealedSharedStarted(class_3218 w,class_3222 p,Ticket t,String runtime);
  Path directory(class_3218 w);
  boolean stillFrozen(Ticket t);
  void quarantine(class_3218 w,class_3222 p,Ticket t);
 }
 private final Host host;private final AttachmentType<CorrectedWorkshopPaidReceipt.Mark> type;private final AttachmentType<WorkshopFabricReceipt.Mark> legacy;private final AttachmentType<Stage33WorkshopPaidReceipt.Mark> historical;private final Method save;
 private CorrectedWorkshopPaidWriter(Host h,AttachmentType<CorrectedWorkshopPaidReceipt.Mark> t,AttachmentType<WorkshopFabricReceipt.Mark> old,AttachmentType<Stage33WorkshopPaidReceipt.Mark> hist,Method s){host=h;type=t;legacy=old;historical=hist;save=s;}
 static CorrectedWorkshopPaidWriter explicitReview(boolean enabled,Host host,AttachmentType<CorrectedWorkshopPaidReceipt.Mark> type,AttachmentType<WorkshopFabricReceipt.Mark> legacy,AttachmentType<Stage33WorkshopPaidReceipt.Mark> historical)throws ReflectiveOperationException{
  if(!enabled)return new CorrectedWorkshopPaidWriter(null,null,null,null,null);
  if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved active final corrected Workshop paid runtime");
  if(host==null||!CorrectedWorkshopPaidReceipt.descriptor(type)||!WorkshopFabricReceipt.descriptor(legacy)||!Stage33WorkshopPaidReceipt.descriptor(historical))throw new IllegalArgumentException("exact distinct Workshop marker scope");var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(m.getReturnType()!=Void.TYPE||!m.trySetAccessible())throw new IllegalStateException("native player save ABI");
  return new CorrectedWorkshopPaidWriter(host,type,legacy,historical,m);
 }
 static CorrectedWorkshopPaidWriter composed(CorrectedProfessionEconomyUnit.Seat seat,Host host,AttachmentType<CorrectedWorkshopPaidReceipt.Mark> type,AttachmentType<WorkshopFabricReceipt.Mark> legacy,AttachmentType<Stage33WorkshopPaidReceipt.Mark> historical)throws ReflectiveOperationException{
  if(seat==null||!seat.current())return null;


  if(host==null||!CorrectedWorkshopPaidReceipt.descriptor(type)||!WorkshopFabricReceipt.descriptor(legacy)||!Stage33WorkshopPaidReceipt.descriptor(historical))throw new IllegalArgumentException("exact distinct Workshop marker scope");var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(m.getReturnType()!=Void.TYPE||!m.trySetAccessible())throw new IllegalStateException("native player save ABI");
  var writer=new CorrectedWorkshopPaidWriter(host,type,legacy,historical,m);writer.composition=seat;return writer;

 }

 static boolean exact(Ticket t){return t!=null&&CorrectedWorkshopPaidReceipt.plan(t.mark,t.plan)&&CorrectedWorkshopPaidReceipt.previous(t.prior,t.mark);}
 static boolean oldOff(class_3218 w){
  for(String r:List.of("articuno","zapdos","moltres"))if(NativeGatherCallback.score(w,class_9015.method_55422("#"+r),"owrp_gate")!=0)return false;
  return NativeGatherCallback.score(w,class_9015.method_55422("#armed"),"owcpx_gate")==0;
 }
 private boolean prior(AttachmentTarget a,Ticket t){return a.getAttached(legacy)==null&&a.getAttached(historical)==null&&Objects.equals(a.getAttached(type),t.prior)&&CorrectedWorkshopPaidReceipt.previous(a.getAttached(type),t.mark);}
 private static class_1799[] inventory(class_3222 p){var a=new class_1799[41];for(int i=0;i<41;i++)a[i]=p.method_31548().method_5438(i);return a;}
 Ticket commit(class_3218 w,class_3222 p,Ticket t){
  if(host==null||w==null||p==null||!exact(t))return null;boolean claimed=false,done=false;
  try{
   var i=t.mark.identity();var q=t.plan;var server=w.method_8503();var realm=WorkshopAdmission.realm(i.recipe());
   if(realm==null||!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||!p.method_5667().equals(q.owner())||server.method_3760().method_14602(q.owner())!=p||!p.method_5805()||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||w.method_8510()!=i.tick()||t.nativeThread()!=Thread.currentThread()||t.registry()!=w.method_30349()||!(p instanceof AttachmentTarget a)||!oldOff(w)||!WorkshopAdmission.exactCourt(w,realm)||!WorkshopAdmission.near(realm,p.method_23317(),p.method_23318(),p.method_23321())||NativeGatherCallback.score(w,p,"owz_realm")!=realm.id||NativeGatherCallback.score(w,p,"owpa_home")!=realm.id||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
   String runtime=host.independentlyActivatedRuntime(w,p);
   if(!FinalGatherXpWriter.activeNotOff(runtime)||!(composition==null?runtime.equals(ACTIVE_RUNTIME):composition.acceptsActor(w,p,runtime))||!prior(a,t)||!host.sealedSharedStarted(w,p,t,runtime))return null;claimed=true;if(!host.stillFrozen(t))return null;
   Path dir=host.directory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.equals(t.directory))return null;
   var inv=p.method_31548();if(inv.field_7545!=q.selected())return null;
   var original=inventory(p);var next=WorkshopNativeProjection.prepareStage33(q,original,w.method_30349());
   if(next==null||!host.sealedSharedStarted(w,p,t,runtime)||!host.stillFrozen(t)||!prior(a,t)||!oldOff(w))return null;
   for(int k=0;k<41;k++)if(!class_1799.method_7973(original[k],next[k]))inv.method_5447(k,next[k]);inv.method_5431();
   if(!q.after().equals(WorkshopNativeProjection.read(inventory(p),w.method_30349())))throw new IllegalStateException("native Stage33 inventory result differs");
   a.setAttached(type,t.mark);if(!t.mark.equals(a.getAttached(type))||a.getAttached(legacy)!=null||a.getAttached(historical)!=null)throw new IllegalStateException("distinct Stage33 progress marker differs");
   save.invoke(server.method_3760(),p);if(!host.stillFrozen(t))throw new IllegalStateException("native Workshop save freeze lost");done=true;return t;
  }catch(Exception|LinkageError refused){return null;}finally{if(claimed&&!done)host.quarantine(w,p,t);}
 }
 static final class Proof{private final CorrectedWorkshopPaidReceipt.Mark m;private final String file;private Proof(CorrectedWorkshopPaidReceipt.Mark m,String f){this.m=m;file=f;}byte[] canonical(){return CorrectedWorkshopPaidReceipt.wire(m,file);}}
 static Proof readback(Ticket t,AttachmentType<CorrectedWorkshopPaidReceipt.Mark> type,AttachmentType<WorkshopFabricReceipt.Mark> legacy,Host host)throws Exception{
  if(!exact(t)||t.nativeThread==null||Thread.currentThread()==t.nativeThread||!CorrectedWorkshopPaidReceipt.descriptor(type)||!WorkshopFabricReceipt.descriptor(legacy)||host==null||!host.stillFrozen(t))return null;Path dir=t.directory;
  if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  Path file=dir.resolve(t.mark.identity().owner()+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var a=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(a.fileKey()==null||a.size()<1||a.size()>8*1024*1024)return null;byte[] bytes;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)a.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=a.size())return null;bytes=b.array();}
  try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}var b=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!a.fileKey().equals(b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(file))||!host.stillFrozen(t))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(bytes),class_2505.method_53899(8*1024*1024));
  return root.method_10550("DataVersion")==3955&&t.mark.equals(CorrectedWorkshopPaidReceipt.extract(root,type,t.registry))&&!root.method_10562("fabric:attachments").method_10545(WorkshopFabricReceipt.ID)&&!root.method_10562("fabric:attachments").method_10545(Stage33WorkshopPaidReceipt.ID)&&WorkshopFabricReceipt.savedInventory(root,t.plan,t.registry)&&host.stillFrozen(t)?new Proof(t.mark,FinalPhysicalStageScope.digest(bytes)):null;
 }
 Proof verifyOffThread(Ticket t){if(host==null||composition!=null&&!composition.worker())return null;try{return readback(t,type,legacy,host);}catch(Exception|LinkageError refused){return null;}}
 origins.qa.lifecycle.CorrectedNativeOwnerFence.WriteToken commonToken(Ticket t){return host instanceof CorrectedWorkshopCommonHost h?h.heldToken(t):null;}
 boolean retireCommon(Ticket t){return host instanceof CorrectedWorkshopCommonHost h&&h.retireReleased(t);}

}
