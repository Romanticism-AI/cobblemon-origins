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
/** OFF exact native single slot starter material writer. */
final class CorrectedStarterHarvestContinuationWriter{
 private static final String ACTIVE_RUNTIME=null;
 private CorrectedProfessionEconomyUnit.Seat composition;
 record Ticket(CorrectedStarterHarvestContinuationReceipt.Mark mark,List<WorkshopNativeProjection.Cell> before,CorrectedStarterHarvestReceipt.Mark initial,CorrectedStarterHarvestContinuationReceipt.Mark prior,CorrectedStarterHarvestObserver.Observation hit,Path directory,class_7225.class_7874 registry,Thread nativeThread){Ticket{before=Collections.unmodifiableList(new ArrayList<>(before));}}
 interface Host{
  String independentlyActivatedRuntime(class_3218 w,class_3222 p);
  /** Native independently authenticated current earned ingredient custody, source and fresh trigger/court/leave-count; one shared HARVEST STARTED exact plan. */
  boolean sealedSharedStarted(class_3218 w,class_3222 p,Ticket t,String runtime);
  boolean exactDurablyReleasedFirstRepair(class_3218 w,class_3222 p,Ticket t);
  Path directory(class_3218 w);
  boolean stillFrozen(Ticket t);
  void quarantine(class_3218 w,class_3222 p,Ticket t);
 }
 private final Host host;private final AttachmentType<CorrectedStarterHarvestContinuationReceipt.Mark> type;private final AttachmentType<CorrectedStarterHarvestReceipt.Mark> initialType;private final Method save;
 private CorrectedStarterHarvestContinuationWriter(Host h,AttachmentType<CorrectedStarterHarvestContinuationReceipt.Mark> t,AttachmentType<CorrectedStarterHarvestReceipt.Mark> f,Method s){host=h;type=t;initialType=f;save=s;}
 static CorrectedStarterHarvestContinuationWriter explicitReview(boolean enabled,Host h,AttachmentType<CorrectedStarterHarvestContinuationReceipt.Mark> t,AttachmentType<CorrectedStarterHarvestReceipt.Mark> f)throws ReflectiveOperationException{
  if(!enabled)return new CorrectedStarterHarvestContinuationWriter(null,null,null,null);if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved corrected native Food harvest runtime");if(h==null||!CorrectedStarterHarvestContinuationReceipt.descriptor(t)||!CorrectedStarterHarvestReceipt.descriptor(f))throw new IllegalArgumentException("exact distinct Food harvest marker");var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(m.getReturnType()!=Void.TYPE||!m.trySetAccessible())throw new IllegalStateException("native player save ABI");return new CorrectedStarterHarvestContinuationWriter(h,t,f,m);
 }
 static CorrectedStarterHarvestContinuationWriter composed(CorrectedProfessionEconomyUnit.Seat seat,Host h,AttachmentType<CorrectedStarterHarvestContinuationReceipt.Mark> t,AttachmentType<CorrectedStarterHarvestReceipt.Mark> f)throws ReflectiveOperationException{
  if(seat==null||!seat.current())return null;
  if(h==null||!CorrectedStarterHarvestContinuationReceipt.descriptor(t)||!CorrectedStarterHarvestReceipt.descriptor(f))throw new IllegalArgumentException("exact distinct Food harvest marker");var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(m.getReturnType()!=Void.TYPE||!m.trySetAccessible())throw new IllegalStateException("native player save ABI");var writer=new CorrectedStarterHarvestContinuationWriter(h,t,f,m);writer.composition=seat;return writer;

 }

 static boolean exact(Ticket t){return t!=null&&CorrectedStarterHarvestContinuationReceipt.previous(t.initial,t.prior,t.mark)&&t.before.size()==41&&t.mark.evidence().inventoryBefore().equals(FinalGatherXpReceipt.inventoryDigest(t.before));}
 static boolean oldOff(class_3218 w){for(String gate:List.of("owxt_gate","owxft_gate","owxsf_gate","owxb_gate","owng_gate"))if(NativeGatherCallback.score(w,class_9015.method_55422("#armed"),gate)!=0)return false;return NativeGatherCallback.score(w,class_9015.method_55422("#windfold"),"owwf_gate")==0;}
 private boolean prior(AttachmentTarget a,Ticket t){return Objects.equals(a.getAttached(type),t.prior)&&Objects.equals(a.getAttached(initialType),t.initial)&&CorrectedStarterHarvestContinuationReceipt.previous(a.getAttached(initialType),a.getAttached(type),t.mark);}
 private static class_1799[] inventory(class_3222 p){var a=new class_1799[41];for(int i=0;i<41;i++)a[i]=p.method_31548().method_5438(i);return a;}
 static boolean near(WorkshopAdmission.Realm r,double x,double y,double z){double dx=x-r.sx,dy=y-r.sy,dz=z-r.sz;double dist=dx*dx+dy*dy+dz*dz;return Double.isFinite(dist)&&dist<=1.25*1.25;}
 Ticket commit(class_3218 w,class_3222 p,Ticket t){
  if(host==null||w==null||p==null||!exact(t))return null;boolean claimed=false,done=false;
  try{
   var i=t.mark.identity();var server=w.method_8503();var site=CorrectedStarterHarvestSites.SITES.get(t.mark.evidence().site());var owner=UUID.fromString(i.owner());
   if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||!p.method_5667().equals(owner)||server.method_3760().method_14602(owner)!=p||!p.method_5805()||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||w.method_8510()!=i.tick()||t.nativeThread()!=Thread.currentThread()||t.registry()!=w.method_30349()||!(p instanceof AttachmentTarget a)||!oldOff(w)||t.hit==null||!t.hit.matches(t.mark)||!CorrectedStarterHarvestSites.shape(w,site)||!NativeGatherCallback.close(p.method_23317()-site.sx(),p.method_23318()-site.sy(),p.method_23321()-site.sz(),site.radius())||NativeGatherCallback.score(w,p,"owz_realm")!=site.realm()||NativeGatherCallback.score(w,p,"owpa_home")!=site.realm()||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
   String runtime=host.independentlyActivatedRuntime(w,p);if(!FinalGatherXpWriter.activeNotOff(runtime)||!(composition==null?runtime.equals(ACTIVE_RUNTIME):composition.acceptsActor(w,p,runtime))||!prior(a,t)||!host.exactDurablyReleasedFirstRepair(w,p,t)||!host.sealedSharedStarted(w,p,t,runtime))return null;claimed=true;if(!host.stillFrozen(t))return null;
   Path dir=host.directory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.equals(t.directory))return null;
   var inv=p.method_31548();if(inv.field_7545!=t.mark.evidence().selected())return null;var original=inventory(p);var next=CorrectedStarterHarvestContinuationReceipt.prepare(t.mark,t.before,original,w.method_30349());
   if(next==null||!CorrectedStarterWearProjection.current(w,p,site.realm(),t.mark.progress().usesBefore(),false)||!host.sealedSharedStarted(w,p,t,runtime)||!host.stillFrozen(t)||!prior(a,t)||!oldOff(w))return null;
   inv.method_5447(t.mark.evidence().slot(),next[t.mark.evidence().slot()]);inv.method_5431();
   if(!CorrectedStarterHarvestContinuationReceipt.exactDelta(t.mark,t.before,WorkshopNativeProjection.read(inventory(p),w.method_30349())))throw new IllegalStateException("native Food harvest exact single-slot result differs");
   a.setAttached(type,t.mark);if(!CorrectedStarterWearProjection.write(w,p,site.realm(),t.mark.progress().usesBefore(),t.mark.progress().usesAfter(),false)||!t.mark.equals(a.getAttached(type)))throw new IllegalStateException("native Food harvest marker differs");
   save.invoke(server.method_3760(),p);if(!host.stillFrozen(t))throw new IllegalStateException("native Food harvest save freeze lost");done=true;return t;
  }catch(Exception|LinkageError refused){return null;}finally{if(claimed&&!done)host.quarantine(w,p,t);}
 }
 static final class Proof{private final CorrectedStarterHarvestContinuationReceipt.Mark m;private final String file;private Proof(CorrectedStarterHarvestContinuationReceipt.Mark m,String f){this.m=m;file=f;}byte[] canonical(){return CorrectedStarterHarvestContinuationReceipt.wire(m,file);}}
 static Proof readback(Ticket t,AttachmentType<CorrectedStarterHarvestContinuationReceipt.Mark> type,AttachmentType<CorrectedStarterHarvestReceipt.Mark> initialType,Host host)throws Exception{
  if(!exact(t)||t.nativeThread==null||Thread.currentThread()==t.nativeThread||!CorrectedStarterHarvestContinuationReceipt.descriptor(type)||!CorrectedStarterHarvestReceipt.descriptor(initialType)||host==null||!host.stillFrozen(t))return null;Path dir=t.directory;
  if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  Path file=dir.resolve(t.mark.identity().owner()+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var a=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(a.fileKey()==null||a.size()<1||a.size()>8*1024*1024)return null;byte[] bytes;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)a.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=a.size())return null;bytes=b.array();}
  try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}var b=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!a.fileKey().equals(b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(file))||!host.stillFrozen(t))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(bytes),class_2505.method_53899(8*1024*1024));return CorrectedStarterHarvestContinuationReceipt.exactSameRoot(root,t.mark,t.before,type,t.registry)&&t.initial.equals(CorrectedStarterHarvestReceipt.extract(root,initialType,t.registry))&&host.stillFrozen(t)?new Proof(t.mark,FinalPhysicalStageScope.digest(bytes)):null;
 }
 Proof verifyOffThread(Ticket t){if(host==null||composition!=null&&!composition.worker())return null;try{return readback(t,type,initialType,host);}catch(Exception|LinkageError refusal){return null;}}
 origins.qa.lifecycle.CorrectedNativeOwnerFence.WriteToken commonToken(Ticket t){return host instanceof CorrectedStarterHarvestContinuationCommonHost h?h.heldToken(t):null;}
 boolean retireCommon(Ticket t){return host instanceof CorrectedStarterHarvestContinuationCommonHost h&&h.retireReleased(t);}
}
